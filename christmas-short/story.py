"""Santa's Gift - Blender story Short (9:16, ~30 s). Built with the blender-story-shorts kit.

Run:  python-with-bpy story.py out build | preview | final      (see run notes in README)
Everything (props, tree, house, sleigh, Santa's hat/beard) is built from primitives; characters are the free CC0
Quaternius mannequin from the skill's bundled animation library.
"""
import bpy, sys, os, math, json
from mathutils import Vector, Euler, Matrix

SKILL = os.path.expanduser("~/.claude/skills/blender-story-shorts")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import kit
import rig

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "out"
MODE = argv[1] if len(argv) > 1 else "build"
ASPECT = "9:16"
UAL = os.path.join(SKILL, "assets", "animations", "UAL1_Standard.glb")

VO = json.load(open(os.path.join(HERE, "vo_timing.json")))
T = [ln["start"] for ln in VO] + [30.0]
kit.setup(end_t=T[-1], out_dir=os.path.join(HERE, OUT), mode=MODE, aspect=ASPECT)
from kit import *   # noqa

load_library(UAL)
USED = ["Idle_Loop", "Idle_Talking_Loop", "Walk_Loop", "Interact", "Dance_Loop", "Hit_Chest", "Fixing_Kneeling", "PickUp_Table"]
add_character("Santa", UAL, 1.85, USED)
add_character("Kid", UAL, 1.15, USED)

# ------------------------------------------------------------------ materials + primitives
def M(name, col, rough=0.6, emit=None, st=0.0):
    return mat(name, col, rough=rough, emit=emit, strength=st)


RED = M("Red", (0.75, 0.04, 0.05), 0.55)
WHITE = M("White", (0.95, 0.95, 0.98), 0.8)
GOLD = M("Gold", (1.0, 0.62, 0.1), 0.3, emit=(1.0, 0.6, 0.1), st=0.4)
GREEN = M("Green", (0.05, 0.3, 0.1), 0.8)
BROWN = M("Brown", (0.25, 0.14, 0.07), 0.8)
STONE = M("Stone", (0.35, 0.33, 0.33), 0.9)
WALL = M("Wall", (0.72, 0.5, 0.35), 0.9)
FLOOR = M("Floor", (0.35, 0.2, 0.1), 0.7)
RUG = M("Rug", (0.55, 0.08, 0.1), 0.95)
BLACK = M("Black", (0.02, 0.02, 0.02), 0.4)
BLUE = M("Blue", (0.15, 0.3, 0.85), 0.6)
FIRE = M("Fire", (1, 0.4, 0.05), 0.5, emit=(1.0, 0.35, 0.04), st=4.0)
WINLIT = M("WinLit", (1, 0.75, 0.35), 0.5, emit=(1.0, 0.7, 0.3), st=6.0)
NIGHTWIN = M("NightWin", (0.05, 0.1, 0.25), 0.3, emit=(0.15, 0.3, 0.7), st=1.2)
STAR = M("Star", (1, 0.9, 0.4), 0.3, emit=(1.0, 0.85, 0.3), st=14.0)
GLOW = M("GiftGlow", (1.0, 0.8, 0.3), 0.3, emit=(1.0, 0.75, 0.2), st=7.0)
LIGHTS = [M(f"XL{i}", c, 0.4, emit=c, st=9.0) for i, c in enumerate([(1, 0.1, 0.1), (0.2, 1, 0.3), (0.2, 0.5, 1), (1, 0.8, 0.1)])]
ORN = [M(f"Orn{i}", c, 0.25, emit=c, st=0.8) for i, c in enumerate([(0.9, 0.1, 0.1), (0.9, 0.7, 0.1), (0.2, 0.4, 0.95)])]
GIFTC = [(0.8, 0.1, 0.1), (0.1, 0.5, 0.9), (0.9, 0.7, 0.1), (0.1, 0.65, 0.3), (0.7, 0.2, 0.8)]


def _fin(o, material, name):
    o.name = name
    o.data.materials.append(material)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)   # bake size so scale keys can pop it in
    o.select_set(False)
    return o


def box(name, size, loc, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    return _fin(o, material, name)


def ball(name, r, loc, material, scale=(1, 1, 1), sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object; o.scale = scale
    bpy.ops.object.shade_smooth()
    return _fin(o, material, name)


def cone(name, r1, r2, h, loc, material, verts=24):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=h, location=loc)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    return _fin(o, material, name)


def cyl(name, r, h, loc, material, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    return _fin(o, material, name)


def prism_roof(name, w, d, h, loc, material):
    """Gable roof: ridge along X, width w (x), depth d (y), height h."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    v = [bm.verts.new(p) for p in [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, 0, h), (x1, 0, h)]]
    for f in [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = loc; me.materials.append(material)
    return o


def accessory(owner, obj, bone_canon, world_loc, rot=(0, 0, 0)):
    """Glue obj to a bone of a character while it is still in rest pose at the origin (world metres)."""
    arm = ARM[owner]
    bpy.context.view_layer.update()
    obj.location = world_loc; obj.rotation_euler = rot
    bpy.context.view_layer.update()
    bn = rig.bone(arm, bone_canon)
    pb = arm.pose.bones[bn]
    bpy.context.view_layer.update()
    pm = arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    mw = obj.matrix_world.copy()
    obj.parent = arm; obj.parent_type = 'BONE'; obj.parent_bone = bn
    obj.matrix_parent_inverse = pm.inverted()
    obj.matrix_world = mw
    return obj


# ------------------------------------------------------------------ dress the cast
def tint(name, material):
    body = BODY[name]
    for slot in body.material_slots:
        slot.material = material


tint("Santa", RED)
tint("Kid", BLUE)
bpy.context.view_layer.update()
H = HEIGHT["Santa"]
# Santa: hat, pompom, brim, beard, belt
hz = H - 0.115
accessory("Santa", cone("SHat", 0.125, 0.02, 0.26, (0, 0, 0), RED), "head", (0, 0.0, hz + 0.18), (0.0, 0.0, 0))
accessory("Santa", cyl("SBrim", 0.135, 0.05, (0, 0, 0), WHITE), "head", (0, 0, hz + 0.055))
accessory("Santa", ball("SPom", 0.045, (0, 0, 0), WHITE), "head", (0, 0.01, hz + 0.33))
accessory("Santa", ball("SBeard", 0.115, (0, 0, 0), WHITE, scale=(1.0, 0.7, 1.15)), "head", (0, -0.075, hz - 0.1))
accessory("Santa", ball("SStache", 0.05, (0, 0, 0), WHITE, scale=(1.5, 0.6, 0.5)), "head", (0, -0.115, hz - 0.015))
accessory("Santa", cyl("SBelt", 0.205, 0.085, (0, 0, 0), BLACK), "pelvis", (0, 0, H * 0.55))
accessory("Santa", box("SBuckle", (0.07, 0.02, 0.07), (0, 0, 0), GOLD), "pelvis", (0, -0.205, H * 0.55))
# Kid: beanie
KH = HEIGHT["Kid"]
kz = KH - 0.075
accessory("Kid", ball("KBeanie", 0.1, (0, 0, 0), WHITE, scale=(1.05, 1.05, 0.85)), "head", (0, 0.0, kz + 0.04))
accessory("Kid", ball("KPom", 0.03, (0, 0, 0), RED), "head", (0, 0, kz + 0.12))

# ------------------------------------------------------------------ night sky, moon, stars
SKYN = sky(sun_elevation=-6, sun_heading=150, strength=0.08, sun_energy=0.0)
SKYN["sun"].energy = 0.0
moon = bpy.data.lights.new("Moon", 'SUN'); moon.energy = 0.9; moon.color = (0.55, 0.7, 1.0); moon.angle = math.radians(3)
mo = bpy.data.objects.new("Moon", moon); sc.collection.objects.link(mo); mo.rotation_euler = (math.radians(52), 0, math.radians(215))
ball("MoonDisc", 7, (-60, 140, 85), M("MoonM", (1, 1, 0.9), 0.4, emit=(1.0, 0.97, 0.85), st=6.0))
import random
rs = random.Random(3)
STARM = M("StarM", (1, 1, 1), 0.3, emit=(1, 1, 1), st=12.0)
st0 = ball("Star0", 0.35, (0, 0, -500), STARM, sub=1)
for i in range(160):
    a = rs.uniform(0, math.tau); el = rs.uniform(0.25, 1.2); R = 170
    p = (R * math.cos(a) * math.cos(el), R * math.sin(a) * math.cos(el) + 40, R * math.sin(el))
    c = st0.copy(); sc.collection.objects.link(c); c.location = p; c.scale = [rs.uniform(0.5, 1.4)] * 3

# ------------------------------------------------------------------ the town (set A, around the origin)
SNOW = snow_material()
ground(SNOW, size=420, center=(0, 0), flat_spots=[(0, 8, 14), (60, 0, 14)], bumps=0.25)


def house(x, y, w=8.0, d=6.0, h=3.6, rot=0.0, wall=None, roof=None, lit=True):
    w_ = wall or M(f"W{x}{y}", (0.8, 0.45, 0.3), 0.9)
    r_ = roof or M(f"R{x}{y}", (0.35, 0.1, 0.12), 0.8)
    b = box(f"House{x}", (w, d, h), (x, y, h / 2), w_)
    rf = prism_roof(f"Roof{x}", w + 0.8, d + 0.9, 2.2, (x, y, h), r_)
    snow = prism_roof(f"RoofSnow{x}", w + 0.9, d + 1.0, 2.35, (x, y, h + 0.1), SNOW)
    for k in (-0.28, 0.28):
        box(f"Win{x}{k}", (1.1, 0.1, 1.1), (x + w * k, y - d / 2 - 0.03, 2.0), WINLIT if lit else NIGHTWIN)
    box(f"Door{x}", (1.0, 0.12, 2.0), (x, y - d / 2 - 0.03, 1.0), BROWN)
    return b


# main house: ridge along X; roof peak at z = 3.6 + 2.35 ~ 5.95
house(0, 8, 8.0, 6.0, 3.6, wall=M("MainWall", (0.85, 0.35, 0.25), 0.9))
box("Chimney", (0.9, 0.9, 1.6), (2.6, 8.0, 6.3), STONE)
box("ChimCap", (1.1, 1.1, 0.15), (2.6, 8.0, 7.15), SNOW)
house(-14, 12, 7, 5, 3.2); house(15, 14, 7.5, 5.5, 3.4); house(-26, 22, 8, 6, 3.6); house(30, 26, 8, 6, 3.6)
house(-9, 34, 7, 5, 3.2); house(11, 40, 8, 6, 3.4)


def pine(x, y, s=1.0):
    box(f"Tr{x}{y}", (0.35 * s, 0.35 * s, 1.0 * s), (x, y, 0.5 * s), BROWN)
    for i, (r, z) in enumerate([(1.5, 1.5), (1.15, 2.4), (0.8, 3.2)]):
        cone(f"Pine{x}{y}{i}", r * s, 0.05, 1.5 * s, (x, y, z * s), GREEN)
        cone(f"PineS{x}{y}{i}", r * s * 0.8, 0.05, 0.7 * s, (x, y, (z + 0.35) * s), SNOW)


for (px, py, ps) in [(-6, 3, 1.1), (8, 2, 1.0), (-20, 6, 1.3), (22, 6, 1.2), (-10, -4, 1.0), (13, -6, 1.1), (-3, 18, 1.4),
                     (-30, 8, 1.2), (36, 12, 1.3), (-18, 30, 1.5), (20, 34, 1.4), (4, 52, 1.6), (-22, 46, 1.5), (-40, 20, 1.5), (45, 22, 1.5)]:
    pine(px, py, ps)

# string lights along the main house eaves
for i in range(14):
    x = -4.2 + i * 0.65
    ball(f"EL{i}", 0.1, (x, 8 - 3.0 - 0.18, 3.55 + 0.05 * math.sin(i * 1.7)), LIGHTS[i % 4], sub=1)
for (lx, ly, lz, le) in [(0, 3.5, 2.4, 500), (-14, 7, 2.2, 300), (15, 9, 2.2, 300)]:
    point_light((lx, ly, lz), le, (1.0, 0.65, 0.3), "Win")

# ------------------------------------------------------------------ sleigh + reindeer
sleigh = bpy.data.objects.new("Sleigh", None); sc.collection.objects.link(sleigh)


def parent_to(o, p, loc):
    o.parent = p; o.location = loc
    return o


parent_to(box("SlBody", (1.6, 2.6, 0.55), (0, 0, 0), RED), sleigh, (0, 0, 0.55))
parent_to(box("SlBack", (1.6, 0.3, 1.0), (0, 0, 0), RED), sleigh, (0, 1.2, 1.05))
parent_to(box("SlFront", (1.6, 0.3, 0.7), (0, 0, 0), RED), sleigh, (0, -1.25, 0.95))
parent_to(box("SlTrim", (1.7, 2.7, 0.1), (0, 0, 0), GOLD), sleigh, (0, 0, 0.88))
for sx in (-0.65, 0.65):
    parent_to(box(f"Run{sx}", (0.1, 3.2, 0.1), (0, 0, 0), GOLD), sleigh, (sx, 0, 0.12))
    parent_to(box(f"RunP{sx}", (0.1, 0.1, 0.45), (0, 0, 0), GOLD), sleigh, (sx, -0.7, 0.35))
    parent_to(box(f"RunQ{sx}", (0.1, 0.1, 0.45), (0, 0, 0), GOLD), sleigh, (sx, 0.9, 0.35))
parent_to(ball("Sack", 0.7, (0, 0, 0), M("Sack", (0.6, 0.45, 0.25), 0.9), scale=(1, 0.9, 1.1)), sleigh, (0, 0.55, 1.35))
for i, c in enumerate(GIFTC[:3]):
    parent_to(box(f"SlGift{i}", (0.4, 0.4, 0.4), (0, 0, 0), M(f"SG{i}", c, 0.5)), sleigh, (-0.35 + 0.35 * i, -0.4, 1.0))
for k, (dx, dy) in enumerate([(-0.55, -2.6), (0.55, -2.6), (-0.55, -4.1), (0.55, -4.1)]):
    deer_b = M(f"Deer{k}", (0.45, 0.27, 0.13), 0.9)
    parent_to(box(f"DBody{k}", (0.45, 0.95, 0.5), (0, 0, 0), deer_b), sleigh, (dx, dy, 0.95))
    parent_to(box(f"DNeck{k}", (0.2, 0.2, 0.5), (0, 0, 0), deer_b), sleigh, (dx, dy - 0.5, 1.3))
    parent_to(box(f"DHead{k}", (0.24, 0.4, 0.24), (0, 0, 0), deer_b), sleigh, (dx, dy - 0.7, 1.55))
    parent_to(ball(f"DNose{k}", 0.07, (0, 0, 0), M(f"Nose{k}", (1, 0.1, 0.1), 0.3, emit=(1, 0.1, 0.1), st=6.0 if k == 0 else 0.0) if k == 0 else BLACK),
              sleigh, (dx, dy - 0.93, 1.5))
    for lx in (-0.12, 0.12):
        for ly in (-0.3, 0.3):
            parent_to(box(f"DLeg{k}{lx}{ly}", (0.09, 0.09, 0.7), (0, 0, 0), deer_b), sleigh, (dx + lx, dy + ly, 0.35))
    for ax in (-0.1, 0.1):
        parent_to(box(f"DAnt{k}{ax}", (0.04, 0.04, 0.38), (0, 0, 0), BROWN), sleigh, (dx + ax, dy - 0.7, 1.85))
    parent_to(box(f"DRein{k}", (0.04, 1.5 + (0 if k < 2 else 1.5), 0.04), (0, 0, 0), BLACK), sleigh, (dx * 0.4, dy + 0.9, 1.0))
point_light((0, 0, 0), 0, (1, 0.8, 0.5), "x")
sl_light = point_light((0, 0, 0), 150, (1.0, 0.75, 0.4), "SleighLight"); sl_light.parent = sleigh; sl_light.location = (0, 0.4, 2.0)

# sleigh keys. Visible only in shots 3-4; parked away otherwise.
sleigh.rotation_mode = 'XYZ'
key(sleigh, 1, loc=(0, -400, -300), rot=(0, 0, 0), interp='CONSTANT')
key(sleigh, F(T[2]) - 1, loc=(0, -400, -300), rot=(0, 0, 0), interp='CONSTANT')
# shot 3 (sky): flies left->right across the sky, yawed to point +X
key(sleigh, F(T[2]), loc=(-26, 6, 13), rot=(math.radians(8), 0, math.radians(-90)), interp='LINEAR')
key(sleigh, F(T[3]) - 1, loc=(26, 6, 15), rot=(math.radians(-4), 0, math.radians(-90)), interp='CONSTANT')
# shot 4: lands on the roof ridge (sleigh points along the ridge, -X), glides in then settles
key(sleigh, F(T[3]), loc=(-20, 6, 10), rot=(math.radians(10), 0, math.radians(90)), interp='EASEOUT')
key(sleigh, F(T[3]) + int(1.9 * FPS), loc=(-1.2, 8, 5.85), rot=(0, 0, math.radians(90)), interp='CONSTANT')
key(sleigh, F(T[4]) - 1, loc=(-1.2, 8, 5.85), rot=(0, 0, math.radians(90)), interp='CONSTANT')
key(sleigh, F(T[4]), loc=(0, -400, -300), rot=(0, 0, 0), interp='CONSTANT')

# ------------------------------------------------------------------ the living room (set B at x=60)
RX, RY = 60.0, 0.0
box("Floor", (11, 9, 0.2), (RX, RY, -0.1), FLOOR)
box("Rug", (5.0, 3.4, 0.03), (RX, RY - 0.2, 0.02), RUG)
box("WallBack", (11, 0.3, 3.4), (RX, RY + 4.5, 1.7), WALL)
box("WallL", (0.3, 9, 3.4), (RX - 5.5, RY, 1.7), WALL)
box("WallR", (0.3, 9, 3.4), (RX + 5.5, RY, 1.7), WALL)
box("Ceiling", (11, 9, 0.2), (RX, RY, 3.45), WALL)
box("Baseboard", (11, 0.1, 0.2), (RX, RY + 4.33, 0.1), BROWN)
# fireplace (centre-right of back wall)
FX = RX + 1.3
box("Hearth", (2.6, 0.9, 0.12), (FX, RY + 3.85, 0.06), STONE)
box("FPLeft", (0.5, 0.9, 1.7), (FX - 1.0, RY + 4.0, 0.85), STONE)
box("FPRight", (0.5, 0.9, 1.7), (FX + 1.0, RY + 4.0, 0.85), STONE)
box("FPTop", (2.5, 0.9, 0.35), (FX, RY + 4.0, 1.85), STONE)
box("Mantel", (3.0, 1.1, 0.14), (FX, RY + 3.95, 2.1), BROWN)
box("FPBack", (1.5, 0.2, 1.7), (FX, RY + 4.33, 0.85), BLACK)
box("Logs", (1.0, 0.25, 0.2), (FX, RY + 4.1, 0.2), BROWN)
for i in range(3):
    cone(f"Flame{i}", 0.22 - 0.04 * i, 0.02, 0.8 - 0.1 * i, (FX - 0.3 + 0.3 * i, RY + 4.1, 0.65), FIRE, verts=8)
point_light((FX, RY + 3.2, 0.9), 450, (1.0, 0.5, 0.15), "FireLight")
# garland on mantel + candles
for i in range(9):
    ball(f"Gar{i}", 0.12, (FX - 1.3 + i * 0.33, RY + 3.82, 2.22), GREEN, sub=1)
    if i % 2 == 0:
        ball(f"GarL{i}", 0.06, (FX - 1.3 + i * 0.33, RY + 3.7, 2.3), LIGHTS[(i // 2) % 4], sub=1)
# existing stockings on the mantel; the kid hangs the last one (SockNew) in shot 2
for i, x in enumerate([-1.1, -0.5, 0.5]):
    box(f"SockA{i}", (0.22, 0.12, 0.5), (FX + x, RY + 3.55, 1.8), RED if i != 1 else M("SockG", (0.1, 0.55, 0.2), 0.7))
    box(f"SockT{i}", (0.26, 0.15, 0.12), (FX + x, RY + 3.55, 2.02), WHITE)
sock = box("SockNew", (0.24, 0.12, 0.55), (FX + 1.1, RY + 3.55, 1.8), M("SockB", (0.8, 0.1, 0.1), 0.7))
sockT = box("SockNewT", (0.28, 0.15, 0.12), (FX + 1.1, RY + 3.55, 2.02), WHITE)
for o in (sock, sockT):
    key(o, 1, scale=0.001); key(o, F(T[1] + 1.15), scale=0.001, interp='EASEOUT'); key(o, F(T[1] + 1.4), scale=1.0)
# window (left of fireplace), night snow outside
WXC = RX - 1.6
box("WinFrame", (2.1, 0.12, 1.8), (WXC, RY + 4.3, 1.9), WHITE)
box("WinGlass", (1.9, 0.08, 1.6), (WXC, RY + 4.25, 1.9), NIGHTWIN)
box("WinBarV", (0.08, 0.1, 1.6), (WXC, RY + 4.22, 1.9), WHITE)
box("WinBarH", (1.9, 0.1, 0.08), (WXC, RY + 4.22, 1.9), WHITE)
# Christmas tree (left)
TX, TY = RX - 4.0, RY + 2.4
cyl("TreeTrunk", 0.18, 0.5, (TX, TY, 0.25), BROWN)
for i, (r, z, hh) in enumerate([(1.35, 0.9, 1.3), (1.05, 1.65, 1.2), (0.75, 2.3, 1.1)]):
    cone(f"TreeC{i}", r, 0.06, hh, (TX, TY, z + hh / 2 - 0.25), GREEN)
ball("TreeStar", 0.2, (TX, TY, 3.0), STAR, sub=2)
for i in range(26):
    a = i * 2.4; zz = 0.9 + (i % 13) * 0.14; rr = max(0.15, 1.15 - (zz - 0.7) * 0.4)
    ball(f"Orn{i}", 0.075, (TX + rr * 0.82 * math.cos(a), TY + rr * 0.82 * math.sin(a) - 0.05, zz), ORN[i % 3] if i % 2 else LIGHTS[i % 4], sub=1)
point_light((TX + 0.2, TY - 0.8, 2.0), 260, (1.0, 0.8, 0.5), "TreeLight")
# gifts under the tree
for i, (gx, gy, gs) in enumerate([(-1.0, -0.9, 0.5), (-0.4, -1.3, 0.4), (0.6, -1.1, 0.55), (1.0, -0.3, 0.38), (-1.4, 0.0, 0.45)]):
    gm = M(f"GB{i}", GIFTC[i % 5], 0.5)
    box(f"Gift{i}", (gs, gs, gs * 0.9), (TX + gx, TY + gy, gs * 0.45), gm, (0, 0, math.radians(i * 23)))
    box(f"GiftR{i}", (gs * 1.02, gs * 0.14, gs * 0.92), (TX + gx, TY + gy, gs * 0.45), GOLD, (0, 0, math.radians(i * 23)))
# the big glowing gift Santa leaves (appears at t = T[5] + 2.0)
GX, GY = TX + 2.1, TY - 1.5
big = box("BigGift", (0.75, 0.75, 0.7), (GX, GY, 0.35 + 0.02), M("BigG", (0.85, 0.08, 0.1), 0.3, emit=(0.9, 0.2, 0.1), st=0.6))
bigR1 = box("BigR1", (0.8, 0.12, 0.74), (GX, GY, 0.37), GLOW)
bigR2 = box("BigR2", (0.12, 0.8, 0.74), (GX, GY, 0.37), GLOW)
bow = ball("BigBow", 0.2, (GX, GY, 0.82), GLOW, scale=(1.6, 0.8, 0.8), sub=2)
for o in (big, bigR1, bigR2, bow):
    key(o, 1, scale=0.001); key(o, F(T[5] + 1.95), scale=0.001, interp='EASEOUT'); key(o, F(T[5] + 2.2), scale=1.0)
gl = point_light((GX, GY, 0.9), 0, (1.0, 0.8, 0.35), "GiftGlowLight")
for tt, e in ((0, 0), (T[5] + 1.9, 0), (T[5] + 2.3, 260)):
    gl.data.energy = e; gl.data.keyframe_insert("energy", frame=max(1, F(tt)))
# soft room fill so faces read
point_light((RX, RY - 3.2, 2.9), 150, (1.0, 0.85, 0.7), "RoomFill")
point_light((RX + 1.0, RY - 1.5, 3.0), 120, (1.0, 0.85, 0.7), "RoomFill2")

# snow falling outside + a little inside window glow
falling("Snow", (0, 10), 90, height=22, density=0.5, flake=0.05, glow=2.0)

# ------------------------------------------------------------------ shots
# 1  establishing: aerial push-in over Blockville
away("Santa", 0); away("Kid", 0)
shot(T[0], T[1], (-6, -26, 16), (-1, -14, 9.5), (0, 10, 3.5), (0, 8, 4.0), lens=26, fstop=5.6)

# 2  the kid hangs a stocking
KP = (FX + 0.7, RY + 2.4, 0)
pose("Kid", T[1], KP, face(KP, (FX + 1.1, RY + 3.55)))
act("Kid", "Interact", T[1], T[1] + 1.4, offset=0.0)
act("Kid", "Idle_Loop", T[1] + 1.4, blend=0.3)
away("Kid", T[2])
shot(T[1], T[2], (FX - 1.0, RY - 2.6, 1.7), (FX + 0.1, RY - 1.6, 1.55), (FX + 0.7, RY + 3.0, 1.2), (FX + 1.0, RY + 3.0, 1.25), lens=30, fstop=3.5)

# 3  bells ring: sleigh flies across the night sky
shot(T[2], T[3], (0, -11, 5), (2, -11, 6), (-17, 6, 13), (16, 6, 14.5), lens=34, fstop=8.0)

# 4  the sleigh lands on the rooftop; Santa steps out
SP = (1.35, 8.0, 6.0)
pose("Santa", T[3], (0, -400, -300)); pose("Santa", T[3] + 2.0, SP, face(SP, (0, -10)))
act("Santa", "Idle_Loop", T[3] + 2.0)
shot(T[3], T[4], (-3.0, -10.0, 5.0), (2.5, -9.0, 6.6), (-8, 8, 8), (0.6, 8, 6.9), lens=30, fstop=6.0)

# 5  Santa slides down the chimney into the living room
SF = (FX - 0.2, RY + 2.6, 0)
pose("Santa", T[4], (SF[0], SF[1], 3.6), 180.0 + 180.0, interp='EASEIN')
pose("Santa", T[4] + 0.75, SF, face(SF, (RX, RY - 5)))
act("Santa", "Idle_Loop", T[4])
act("Santa", "Idle_Talking_Loop", T[4] + 1.2, blend=0.4)
burst("Soot", (FX, RY + 3.6, 0.6), T[4] + 0.7, 70, 0.05, 2.2, (0.9, 0.55, 0.2), life=30, gravity=0.4, radius=0.5, glow=5.0)
flash("FireFlash", (FX, RY + 3.0, 0.9), T[4] + 0.72, energy=900, color=(1.0, 0.5, 0.15), decay=0.5)
shot(T[4], T[5], (FX - 2.2, RY - 3.3, 1.4), (FX - 0.6, RY - 2.5, 1.5), (FX - 0.1, RY + 3.0, 0.9), (FX - 0.2, RY + 2.8, 1.1), lens=30, fstop=3.2)

# 6  Santa places a glowing gift under the tree
W1 = (FX - 0.2, RY + 2.6, 0); W2 = (GX + 0.9, GY + 0.45, 0)
t_arr = walk_to("Santa", "Walk_Loop", T[5], W1, W2, then=None, speed_scale=1.0)
act("Santa", "Fixing_Kneeling", t_arr, blend=0.3)
pose("Santa", t_arr, W2, face(W2, (GX, GY)))
burst("GiftSparks", (GX, GY, 0.8), T[5] + 2.0, 180, 0.016, 1.4, (1.0, 0.7, 0.2), life=45, gravity=0.15, radius=0.35, glow=3.5)
flash("GiftFlash", (GX, GY, 1.2), T[5] + 2.0, energy=700, color=(1.0, 0.8, 0.4), decay=0.8)
shot(T[5], T[6], (GX - 1.6, GY - 3.6, 1.35), (GX - 0.6, GY - 3.0, 1.2), (GX + 0.6, GY + 0.3, 0.9), (GX + 0.5, GY + 0.2, 0.95), lens=30, fstop=3.5)

# 7  the kid wakes and gasps
away("Santa", T[6])
KP2 = (GX - 1.0, GY - 0.5, 0)
CAM7 = (KP2[0] + 0.5, KP2[1] - 2.6, 1.0)
pose("Kid", T[6], KP2, face(KP2, CAM7))
act("Kid", "Idle_Loop", T[6]); act("Kid", "Hit_Chest", T[6] + 0.35, blend=0.2); act("Kid", "Dance_Loop", T[6] + 1.5, blend=0.3)
shot(T[6], T[7], (KP2[0] + 0.7, KP2[1] - 3.0, 1.1), (KP2[0] + 0.5, KP2[1] - 2.2, 1.05), (KP2[0] + 0.45, KP2[1], 0.85), (KP2[0] + 0.5, KP2[1], 0.9), lens=32, fstop=3.0)

# 8  pull back: the whole room, kid and gift
mid = T[7] + 3.2
shot(T[7], mid, (RX + 0.5, RY - 3.6, 1.5), (RX + 0.8, RY - 4.6, 1.7), (GX - 0.5, GY - 1.0, 0.9), (GX - 1.0, GY - 0.5, 1.1), lens=26, fstop=4.0)
shot(mid, T[8], (RX + 0.8, RY - 4.6, 1.7), (RX + 0.4, RY - 5.1, 2.0), (RX - 0.8, RY + 0.4, 1.2), (RX - 0.5, RY + 1.0, 1.4), lens=24, fstop=4.5)

finish("story")
