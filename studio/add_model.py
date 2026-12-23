"""Add a model made or downloaded elsewhere to the library.

    python studio/add_model.py octopus.glb octopus characters --height 2 --about "Shy octopus" --credit "Name, CC BY 4.0, link"

Accepts .glb, .gltf, .fbx, .obj, .stl and .blend. The model is scaled to --height, centred, stood on the floor,
turned by --turn degrees (it should face you in the preview), and saved with a picture.
"""
import argparse, json
from core import *
import lib, build_library


def load(path):
    ext = path.suffix.lower()
    f = str(path)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=f)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=f)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=f)
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=f)
    elif ext == ".blend":
        with bpy.data.libraries.load(f, link=False) as (src, dst):
            dst.objects = src.objects
        for o in dst.objects:
            if o and o.type not in ("CAMERA", "LIGHT"):
                bpy.context.collection.objects.link(o)
    else:
        raise SystemExit(f"Can't read {ext} files")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path)
    p.add_argument("name")
    p.add_argument("kind", choices=lib.KINDS)
    p.add_argument("--height", type=float, default=2.0)
    p.add_argument("--turn", type=float, default=0)
    p.add_argument("--about", default="")
    p.add_argument("--credit", default="")
    a = p.parse_args()

    def make():
        load(a.file.resolve())
        parts = [o for o in bpy.data.objects if o.name in bpy.context.collection.objects]
        for o in [o for o in parts if o.type in ("CAMERA", "LIGHT")]:
            parts.remove(o)
            bpy.data.objects.remove(o)
        root = empty(a.name.upper() + "_root", (0, 0, 0))
        fit = empty(a.name + "_fit", (0, 0, 0), root)
        for o in parts:
            if o.parent is None:
                o.parent = fit
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in parts if o.type == "MESH" for c in o.bound_box]
        lo, hi = [Vector(f(q[i] for q in pts) for i in range(3)) for f in (min, max)]
        k = a.height / (hi.z - lo.z)
        turn = Matrix.Rotation(R(a.turn), 4, "Z")
        fit.matrix_basis = turn @ Matrix.Scale(k, 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
        return root

    h = a.height
    about = a.about + (f" Credit: {a.credit}." if a.credit else "")
    spec = (a.kind, make, about, (-0.9 * h, -4.2 * h, 1.15 * h), (0, 0, 0.5 * h), 95)
    book = LIBRARY / "catalog.json"
    cat = json.loads(book.read_text())
    cat[a.name] = build_library.build(a.name, spec) | {"credit": a.credit}
    book.write_text(json.dumps(cat, indent=1))
    build_library.write_catalog(cat)


main()
