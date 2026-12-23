"""Turn an episode's scenes/*.blend into compact web models plus motion data for the player.

Usage: python studio/export_web.py episodes/<name>
"""

import json, re, sys
from PIL import Image, ImageDraw
from core import *


class _Objects:
    """Always reads the live object list, because opening a file replaces it."""

    def __getitem__(self, k):
        return bpy.data.objects[k]

    def __iter__(self):
        return iter(list(bpy.data.objects))

    def __contains__(self, k):
        return k in bpy.data.objects

    def remove(self, o):
        bpy.data.objects.remove(o)


O = _Objects()


def relink(m, img, sx, sy):
    N = m.node_tree.nodes
    L = m.node_tree.links
    b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(img, check_existing=False)
    t.image.pack()
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (sx, sy, 1)
    u = N.new("ShaderNodeUVMap")
    L.new(u.outputs[0], mp.inputs[0])
    L.new(mp.outputs[0], t.inputs[0])
    L.new(t.outputs[0], b.inputs["Base Color"])


ST = [
    (0, (0.62, 0.7, 0.8)),
    (0.30, (0.45, 0.55, 0.72)),
    (0.45, (0.32, 0.36, 0.6)),
    (0.53, (0.36, 0.16, 0.52)),
    (0.60, (0.03, 0.42, 0.34)),
    (0.67, (0.04, 0.32, 0.4)),
    (0.75, (0.11, 0.2, 0.4)),
    (1, (0.1, 0.18, 0.36)),
]


def ramp(t):
    t = max(0, min(1, t))
    for (a, c), (b, e) in zip(ST, ST[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            return [c[i] + (e[i] - c[i]) * k for i in range(3)]


def run(path, out):
    n = path.stem
    sid = n.split("_")[0]
    bpy.ops.wm.open_mainfile(filepath=str(path))
    sc = bpy.context.scene
    meta = {"frames": sc.frame_end, "anim": {}, "flap": {}}
    sc.frame_set(1)
    # body colours
    if "Body" in O:
        o = O["Body"]
        o.modifiers.clear()
        dm = o.modifiers.new("d", "DECIMATE")
        dm.ratio = 0.45
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.convert(target="MESH")
        me = o.data
        me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="POINT")
        cols = [x for v in me.vertices for x in (*ramp((v.co.z - 0.35) / 2.5), 1)]
        me.color_attributes["Col"].data.foreach_set("color", cols)
        m = me.materials[0]
        N = m.node_tree.nodes
        L = m.node_tree.links
        b = N["Principled BSDF"]
        for i in ("Base Color", "Normal"):
            for l in list(b.inputs[i].links):
                L.remove(l)
        a = N.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        L.new(a.outputs[0], b.inputs["Base Color"])
    for m in list(bpy.data.materials):
        if m.name.split(".")[0] == "Gamcha" and m.users:
            relink(m, str(ROOT / "assets/gamcha_check.png"), 18, 4)
    for m in [m for m in bpy.data.materials if m.name.split(".")[0] == "Grid" and m.users]:
        m.name = "Grid"
        bk = [q for q in m.node_tree.nodes if q.type == "TEX_BRICK"][0]
        f = lambda c: tuple(int(255 * (x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)) for x in c[:3])
        im = Image.new("RGB", (256, 256), f(bk.inputs["Color1"].default_value))
        q = ImageDraw.Draw(im)
        c = f(bk.inputs["Mortar"].default_value)
        q.rectangle((0, 0, 255, 2), fill=c)
        q.rectangle((0, 253, 255, 255), fill=c)
        q.rectangle((0, 0, 2, 255), fill=c)
        q.rectangle((253, 0, 255, 255), fill=c)
        g = str(out / f"grid_{n}.png")
        im.save(g)
        relink(m, g, 60, 60)
        os.remove(g)
    # swarm
    sw = [o for o in O if o.name.startswith("SWARM_letters")]
    if sw:
        meta["swarm"] = []
        for o in sw:
            k = o.data.shape_keys.key_blocks
            V = []
            for f in range(1, sc.frame_end + 1):
                sc.frame_set(f)
                V.append(round(k["Letters"].value, 4))
            bird = o.children[0]
            meta["swarm"].append(
                dict(
                    cloud=[round(x, 3) for p in k["Cloud"].data for x in p.co],
                    letters=[round(x, 3) for p in k["Letters"].data for x in p.co],
                    v=V,
                    rot=list(bird.rotation_euler),
                    scale=bird.scale.x,
                )
            )
        for o in sw[1:]:
            for c in list(o.children):
                O.remove(c)
            O.remove(o)
        b = sw[0].children[0] if sw[0].children else None
        w = b.matrix_world.copy()
        b.parent = None
        b.name = "SWARMBIRD"
        b.location = (0, 0, 0)
        b.rotation_euler = (0, 0, 0)
        b.scale = (1, 1, 1)
        O.remove(sw[0])
    sc.frame_set(1)
    # which nodes stay
    anim = {o.name for o in O if o.animation_data and o.animation_data.action}
    keep = {
        o.name
        for o in O
        if o.name in anim
        or (o.type == "EMPTY" and "pivot" in o.name.lower() and "DRIVER" in o.name)
        or (o.type == "EMPTY" and re.search(r"_(mouth|head|lid\w*)_pivot", o.name))  # any talking character
        or o.name
        in (
            "SWARMBIRD",
            "CAM",
            "CAM_target",
            "Lid0",
            "Lid1",
            "Beak_low_pivot",
            "Head_pivot",
            "GUTTU_root",
            "Wing_L_pivot",
            "Wing_R_pivot",
        )
    }
    birds = [o for o in O if o.type == "MESH" and o.data.shape_keys]
    for o in birds:
        keep.add(o.name)
        dr = o.data.shape_keys.animation_data.drivers[0].driver.expression if o.data.shape_keys.animation_data else "+0)"
        meta["flap"][o.name] = float(dr.split("+")[-1].rstrip(")"))
    # sample animation (local matrices), camera in world space
    P = {k: [] for k in anim if k not in ("CAM", "CAM_target")}
    cam_ = []
    vis = {}
    for f in range(1, sc.frame_end + 1):
        sc.frame_set(f)
        for k in P:
            o = O[k]
            l, q, s = o.matrix_local.decompose()
            P[k].append([round(x, 4) for x in (*l, q.x, q.y, q.z, q.w, *s)])
            vis.setdefault(k, []).append(0 if o.hide_render else 1)
        l, q, _ = O["CAM"].matrix_world.decompose()
        cam_.append([round(x, 5) for x in (*l, q.x, q.y, q.z, q.w)])
    c = O["CAM"].data
    meta["cam"] = dict(k=cam_, vfov=2 * math.degrees(math.atan(18 / c.lens)))
    for k in P:
        meta["anim"][k] = dict(t=P[k]) if len({tuple(x) for x in P[k]}) > 1 else {}
        if 0 in vis[k]:
            meta["anim"][k]["v"] = vis[k]
    sc.frame_set(1)
    for o in O:
        if o.hide_render and o.name not in keep:
            O.remove(o)
    for o in O:
        o.hide_viewport = False
        o.hide_set(False)
        o.hide_render = False
    # phone rides on camera
    camkids = [o.name for o in O["CAM"].children]
    meta["camkids"] = camkids
    # convert curves / modifiers
    bpy.ops.object.select_all(action="DESELECT")
    act = None
    for o in list(O):
        if o.type in ("CURVE", "FONT") or (o.type == "MESH" and o.modifiers):
            if o.data.users > 1:
                o.data = o.data.copy()
            if o.type in ("CURVE", "FONT"):
                o.data.resolution_u = min(o.data.resolution_u, 5)
                o.data.bevel_resolution = min(o.data.bevel_resolution, 3)
            o.select_set(True)
            act = o
    bpy.context.view_layer.objects.active = act
    bpy.ops.object.convert(target="MESH")
    # group by nearest kept ancestor
    G = {}
    for o in O:
        if o.type != "MESH" or (o in birds):
            continue
        a = o
        while a and a.name not in keep:
            a = a.parent
        far = (a is None) and (max(o.dimensions) > 14 or o.matrix_world.translation.y > 7.9)
        G.setdefault((a.name if a else None, far), []).append(o)
    bpy.context.view_layer.update()
    for (a, far), L_ in G.items():
        host = O[a] if a else None
        L_ = [o for o in L_ if o is not host]
        if not L_:
            continue
        nm = [o.name for o in L_]
        for o in L_:
            if o.data.users > 1:
                o.data = o.data.copy()
        bpy.ops.object.select_all(action="DESELECT")
        for o in L_:
            w = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = w
            o.select_set(True)
        bpy.context.view_layer.objects.active = L_[0]
        for q in L_:
            ul = q.data.uv_layers
            while len(ul) > 1:
                ul.remove(ul[-1])
            if ul:
                ul[0].name = "UVMap"
        if len(L_) > 1:
            bpy.ops.object.join()
        o = bpy.context.object
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if host:
            Mi = host.matrix_world.inverted()
            o.data.transform(Mi)
            o.parent = host
            o.matrix_parent_inverse = Matrix()
            o.matrix_basis = Matrix()
        o.name = "G_" + (a or ("far" if far else "static"))
        bpy.context.view_layer.update()
    for o in O:
        if o.type == "LIGHT":
            O.remove(o)
    for o in list(O):
        if o.name not in keep and o.type == "EMPTY" and not o.children:
            O.remove(o)
        elif o.name in anim or o.name in keep:
            o.animation_data_clear()
    ks = [k for k in bpy.data.shape_keys if k.users]
    for k in ks:
        k.animation_data_clear()
    for nm in list(keep):
        if nm in O and O[nm].type == "MESH":
            o = O[nm]
            mb = o.matrix_basis.copy()
            pa = o.parent
            o.name = "M_" + nm
            e = bpy.data.objects.new(nm, None)
            bpy.context.collection.objects.link(e)
            e.parent = pa
            e.matrix_basis = mb
            for c in list(o.children):
                c.parent = e
                c.matrix_parent_inverse = Matrix()
            o.parent = e
            o.matrix_parent_inverse = Matrix()
            o.matrix_basis = Matrix()
    for k in camkids:
        O[k].parent = None if k not in anim else O[k].parent
    O["CAM"].constraints.clear()
    bpy.ops.export_scene.gltf(
        filepath=str(out / f"{sid}.glb"),
        export_format="GLB",
        export_yup=False,
        export_animations=False,
        export_cameras=False,
        export_morph=True,
        export_morph_normal=True,
        export_vertex_color="MATERIAL",
        export_lights=False,
    )
    json.dump(meta, open(out / f"{sid}.json", "w"), separators=(",", ":"))
    print("EXPORTED", n, len(P), len([o for o in O if o.type == "MESH"]))


if __name__ == "__main__":
    ep = Path(sys.argv[1])
    out = ep / "build/web/m"
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted((ep / "scenes").glob("*.blend")):
        if len(sys.argv) < 3 or f.stem.split("_")[0] in sys.argv[2:]:
            run(f, out)
