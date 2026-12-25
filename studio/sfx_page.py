"""The maker's sound page: play each option and save the picks. Local only.

Usage: python studio/sfx_page.py episodes/<name>   then open http://localhost:8001
"""

import json, sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import sfx

PORT = 8001

PAGE = """<!doctype html>
<meta charset="utf-8"><title>Sounds</title>
<style>
 body{font:15px system-ui;max-width:760px;margin:20px auto;padding:0 14px}
 section{border:1px solid #ccc;border-radius:8px;padding:10px 14px;margin:12px 0}
 .o{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:6px 0;border-top:1px solid #eee}
 audio{height:32px}.gap{color:#b00}small{color:#666}
 footer{position:sticky;bottom:0;background:#fff;padding:10px 0}
</style>
<h1></h1><div id="gaps"></div><main></main>
<footer><button id="save">Save picks</button> <span id="said"></span></footer>
<script>
const D = __DATA__;
const el = (tag, text, parent) => { const e = document.createElement(tag); if (text) e.textContent = text; if (parent) parent.append(e); return e; };
document.querySelector('h1').textContent = 'Sounds: ' + D.episode;
const gaps = document.getElementById('gaps');
const missing = D.cues.filter(c => c.gap);
el('p', missing.length ? 'Gaps:' : 'No gaps.', gaps);
for (const c of missing) el('div', c.id + ' (' + c.time + 's): ' + c.gap, gaps).className = 'gap';
for (const c of D.cues) {
  const s = el('section', '', document.querySelector('main'));
  el('h3', c.time + 's  ' + c.id, s);
  el('small', 'Edit note: ' + c.note + '  |  search: ' + c.query + '  |  max ' + c.max_s + 's', s);
  if (c.same_as) { el('p', 'Uses the same sound as "' + c.same_as + '".', s); continue; }
  if (c.gap) el('p', c.gap, s).className = 'gap';
  for (const o of c.options) {
    const row = el('label', '', s); row.className = 'o';
    const r = el('input', '', row); r.type = 'radio'; r.name = c.id; r.value = o.id; r.checked = D.picks[c.id] === o.id;
    const a = el('audio', '', row); a.controls = true; a.preload = 'none'; a.src = 'sfx/' + encodeURIComponent(c.id) + '/' + encodeURIComponent(o.file);
    el('b', o.title, row);
    el('span', o.seconds + 's, ' + (o.license === 'cc0' ? 'CC0' : 'CC BY') + ', by ' + o.creator, row);
    if (/^https:/.test(o.page)) { const l = el('a', 'source', row); l.href = o.page; l.target = '_blank'; l.rel = 'noreferrer'; }
    if (o.library) el('small', 'from our library', row);
    if (o.maker) el('small', o.checked ? 'your link, CC0 confirmed' : 'your link, licence NOT confirmed: open the source', row);
  }
}
document.getElementById('save').onclick = async () => {
  const picks = {};
  for (const r of document.querySelectorAll('input:checked')) picks[r.name] = r.value;
  const res = await fetch('save', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(picks)});
  document.getElementById('said').textContent = await res.text();
};
</script>
"""


def build(ep):
    report = sfx.read(ep / "build/sfx/options.json", None) or sys.exit("Run the sfx step first.")
    cues = [dict(c, **report.get(c["id"], {"options": [], "gap": ""})) for c in sfx.cues(ep)["cues"]]
    data = {"episode": ep.name, "cues": cues, "picks": sfx.read(ep / "sfx_picks.json", {})}
    # titles come from strangers: keep them from closing the script tag
    page = PAGE.replace("__DATA__", json.dumps(data).replace("<", "\\u003c"))
    (ep / "build/sfx.html").write_text(page, encoding="utf8")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, ep, **kw):
        self.ep = ep
        super().__init__(*args, directory=str(ep / "build"), **kw)

    def log_message(self, *a):
        pass

    def local(self):
        return self.headers.get("Host") in (f"localhost:{PORT}", f"127.0.0.1:{PORT}")

    def do_GET(self):
        if not self.local():
            return self.send_error(403)
        if self.path == "/":
            build(self.ep)
            self.path = "/sfx.html"
        super().do_GET()

    def do_POST(self):
        # the JSON type stops other websites from posting here
        if not self.local() or self.path != "/save" or self.headers.get("Content-Type") != "application/json":
            return self.send_error(403)
        try:
            picks = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            saved = sfx.approve(self.ep, picks)
            code, text = 200, f"Saved {len(saved)} picks. Tell Claude you are done."
        except Exception as e:
            code, text = 400, f"Not saved: {e}"
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(text.encode())


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve()
    build(folder)
    print(f"Open http://localhost:{PORT}   (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, ep=folder)).serve_forever()
