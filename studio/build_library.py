"""Rebuild library/*.blend from models.py. Only needed when a model's design changes.

python studio/build_library.py            # everything
python studio/build_library.py guttu auto # just these
"""

import json, sys, tempfile
from core import *
import models as M
import lib

BLANK = str(Path(tempfile.gettempdir()) / "blank_screen.png")
M.Image.new("RGB", (710, 1530), (255, 247, 228)).save(BLANK)
# name: (kind, builder, what it is, camera position, look-at point, lens)
MODELS = {
    "guttu": (
        "characters",
        M.guttu,
        "The host. Four expressions, moving beak, eyelids, wings, goggles and tiffin.",
        (-1.2, -8, 1.9),
        (-0.1, 0, 1.6),
        72,
    ),
    "driver": ("characters", M.driver, "Old auto driver, torso up. Kept for Episode 1. Use driver_v2.", (-0.6, -4, 0.7), (0, 0, 0.42), 88),
    "driver_full": (
        "characters",
        M.driver_full,
        "Old auto driver, whole body. Use driver_v2.",
        (-1.0, -7, 1.5),
        (0, 0, 0.86),
        88,
    ),
    "driver_v2": (
        "characters",
        M.driver_v2,
        "The auto driver. Blinks, brows, elbows, knees, towel, watch. Four expressions with driver_expression(); sits in an auto with seat_driver().",
        (-1.0, -7, 1.6),
        (0, 0, 0.92),
        92,
    ),
    "doctor": (
        "characters",
        M.doctor,
        "1830s doctor: frock coat, round glasses, side whiskers. Blinks, brows, elbows, wrists. Parent a spoon or pill to DOCTOR_hold (his right hand, screen left).",
        (-1.6, -11, 2.4),
        (-0.05, 0, 1.48),
        112,
    ),
    "patient": (
        "characters",
        M.patient,
        "1830s townsman: messy ginger hair, round belly, suspenders. Blinks, brows, elbows, hands, knees, feet; bends at the waist with PATIENT_body_pivot.",
        (-1.6, -11, 2.3),
        (0, 0, 1.4),
        112,
    ),
    "pigeon": (
        "characters",
        M.pigeon,
        "Background bird at three detail levels. Wings flap by themselves.",
        (-0.8, -5, 1.2),
        (0, 0, 0.05),
        58,
    ),
    "auto": ("props", M.auto, "Auto-rickshaw. Wheels turn. Has the old driver inside: swap him with seat_driver().", (5.5, -7, 3), (0.1, 0, 0.95), 82),
    "phone": ("props", lambda: M.phone(BLANK), "Phone. Any PNG goes on the screen.", (-0.9, -4, 0.3), (0, 0, 0), 68),
    "scale": ("props", M.scale, "Weighing scale with a live number.", (-1.2, -6, 2.4), (0, 0, 0.2), 78),
    "weight": ("props", M.weight, "Weight on a string with a live number.", (-0.6, -5, -0.4), (0, 0, -0.95), 92),
    "seesaw": ("props", M.seesaw, "Seesaw. Tilt SEESAW_pivot to launch things.", (-2, -9, 3), (0, 0, 0.4), 62),
    "counter": ("props", M.counter, "Five-digit spinning counter.", (-1.5, -9, 1.2), (0, 0, 0), 62),
    "tower": ("props", M.tower, "Mobile tower with a platform to stand on.", (-3, -13, 2.4), (0, 0, 0.2), 62),
    "logo": ("props", M.logo, "Kaboot-er logo: winged map pin in a kadhai.", (0, -6, 1.0), (0, 0, 0.82), 92),
    "splat": (
        "props",
        lambda: M.splat("SPLAT_root", (0, 0, 0), 1, (0, 0, 0)),
        "Bird splat. Pop its scale to land it.",
        (-0.3, -2.2, 2.6),
        (0, 0, 0),
        88,
    ),
    "cloud": ("props", M.cloud, "One cartoon cloud.", (0, -14, 0), (0, 0, 0.1), 70),
    **{
        f"break_{v.lower()}": (
            "props",
            lambda v=v: M.breakable(v),
            f"Breakable building, {what}. Closed until its upper parts slide or tip east (+x).",
            (6.5, -19, 7.5),
            (0, 0, 4),
            62,
        )
        for v, what in (("A", "coral, 3 storeys"), ("B", "teal, wide, 4 storeys"), ("C", "mango, narrow, 5 storeys"))
    },
    "earth_brake": (
        "props",
        M.earth_brake,
        "Toy Earth with India in front, held by a giant red brake. Turn EARTH_spin_pivot +z for west to east; slide the pads to x = -3.4 / 3.4 to clamp.",
        (0, -24, 2),
        (0, 0, -0.9),
        66,
    ),
    "speedometer": (
        "props",
        M.speedometer,
        "Toy half-dial speedometer with a live number. Turn SPEEDO_needle_pivot about y: -80 degrees is 0, +80 is full.",
        (-1.2, -8, 1.0),
        (0, 0, 0.05),
        92,
    ),
    "express_banner": (
        "props",
        M.express_banner,
        "KABOOT-ER EXPRESS banner on a rod. Unroll: BANNER_sheet_pivot scale z 0.12 to 1 with BANNER_roll_pivot z -0.34 to -2.1, same frames and easing.",
        (-1.2, -9, -0.5),
        (0, 0, -1.1),
        62,
    ),
    "bhains": (
        "characters",
        M.bhains,
        "The bhains (water buffalo). Bored half-shut eyes, curled horns, bell. Jaw, neck, head, ears, tail and four legs move. Fits four tyres at x = +-0.62, y = -0.75 / 0.8.",
        (-5.2, -8.5, 3.0),
        (0, -0.35, 1.45),
        66,
    ),
    "gaaye": (
        "characters",
        M.gaaye,
        "The gaaye (desi cow): cream and brown, hump, short horns, bell. Same moving parts as the bhains.",
        (-5.2, -8.5, 3.0),
        (0, -0.35, 1.45),
        66,
    ),
    "tyre": ("props", M.tyre, "Tyre with a shiny rim, radius 0.42, rolls about x.", (3.2, -2.4, 1.1), (0, 0, 0), 88),
    "gajar": ("props", M.gajar, "Fat gajar standing on its point, 1.5 tall with leaves.", (-1, -5, 1.6), (0, 0, 0.72), 88),
    "milk_glass": (
        "props",
        M.milk_glass,
        "Glass of milk, 1.2 tall. Fill with MILK_level_pivot scale z 0.02 to 1; recolour the material 'Milk'.",
        (-1, -5, 1.9),
        (0, 0, 0.6),
        88,
    ),
    "no_parking": ("props", M.no_parking, "Village NO PARKING board on a post, 2.3 tall.", (-1.4, -7, 1.7), (0, 0, 1.1), 82),
    "village_pond": (
        "sets",
        M.village_pond,
        "Village green with huts, trees and a real, deep pond on the right (water z = -0.16, x 2.6 to 10.6, y -1.8 to 4.2).",
        (3, -13, 4.6),
        (3, 2, 1.4),
        36,
    ),
    "ketchup_bottle": (
        "props",
        M.ketchup_bottle,
        "Plain squeeze bottle, blank front panel. Squeeze: BOTTLE_body_pivot scale (1.12, 0.6, 1), keep z at 1. Ketchup starts at BOTTLE_tip.",
        (-1.6, -6, 2.0),
        (0, 0, 0.8),
        92,
    ),
    "fries_pile": (
        "props",
        M.fries_pile,
        "Mountain of fries on a plate, taller than Guttu. Shake FRIES_heap_pivot. FRIES_ketchup_pivot scale 0 hides the sauce; pour it by growing wide first, then down: (0.8, 0.8, 0.25), (1, 1, 0.6), (1, 1, 1). Four loose fries.",
        (-1.8, -12, 3.6),
        (0, 0, 1.95),
        82,
    ),
    "billi": (
        "characters",
        M.billi,
        "Bored cream cat with a charcoal patch. Blinks, licks, gulps (three throat lumps), balloons, and pops in a gold chain, shades, top hat and gold teeth with billi_bling().",
        (-1.8, -9, 2.2),
        (0.1, 0, 1.15),
        92,
    ),
    "rasgulla_bowl": ("props", M.rasgulla_bowl, "Steel katori of syrup with one giant rasgulla. Squash RASGULLA_pivot.", (-1.0, -6, 2.6), (0, 0, 0.68), 88),
    "cash_pile": (
        "props",
        M.cash_pile,
        "Ten bundles of made-up notes in a pyramid. Move CASH_b0_pivot (top) to CASH_b9_pivot one by one.",
        (-1.2, -5, 2.0),
        (0, 0, 0.28),
        72,
    ),
    "gupta_uncle": (
        "characters",
        M.gupta_uncle,
        "Gupta uncle, always sitting (hips at z 0.80): bald, white moustache, glasses, vest, checked lungi. Faces: uncle_expression(). Hands: reach().",
        (-1.6, -11, 2.6),
        (0, 0, 1.36),
        96,
    ),
    "gupta_boy": (
        "characters",
        M.gupta_boy,
        'Gupta uncle at 8, standing, 1.7 tall: messy black hair, vest, checked shorts, missing tooth. Faces: boy_expression() (excited, bored, shock). Hands: boy_hands(); a phone goes on BOY_hold (screen right). BOY_moustache_pivot scale 1 makes him a teenager. Full blink from excited: "close": {"boy": 2.45}.',
        (-1.2, -8, 1.7),
        (0, 0, 0.87),
        108,
    ),
    "sloth": (
        "characters",
        M.sloth,
        'Shaggy sloth, 2.6 tall: long arms, short legs, three claws. Faces: sloth_expression() (sleepy, holding, wide, happy). Arms and legs hang along -z; negative x lifts them forward. Props go on SLOTH_hold. Full blink from sleepy: "close": {"sloth": 1.35}.',
        (-1.6, -11, 2.2),
        (0, 0, 1.3),
        112,
    ),
    "crow": (
        "characters",
        M.crow,
        'Gangster crow, 1.5 tall, with one bent head feather (CROW_bent_feather: hide it on gang copies). Faces: crow_expression() (cool, angry, scream, sad). Neck colour: crow_neck() (black or Delhi grey). Wings work like arms: x -90 degrees points at the camera, then z swings outwards; y alone opens them flat to fly. Props go on CROW_hold. Full blink from cool: "close": {"crow": 1.5}.',
        (-1.4, -8, 1.5),
        (0, 0, 0.8),
        122,
    ),
    "anaconda": ("characters", M.anaconda, "Ana, a green anaconda. Her body is a chain of links: pose her along any curve with slither() and slide() in lib.py, with lumps for swallowed things. Brows with ana_face(), eyes with ana_eyes(). No eyelids on purpose: never add a blink. Jaw: ANACONDA_mouth_pivot x, 1.0 is a gulp.", (-1.9, -11, 3.0), (0.1, 0, 1.15), 84),
    "ana_bike": ("props", M.ana_bike, "Bike kit for Ana: wheels, forks, handlebar, seat, tank, exhaust. Faces +x. Lay Ana along models.ANA_BIKE_CURVE with slither(). Wheels turn about y.", (1.5, -13, 3.0), (-0.3, 0, 1.55), 78),
    "cobra": (
        "characters",
        M.cobra,
        "The nagin (Indian cobra), 3.9 tall, body raised from a coil. No eyelids on purpose: never add a blink. Bend: COBRA_body, neck1, neck2 and head pivots (x positive = forward). Hood: COBRA_hood_pivot scale (0.4, 0.9, 1) closed, 1 open. The specs mark is on the back of the hood: turn COBRA_body_pivot z 180. Tongue: COBRA_tongue_pivot scale y 0.01 in, 1 out.",
        (-2.0, -11, 3.0),
        (0, 0, 1.95),
        88,
    ),
    "samosa": (
        "props",
        M.samosa,
        "Fat golden samosa, 0.8 wide, standing on its base. Bitten: SAMOSA_whole_pivot scale 0 and SAMOSA_bite_pivot scale 1 (potato and peas show).",
        (-0.6, -4, 1.5),
        (0, 0, 0.34),
        110,
    ),
    "scooter": (
        "props",
        M.scooter,
        'Teal delivery scooter with a box, 2.7 long, facing -y. Seat the sloth with ride(). Wheelie: SCOOTER_lift_pivot x NEGATIVE raises the front (also raise its z by 0.34 * (1 - cos)). Wheels roll forward with positive x, the lid opens with negative x. "Box text" is on the -x side and the back.',
        (-5.2, -7.2, 3.0),
        (0, 0, 0.92),
        82,
    ),
    "toilet": ("props", M.toilet, "Plain toilet, closed lid top at z 0.80. TOILET_lid_pivot, TOILET_seat_pivot, TOILET_button_pivot.", (-2.2, -6, 3.0), (0, 0.1, 0.75), 80),
    "paper_stack": ("props", M.paper_stack, "Stack of folded paper, 1 x 1 x 1. Scale it to any height.", (-1.6, -5, 2.0), (0, 0, 0.5), 80),
    "moon": ("props", M.moon, "Toy Moon, radius 1.", (0, -8, 0.6), (0, 0, 0), 100),
    "stars": ("props", M.stars, "Star field at y = 60, for shots with a black sky.", (0, -10, 2), (0, 60, 5), 36),
    "sarkari_counter": (
        "props",
        M.sarkari_counter,
        "One-window government office, made up. COUNTER_shutter_pivot z: 1.42 shut, 3.14 open. COUNTER_bell_pivot squashes.",
        (-2.0, -12, 3.0),
        (0, 0, 2.0),
        80,
    ),
    "bathroom": ("sets", M.bathroom, "Tiny tiled bathroom with a window ledge at (0.95, 1.35, 3.35).", (0, -9, 2.4), (0, 0, 2.3), 42),
    "gali": ("sets", M.gali, "Narrow Delhi lane with GUPTA NIWAS (roof lifts off: GALI_roof_pivot) and five manhole lids.", (0, -17, 5.5), (0, 0, 2.6), 46),
    "moon_ground": ("sets", M.moon_ground, "The Moon's surface with craters.", (0, -11, 2.6), (0, 0, 1.4), 40),
    "terrace": ("sets", M.set_terrace, "Rooftop with washing line, buildings and clouds.", (-0.75, -10, 2.6), (0, 0, 2.4), 36),
    "studio": ("sets", M.set_studio, "Grid studio for facts. Any two colours.", (0, -10, 2.4), (0, 0, 2.4), 36),
    "clinic": (
        "sets",
        M.clinic,
        "1830s Ohio doctor's room for 9:16. Door on the right: CLINIC_door_pivot rotation z 0 is shut, -100 degrees is open (swings outwards). Doorway x 1.65 to 3.35, wall face y=5.5.",
        (0, -10, 2.6),
        (0, 0, 2.4),
        36,
    ),
    "delhi_street": (
        "sets",
        M.delhi_street,
        "Delhi street: two-storey house (roof z=6), long road to the east, rubbish heap (seat z=1, x=40).",
        (7, -27, 10),
        (2.2, -3, 3.8),
        46,
    ),
    "sea_coast": (
        "sets",
        M.sea_coast,
        "Toy coast from above: sea in the west, beach, houses and palms in the east. Slide SEA_wave_pivot x from -6 to 6 to flood the land.",
        (4, -24.6, 31.5),
        (1.5, 0, 0),
        36,
    ),
    "ostrich": ("characters", M.ostrich, "Ostrich with giant eyes. Neck, wings, hips, knees, beak and lids move; aim the eyes with OSTRICH_gaze0 and 1.", (-4, -12, 3.6), (0, 0.2, 2.45), 62),
    "lion": ("characters", M.lion, "Sitting cartoon lion. Lids, brows, jaw and tail move; aim the eyes with LION_gaze0 and 1.", (-2, -9, 2.3), (0, 0, 1.45), 72),
    "brain": ("characters", M.brain, "Tiny worried brain with arms and legs.", (-0.7, -4, 0.8), (0, 0, 0.45), 110),
    **{
        f"eyeball_{k}": ("props", lambda k=k: M.eyeball(k), f"Loose {k} eyeball, radius 1. Turn EYEBALL_pivot to roll it.", (-0.8, -8, 1.8), (0, 0, 1), 92)
        for k in ("ostrich", "horse", "human")
    },
    "ostrich_skull": ("props", M.ostrich_skull, "See-through ostrich skull with two eye sockets and a small gap for a brain. Sizes are in models.py.", (-1.5, -13, 3.2), (0, 0, 1.95), 66),
    "speed_camera": ("props", M.speed_camera, "Speed camera with a live number. Pop SPEEDCAM_flash_pivot to flash.", (-1.5, -9, 2.6), (0, 0, 1.9), 62),
    "safari_hat": ("props", M.safari_hat, "Safari hat for Guttu: parent to Kadhai_pivot. HAT_brim_pivot flops the front brim.", (-0.8, -4, 1.4), (0, 0, 0.15), 70),
    "binoculars": ("props", M.binoculars, "Binoculars. Narrow ends face the camera, so Guttu holds them backwards.", (-1, -3, 0.9), (0, 0, 0), 80),
    "bush": ("props", M.bush, "One small dry bush, too small to hide a lion.", (-0.5, -5, 1.2), (0, 0, 0.55), 82),
    "savanna": ("sets", M.savanna, "Dry grassland with acacias and hills. Sand patch in front, clear lane along +y to y = 34.", (0, -12, 3.0), (0, 0, 2.6), 36),
    "skyline": ("sets", M.set_skyline, "City seen from above. Lower its root to go higher.", (0, -12, 9), (0, 9, 2), 32),
}


def build(name, spec=None):
    kind, make, about, eye, look, lens = spec or MODELS[name]
    reset()
    lib._birds.clear()
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[name]
    root = make()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
    parts = list(col.objects)
    if name == "guttu":
        lib.expression(lib.Model(root, parts), "smug")
    if name == "gupta_uncle":
        lib.uncle_expression(lib.Model(root, parts), "worried")
    if name == "gupta_boy":
        lib.boy_expression(lib.Model(root, parts), "excited")
    if name == "sloth":
        lib.sloth_expression(lib.Model(root, parts), "sleepy")
    if name == "crow":
        lib.crow_expression(lib.Model(root, parts), "cool")
    if name == "cobra":  # stored with the hood open, so the picture shows it
        lib.Model(root, parts)["COBRA_hood_pivot"].scale = (1, 1, 1)
    if name == "driver_v2":
        lib.driver_expression(lib.Model(root, parts), "panic")
    # a lit camera view, kept outside the model's collection, so the file opens looking right
    light(kind != "sets")
    if kind != "sets":
        bpy.ops.mesh.primitive_plane_add(
            size=80,
            location=(
                0,
                0,
                (
                    -1.7
                    if name == "weight"
                    else -6 if name in ("cloud", "tower", "counter", "phone", "earth_brake", "speedometer", "express_banner", "moon", "stars") else -0.25 if name in ("safari_hat", "binoculars") else -0.3 if name == "pigeon" else -0.44 if name == "tyre" else 0
                ),
            ),
        )
        fin(bpy.context.object, "Preview floor", mat("Preview floor", (0.30, 0.42, 0.72), 0.9))
        bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 12, 0), rotation=(R(90), 0, 0))
        fin(bpy.context.object, "Preview wall", mat("Preview floor", (0.30, 0.42, 0.72), 0.9))
    cam(eye, look, lens)
    setup(512, 512, 32)
    bpy.context.scene.view_settings.exposure = -0.35 if kind != "sets" else 0
    pic = LIBRARY / "previews" / f"{name}.jpg"
    bpy.context.scene.render.image_settings.file_format = "JPEG"
    shot(str(pic))
    # show up in Blender's Asset Browser with a picture
    col.asset_mark()
    col.asset_data.description = about
    col.asset_data.tags.new(kind)
    im = M.Image.open(pic).convert("RGBA").resize((256, 256)).transpose(M.Image.FLIP_TOP_BOTTOM)
    p = col.preview_ensure()
    p.image_size = (256, 256)
    p.image_pixels_float = [v / 255 for px in im.getdata() for v in px]
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(LIBRARY / kind / f"{name}.blend"), compress=True)
    moving = sorted(
        {lib.base(o.name) for o in parts if o.type == "EMPTY"}
        | {lib.base(o.name) for o in parts if o.type == "FONT" and not o.name.startswith(("Digit", "Comma"))}
    )
    print("BUILT", name, len(parts))
    return dict(kind=kind, about=about, root=root.name, move_these=moving)


def write_catalog(cat):
    """library/README.md: the picture catalogue shown on GitHub."""
    t = ["# Model library", "", "Load any of these in a shot with `add(\"name\")`. This page is written by `build_library.py` and `add_model.py`.", ""]
    for kind in lib.KINDS:
        t += [f"## {kind.title()}", "", "| Preview | Name | What it is | Parts you can move or edit |", "|---|---|---|---|"]
        for n, c in sorted(cat.items()):
            if c["kind"] == kind:
                parts = ", ".join(f"`{p}`" for p in c["move_these"] if p != c["root"]) or "whole model only"
                t.append(f"| <img src=\"previews/{n}.jpg\" width=\"140\"> | **{n}** | {c['about']} | {parts} |")
        t.append("")
    (LIBRARY / "README.md").write_text("\n".join(t), encoding="utf8")


if __name__ == "__main__":
    book = LIBRARY / "catalog.json"
    cat = json.loads(book.read_text()) if book.exists() else {}
    for n in sys.argv[1:] or MODELS:
        cat[n] = build(n)
    book.write_text(json.dumps(cat, indent=1))
    write_catalog(cat)
