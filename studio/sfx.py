"""Sound effect options for an episode: the shared library first, then Openverse (CC0 and CC BY only).

Usage: python studio/sfx.py episodes/<name>            fetch up to 3 options per cue into build/sfx/
       python studio/sfx.py episodes/<name> --credits  write credits.txt from the saved picks

Reads episodes/<name>/sfx_cues.json. It never picks a sound: the maker does that with sfx_page.py.
Optional, for higher daily limits: OPENVERSE_CLIENT_ID and OPENVERSE_CLIENT_SECRET in .env (see .env.example).
"""

import hashlib, json, os, re, shutil, sys, time
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "library/sfx"
INDEX = LIB / "index.json"
CACHE = LIB / "cache"
API = "https://api.openverse.org/v1/audio/"
AGENT = "GuttuStudioSFX/1.0 (sound effect search script)"
LICENCES = {"cc0", "by"}  # never nc, nd or sa
OPTIONS = 3
BIGGEST = 20_000_000  # bytes


class Blocked(Exception):
    """A 403, 429 or human check. Stop all requests and tell the maker."""


class OutOfSearches(Exception):
    """Openverse's own counter says none are left. Cached searches still work."""


def read(path, default):
    return json.loads(path.read_text(encoding="utf8")) if path.exists() else default


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8")


def load_env():
    """Settings from .env in the repository root. Anything already set in the terminal wins."""
    path = ROOT / ".env"
    for line in path.read_text(encoding="utf-8-sig").splitlines() if path.exists() else []:
        key, eq, value = line.strip().removeprefix("export ").partition("=")
        value = value.strip().strip("\"'")
        if eq and value and not key.startswith("#"):
            os.environ.setdefault(key.strip(), value)


token = None


def sign_in():
    """A fresh access token from the maker's own ID and secret, once per run."""
    global token
    ident, secret = os.environ.get("OPENVERSE_CLIENT_ID"), os.environ.get("OPENVERSE_CLIENT_SECRET")
    if token is None and ident and secret:
        form = {"grant_type": "client_credentials", "client_id": ident, "client_secret": secret}
        try:
            body, _ = fetch("https://api.openverse.org/v1/auth_tokens/token/", 1, data=urllib.parse.urlencode(form).encode())
        except urllib.error.HTTPError as e:
            if e.code in (400, 401):
                raise ValueError("Openverse refused the ID and secret in .env")
            raise
        token = json.loads(body)["access_token"]
    return token


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


last_call, left = {}, None


def fetch(url, gap, headers=None, data=None):
    """One polite request: waits between requests to the same host."""
    if not url.startswith("https://"):
        raise ValueError(f"not an https link: {url}")
    host = urllib.parse.urlsplit(url).netloc
    time.sleep(max(0, last_call.get(host, 0) + gap - time.monotonic()))
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"User-Agent": AGENT, **(headers or {})}), timeout=60) as r:
            body, head = r.read(BIGGEST + 1), r.headers
    except urllib.error.HTTPError as e:
        if e.code in (403, 429) or e.headers.get("cf-mitigated"):
            wait = e.headers.get("Retry-After")
            raise Blocked(f"{host} answered {e.code}{f' (retry after {wait} s)' if wait else ''}")
        raise
    finally:
        last_call[host] = time.monotonic()
    if len(body) > BIGGEST:
        raise ValueError("file is over 20 MB")
    return body, head


def cache_file(query):
    return CACHE / f"{hashlib.sha256(query.lower().encode()).hexdigest()[:16]}.json"


def search(query):
    global left
    saved = cache_file(query)
    if saved.exists():
        return read(saved, {})["results"]
    signed = bool(os.environ.get("OPENVERSE_CLIENT_ID") and os.environ.get("OPENVERSE_CLIENT_SECRET"))
    # the count without an account and the count with a token are separate
    counter = CACHE / ("quota_token.json" if signed else "quota.json")
    quota = read(counter, {})
    if left == 0 or (quota.get("left") == 0 and time.time() - quota["at"] < 86400):
        raise OutOfSearches()
    url = API + "?" + urllib.parse.urlencode({"q": query, "license": "cc0,by", "page_size": 20})
    key = sign_in()
    body, head = fetch(url, 3, {"Authorization": f"Bearer {key}"} if key else None)
    if "json" not in head.get("content-type", ""):
        raise Blocked("Openverse sent a web page instead of results (a human check?)")
    counts = [int(v) for k, v in head.items() if k.lower().startswith("x-ratelimit-available")]
    left = min(counts) if counts else None
    write(counter, {"left": left, "at": time.time()})
    results = json.loads(body)["results"]
    write(saved, {"query": query, "results": results})
    return results


def option(r):
    """One Openverse result, or None if we may not use it."""
    if r.get("license") not in LICENCES or r.get("mature") or r.get("unstable__sensitivity") or not r.get("url"):
        return None
    # people saying a word ("LL-Q..." files) come up for searches like "stamp": not effects
    if r.get("category") == "pronunciation" or str(r.get("title")).startswith("LL-Q"):
        return None
    return {
        "id": r["id"][:8],
        "title": r.get("title") or "untitled",
        "creator": r.get("creator") or "unknown",
        "license": r["license"],
        "license_url": r.get("license_url") or "",
        "url": r["url"],
        "page": r.get("foreign_landing_url") or "",
        "seconds": (r.get("duration") or 0) / 1000,
        "tags": [t["name"] for t in r.get("tags") or []],
    }


def rank(results, query, max_s):
    """Results about the search words. Short enough first, then CC0, then shorter. Very long ones are dropped."""
    out = [o for o in map(option, results) if o and words(query) & words(" ".join([o["title"], *o["tags"]]))]
    out = [o for o in out if 0 < o["seconds"] <= max(30, max_s * 10)]
    return sorted(out, key=lambda o: (o["seconds"] > max_s, o["license"] != "cc0", o["seconds"]))


def from_library(cue):
    need = words(cue["query"])
    hits = [e for e in read(INDEX, []) if need <= set(e["tags"]) and (LIB / e["file"]).exists()]
    return [dict(e, id=e["id"], page=e["source"], library=e["file"]) for e in hits]


def download(o, folder):
    """Save one option in build/sfx/ and measure it. False if it is not usable audio."""
    ext = Path(urllib.parse.urlsplit(o["url"]).path).suffix.lower()
    path = folder / f"{o['id']}{ext if ext in ('.mp3', '.wav', '.ogg', '.flac') else '.mp3'}"
    try:
        if o.get("library"):
            folder.mkdir(parents=True, exist_ok=True)
            shutil.copy2(LIB / o["library"], path)
        elif not path.exists():
            body, head = fetch(o["url"], 1)
            if "text/html" in head.get("content-type", ""):
                raise Blocked(f"{urllib.parse.urlsplit(o['url']).netloc} sent a web page instead of the sound (a human check?)")
            folder.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
        info = sf.info(path)
        o["seconds"], o["file"] = round(info.frames / info.samplerate, 2), path.name
        return True
    except Blocked:
        raise
    except Exception as e:  # one bad file must not stop the rest
        print(f"    skipped {o['title']!r}: {e}")
        path.unlink(missing_ok=True)
        return False


def check_licence(o):
    """For a sound the maker named: read its own page and see that it really says CC0."""
    try:
        body, _ = fetch(o["page"], 3)
        o["checked"] = b"creativecommons.org/publicdomain/zero" in body
    except Blocked:
        raise
    except Exception as e:
        print(f"    could not open {o['page']}: {e}")
        o["checked"] = False


def cues(ep):
    return read(ep / "sfx_cues.json", None) or sys.exit(f"No {ep}/sfx_cues.json")


def gather(ep):
    out = ep / "build/sfx"
    report, stop = {}, None
    for c in cues(ep)["cues"]:
        cid = c["id"]
        if c.get("same_as"):
            continue
        got, why = [], ""
        print(f"  {cid}: {c['query']}")
        try:
            seen = set()

            def take(found, limit):
                for o in found:
                    if len(got) >= limit:
                        break
                    if o["id"] not in seen and download(o, out / cid):
                        got.append(o)
                    seen.add(o["id"])

            take(from_library(c), OPTIONS)
            for q in [c["query"], *c.get("also", [])]:
                if len(got) >= OPTIONS:
                    break
                if stop and not cache_file(q).exists():
                    why = stop
                    continue
                try:
                    take(rank(search(q), q, c["max_s"]), OPTIONS)
                except OutOfSearches:
                    why = "no Openverse searches left today"
                except Blocked as e:
                    stop = why = f"stopped: {e}"
                    print(f"  STOPPED. {e}. No more requests will be made.")
                except Exception as e:
                    why = f"search failed: {e}"
            # sounds the maker named, on top of the three
            for x in c.get("extra", []):
                if stop:
                    break
                o = dict(x, maker=True, tags=[])
                if download(o, out / cid):
                    got.append(o)
                    check_licence(o)
        except Blocked as e:
            stop = why = f"stopped: {e}"
            print(f"  STOPPED. {e}. No more requests will be made.")
        except Exception as e:
            why = f"failed: {e}"
        found = sum(not o.get("maker") for o in got)
        report[cid] = {"options": got, "gap": "" if found >= OPTIONS else f"{found} of {OPTIONS} found. {why or 'nothing else suitable'}"}
    write(out / "options.json", report)
    gaps = {k: v["gap"] for k, v in report.items() if v["gap"]}
    print(f"\n  {len(report)} cues searched, {len(gaps)} with gaps")
    for k, v in gaps.items():
        print(f"  GAP {k}: {v}")
    if left is not None:
        print(f"  Openverse searches left: {left}")


def approve(ep, picks):
    """Save the maker's picks: copy each sound into the shared library once, and record where it is used."""
    report = read(ep / "build/sfx/options.json", {})
    index = read(INDEX, [])
    queries = {c["id"]: c["query"] for c in cues(ep)["cues"]}
    saved = read(ep / "sfx_picks.json", {})
    for cid, oid in picks.items():
        o = next((o for o in report[cid]["options"] if o["id"] == oid), None)
        if not o:
            raise ValueError(f"{cid} has no option {oid}")
        entry = next((e for e in index if e["id"] == oid), None)
        if not entry:
            src = ep / "build/sfx" / cid / o["file"]
            name = "_".join(sorted(words(queries[cid]))) + f"_{oid}{src.suffix}"
            LIB.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, LIB / name)
            entry = {"id": oid, "file": name, "tags": [], "episodes": [], "title": o["title"], "creator": o["creator"]}
            entry |= {"license": o["license"], "license_url": o["license_url"], "source": o["page"]}
            entry |= {"url": o["url"], "seconds": o["seconds"]}
            if o.get("maker") and not o.get("checked"):
                entry["licence_note"] = "as the maker gave it, not confirmed from the source page"
            index.append(entry)
        entry["tags"] = sorted(set(entry["tags"]) | words(queries[cid]))
        saved[cid] = oid
    for e in index:  # keep "episodes used in" true when a pick changes
        used = set(e["episodes"]) - {ep.name}
        e["episodes"] = sorted(used | ({ep.name} if e["id"] in saved.values() else set()))
    write(INDEX, index)
    write(ep / "sfx_picks.json", saved)
    credits(ep)
    return saved


def credits(ep):
    index = {e["id"]: e for e in read(INDEX, [])}
    used = [index[i] for i in dict.fromkeys(read(ep / "sfx_picks.json", {}).values())]
    by = [e for e in used if e["license"] == "by"]
    free = [e for e in used if e["license"] == "cc0"]
    lines = ["Sound effects:"]
    for e in by:
        lines += [f'"{e["title"]}" by {e["creator"]}, {e["source"]}', f"  CC BY, {e['license_url']} (edited)"]
    if by:
        lines.append("CC BY sounds were trimmed, faded and level-adjusted.")
    else:
        lines = ["No sound in this video needs a credit."]
    if free:
        lines += ["", "--- For our records, CC0, no credit needed (do not have to paste) ---"]
        lines += [f'"{e["title"]}" by {e["creator"]}, {e["source"]}' for e in free]
    (ep / "credits.txt").write_text("\n".join(lines) + "\n", encoding="utf8")
    print(f"  wrote {ep / 'credits.txt'}")


if __name__ == "__main__":
    load_env()
    folder = Path(sys.argv[1]).resolve()
    credits(folder) if "--credits" in sys.argv else gather(folder)
