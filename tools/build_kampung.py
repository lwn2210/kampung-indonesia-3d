#!/usr/bin/env python3
"""Build a low-poly stylised Indonesian village (kampung) as a single .GLB.
Game-ready: Y-up, metres, origin at village centre, merged where sensible.
Colours are flat SimpleMaterials so it opens cleanly in Blender / Unity / Godot.
"""
import math, os
import numpy as np
import trimesh

OUT = os.path.expanduser("~/workspace/your_files/kampung-indonesia-3d/kampung-indonesia-3d.glb")

# ---------- palette ----------
GRASS   = (124, 182, 90)
GRASS2  = (104, 164, 82)
ROAD    = (201, 168, 118)
SOIL    = (138, 107, 74)
RICE    = (93, 168, 90)
WATER   = (110, 190, 205)
POND    = (86, 164, 196)
WOOD    = (122, 82, 48)
WOOD_L  = (166, 124, 82)
BAMBOO  = (201, 180, 88)
CREAM   = (242, 230, 201)
WHITE   = (245, 242, 232)
TEAL    = (127, 181, 168)
ROOF    = (184, 84, 46)
ROOF_D  = (140, 66, 38)
THATCH  = (217, 179, 106)
STONE   = (154, 154, 154)
STONE_D = (110, 110, 110)
DARK    = (60, 42, 28)
GOLD    = (212, 175, 55)
GREEN   = (62, 158, 77)
GREEN_D = (46, 130, 62)
TRUNK   = (138, 107, 66)
RED     = (178, 62, 48)
BLUE    = (70, 110, 170)

def mat(color):
    return trimesh.visual.material.SimpleMaterial(diffuse=np.array([*color, 255], dtype=np.uint8))

def coloured(mesh, color):
    mesh.visual.material = mat(color)
    return mesh

def box(size, pos, color, rot_y=0.0):
    m = trimesh.creation.box(extents=size)
    if rot_y:
        m.apply_transform(trimesh.transformations.rotation_matrix(rot_y, [0, 1, 0]))
    m.apply_translation(pos)
    return coloured(m, color)

def cyl(r, h, pos, color, sections=12, rot_x=0.0, rot_z=0.0):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    m.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]))  # Z-axis -> Y-axis
    if rot_x:
        m.apply_transform(trimesh.transformations.rotation_matrix(rot_x, [1, 0, 0]))
    if rot_z:
        m.apply_transform(trimesh.transformations.rotation_matrix(rot_z, [0, 0, 1]))
    m.apply_translation(pos)
    return coloured(m, color)

def cone(r, h, pos, color, sections=4, rot_y=0.0):
    m = trimesh.creation.cone(radius=r, height=h, sections=sections)
    m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2, [1, 0, 0]))  # +Z -> +Y, base at y=0
    if rot_y:
        m.apply_transform(trimesh.transformations.rotation_matrix(rot_y, [0, 1, 0]))
    m.apply_translation(pos)
    return coloured(m, color)

def sphere(r, pos, color, subdiv=2, scale=(1, 1, 1)):
    m = trimesh.creation.icosphere(subdivisions=subdiv, radius=r)
    m.apply_scale(scale)
    m.apply_translation(pos)
    return coloured(m, color)

def rot_y_mesh(mesh, angle, x, z):
    mesh.apply_transform(trimesh.transformations.rotation_matrix(angle, [0, 1, 0]))
    mesh.apply_translation([x, 0, z])
    return mesh

def gable_roof(L, W, H, y, color):
    """Two sloped slabs meeting at a ridge. Returns list of meshes, local coords."""
    half = W / 2 + 0.5
    slope = math.hypot(half, H)
    ang = math.atan2(H, half)
    out = []
    for side in (-1, 1):
        m = trimesh.creation.box(extents=[L + 0.8, 0.18, slope + 0.3])
        # rotate about X, then place so top edge meets ridge
        m.apply_transform(trimesh.transformations.rotation_matrix(side * ang, [1, 0, 0]))
        # centre of slab: x=0, y = y+H/2, z = side * half/2  (approx, slabs overlap at ridge - fine for low-poly)
        m.apply_translation([0, y + H / 2, side * half / 2])
        out.append(coloured(m, color))
    # ridge beam
    out.append(box([L + 0.9, 0.22, 0.3], [0, y + H + 0.05, 0], WOOD))
    # gable triangles (thin triangular plates) at both ends
    for sx in (-1, 1):
        cx = sx * L / 2
        th = 0.15
        verts = np.array([
            [cx-th/2, y, -W/2], [cx+th/2, y, -W/2],
            [cx-th/2, y,  W/2], [cx+th/2, y,  W/2],
            [cx-th/2, y+H, 0],  [cx+th/2, y+H, 0]], dtype=float)
        faces = np.array([
            [0, 2, 4], [1, 5, 3],          # front / back triangle
            [0, 1, 3], [0, 3, 2],          # bottom
            [2, 3, 5], [2, 5, 4],          # north slope edge
            [0, 4, 5], [0, 5, 1],          # south slope edge
        ])
        out.append(coloured(trimesh.Trimesh(vertices=verts, faces=faces, process=True), CREAM))
    return out

meshes = []
def add(m):
    if isinstance(m, (list, tuple)):
        meshes.extend(m)
    else:
        meshes.append(m)

# ---------- ground & roads ----------
add(box([70, 0.5, 70], [0, -0.25, 0], GRASS))
add(box([70, 0.08, 5.0], [0, 0.04, 0], ROAD))          # main road E-W
add(box([4.0, 0.08, 70], [-2, 0.04, 0], ROAD))         # cross road N-S
# grass patches / paths to houses
for x, z in [(-14, -6), (2, -6), (14, -6), (-12, 7), (0, 8), (12, 7)]:
    add(box([3, 0.06, 6], [x, 0.03, z], (176, 150, 104)))

# ---------- rice fields (sawah) ----------
def sawah(cx, cz, w=13, d=9):
    add(box([w, 0.25, d], [cx, 0.12, cz], WATER))
    # bunds
    add(box([w + 0.6, 0.35, 0.5], [cx, 0.17, cz - d/2], SOIL))
    add(box([w + 0.6, 0.35, 0.5], [cx, 0.17, cz + d/2], SOIL))
    add(box([0.5, 0.35, d], [cx - w/2, 0.17, cz], SOIL))
    add(box([0.5, 0.35, d], [cx + w/2, 0.17, cz], SOIL))
    # rice tufts in rows
    tufts = []
    for ix in range(6):
        for iz in range(4):
            tx = cx - w/2 + 1.5 + ix * (w - 3) / 5
            tz = cz - d/2 + 1.5 + iz * (d - 3) / 3
            t = trimesh.creation.cone(radius=0.35, height=0.6, sections=6)
            t.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2, [1, 0, 0]))
            t.apply_translation([tx, 0.25, tz])
            tufts.append(coloured(t, RICE))
    add(tufts)

sawah(-26, -12)
sawah(-26, 10)
sawah(27, -13)
sawah(27, 12, w=11, d=8)

# ---------- trees ----------
def palm(x, z, h=5.0, lean=0.08):
    parts = []
    trunk = trimesh.creation.cylinder(radius=0.16, height=h, sections=8)
    trunk.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]))
    trunk.apply_transform(trimesh.transformations.rotation_matrix(lean, [0, 0, 1]))
    trunk.apply_translation([x, h/2, z])
    parts.append(coloured(trunk, TRUNK))
    top = np.array([x + lean * h, h, z])
    for i in range(7):
        a = i / 7 * 2 * math.pi
        fr = trimesh.creation.box(extents=[0.55, 0.07, 2.4])
        fr.apply_transform(trimesh.transformations.rotation_matrix(-0.6, [1, 0, 0]))
        fr.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 1, 0]))
        fr.apply_translation(top + [math.sin(a) * 0.9, -0.25, math.cos(a) * 0.9])
        parts.append(coloured(fr, GREEN))
    for i in range(3):
        parts.append(sphere(0.22, top + [math.cos(i*2.1)*0.3, -0.15, math.sin(i*2.1)*0.3], WOOD))
    add(parts)

def leafy_tree(x, z, s=1.0):
    _tr = trimesh.creation.cylinder(radius=0.22*s, height=2.2*s, sections=8)
    _tr.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]))
    parts = [coloured(_tr, TRUNK)]
    parts[0].apply_translation([x, 1.1*s, z])
    for dx, dy, dz, r, c in [(0, 2.8, 0, 1.6, GREEN), (0.9, 2.3, 0.4, 1.1, GREEN_D), (-0.8, 2.4, -0.4, 1.1, GREEN), (0.2, 3.4, -0.3, 1.0, GREEN)]:
        parts.append(sphere(r*s, [x+dx*s, dy*s, z+dz*s], c))
    add(parts)

def banana(x, z):
    _bt = trimesh.creation.cylinder(radius=0.18, height=2.4, sections=8)
    _bt.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]))
    parts = [coloured(_bt, (120, 180, 90))]
    parts[0].apply_translation([x, 1.2, z])
    for i in range(5):
        a = i / 5 * 2 * math.pi
        leaf = trimesh.creation.box(extents=[0.9, 0.05, 2.0])
        leaf.apply_transform(trimesh.transformations.rotation_matrix(-0.7, [1, 0, 0]))
        leaf.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 1, 0]))
        leaf.apply_translation([x + math.sin(a)*0.7, 2.5, z + math.cos(a)*0.7])
        parts.append(coloured(leaf, (88, 190, 90)))
    add(parts)

for x, z in [(-19, -18), (-8, -19), (8, -19), (20, -19), (-20, 20), (8, 20), (30, -2), (-32, -2), (18, 2), (-8, 4)]:
    palm(x, z, h=4.5 + (abs(x) % 3))
for x, z in [(-18, -5), (18, -18), (-24, 20), (24, -20), (5, 18), (-5, -20)]:
    leafy_tree(x, z, s=0.9 + (abs(x+z) % 3) * 0.15)
banana(-17, -8); banana(17, 10); banana(-10, 18)

# ---------- houses ----------
def house_biasa(x, z, rot, wall=CREAM, roof=ROOF, w=5.5, d=4.5):
    local = []
    local.append(box([w+0.6, 0.4, d+0.6], [0, 0.2, 0], STONE))
    local.append(box([w, 2.6, d], [0, 1.7, 0], wall))
    local.append(box([1.0, 1.9, 0.15], [0, 1.35, d/2+0.02], DARK))          # door
    local.append(box([0.9, 0.9, 0.12], [-1.7, 1.9, d/2+0.02], (90, 140, 180))) # windows
    local.append(box([0.9, 0.9, 0.12], [1.7, 1.9, d/2+0.02], (90, 140, 180)))
    local.append(box([0.12, 0.9, 0.9], [w/2+0.02, 1.9, 0], (90, 140, 180)))
    local.extend(gable_roof(w, d, 1.8, 3.0, roof))
    # side pillars / trim
    for sx in (-1, 1):
        local.append(box([0.25, 2.6, 0.25], [sx*w/2, 1.7, d/2], WOOD))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))

def house_joglo(x, z, rot):
    local = []
    local.append(box([7.0, 0.5, 6.0], [0, 0.25, 0], STONE))
    local.append(box([5.8, 2.8, 4.8], [0, 1.9, 0], WOOD_L))
    local.append(box([1.1, 2.0, 0.15], [0, 1.5, 2.42], DARK))
    for sx in (-1, 1):
        local.append(box([1.0, 1.0, 0.12], [sx*1.9, 2.0, 2.42], (90, 140, 180)))
        local.append(cyl(0.18, 2.8, [sx*2.6, 1.9, 2.2], WOOD, sections=8))
    # tiered pyramid roof
    local.append(cone(4.6, 2.4, [0, 3.3, 0], ROOF, sections=4, rot_y=math.pi/4))
    local.append(box([3.2, 0.5, 3.2], [0, 4.6, 0], WOOD))
    local.append(cone(2.4, 1.5, [0, 4.85, 0], ROOF_D, sections=4, rot_y=math.pi/4))
    local.append(sphere(0.25, [0, 6.4, 0], GOLD))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))

def house_panggung(x, z, rot):
    local = []
    for sx in (-1, 0, 1):
        for sz in (-1, 1):
            local.append(cyl(0.16, 1.3, [sx*2.2, 0.65, sz*1.8], WOOD, sections=8))
    local.append(box([5.6, 0.3, 4.4], [0, 1.45, 0], WOOD_L))
    local.append(box([5.0, 2.4, 4.0], [0, 2.8, 0], TEAL))
    local.append(box([1.0, 1.8, 0.15], [0, 2.5, 2.02], DARK))
    local.append(box([0.9, 0.9, 0.12], [-1.6, 3.0, 2.02], (90, 140, 180)))
    local.append(box([0.9, 0.9, 0.12], [1.6, 3.0, 2.02], (90, 140, 180)))
    # stairs
    for i in range(3):
        local.append(box([1.2, 0.18, 0.4], [0, 0.25 + i*0.4, 2.6 + i*0.35], WOOD))
    local.extend(gable_roof(5.6, 4.6, 1.9, 4.0, THATCH))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))

house_joglo(-14, -12, 0)            # joglo besar, menghadap jalan (selatan)
house_panggung(2, -13, 0)           # rumah panggung
house_biasa(14, -12, 0, wall=CREAM, roof=ROOF)
house_biasa(0, 15, math.pi, wall=WHITE, roof=ROOF_D)   # menghadap utara (jalan)
house_biasa(13, 15, math.pi, wall=(232, 214, 180), roof=ROOF)

# warung kecil di pinggir jalan
local = []
local.append(box([4.0, 0.3, 3.4], [0, 0.15, 0], STONE))
local.append(box([3.6, 2.4, 3.0], [0, 1.5, 0], (240, 220, 180)))
local.append(box([3.8, 0.15, 1.2], [0, 2.4, 1.9], RED))   # awning
local.append(box([1.6, 0.25, 0.2], [0, 2.9, 1.55], RED))  # papan nama
local.append(box([1.0, 1.8, 0.12], [-0.8, 1.2, 1.52], DARK))
local.append(box([1.2, 1.0, 0.12], [0.9, 1.7, 1.52], (90, 140, 180)))
local.extend(gable_roof(4.2, 3.6, 1.4, 2.7, ROOF))
for m in local:
    add(rot_y_mesh(m, 0, 22, -8))

# ---------- masjid ----------
local = []
local.append(box([8.0, 0.5, 7.0], [0, 0.25, 0], STONE))
local.append(box([7.0, 3.6, 6.0], [0, 2.3, 0], WHITE))
local.append(box([1.2, 2.0, 0.15], [0, 1.5, 3.02], (40, 90, 120)))
for sx in (-1, 1):
    local.append(box([1.0, 1.2, 0.12], [sx*2.2, 2.4, 3.02], (90, 140, 180)))
    local.append(cyl(0.35, 6.5, [sx*3.2, 3.25, 2.6], WHITE, sections=10))
    local.append(cone(0.55, 1.0, [sx*3.2, 6.5, 2.6], GOLD, sections=8))
    local.append(sphere(0.18, [sx*3.2, 7.15, 2.6], GOLD))
# dome (sphere sunk into roof)
local.append(sphere(1.9, [0, 4.1, 0], (46, 139, 139), subdiv=3, scale=(1, 0.85, 1)))
local.append(cyl(0.08, 0.9, [0, 5.9, 0], GOLD, sections=8))
local.append(sphere(0.22, [0, 6.4, 0], GOLD))
for m in local:
    add(rot_y_mesh(m, math.pi, -12, 14))

# ---------- saung / bale, sumur, gapura ----------
def saung(x, z, rot):
    local = []
    local.append(box([4.0, 0.35, 3.4], [0, 0.5, 0], WOOD_L))
    for sx in (-1, 1):
        for sz in (-1, 1):
            local.append(box([0.22, 2.2, 0.22], [sx*1.8, 1.4, sz*1.5], WOOD))
    local.append(cone(3.0, 1.8, [0, 2.5, 0], THATCH, sections=4, rot_y=math.pi/4))
    local.append(box([3.2, 0.15, 0.5], [0, 1.1, 0], WOOD))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))
saung(20, 18, 0.4)
saung(-20, -5, -0.3)

# sumur
add(cyl(0.9, 1.0, [-8, 0.5, 6], STONE, sections=14))
add(cyl(0.75, 0.1, [-8, 0.95, 6], (30, 60, 90), sections=14))
for sx in (-1, 1):
    add(box([0.15, 1.6, 0.15], [-8 + sx*0.8, 1.6, 6], WOOD))
add(box([2.2, 0.12, 1.4], [-8, 2.5, 6], ROOF, rot_y=0))
add(box([0.3, 0.3, 0.3], [-8, 1.2, 6], WOOD))

# gapura desa di ujung barat jalan
for sx in (-1, 1):
    add(box([0.9, 3.4, 0.9], [-30, 1.7, sx*2.8], RED))
    add(box([1.1, 0.3, 1.1], [-30, 3.5, sx*2.8], GOLD))
add(box([1.0, 0.7, 6.5], [-30, 3.6, 0], WOOD))
add(cone(1.2, 0.9, [-30, 3.95, -2.8], ROOF, sections=4, rot_y=math.pi/4))
add(cone(1.2, 0.9, [-30, 3.95, 2.8], ROOF, sections=4, rot_y=math.pi/4))


# ---------- warga (villagers) ----------
def person(x, z, rot, shirt, pants, skin=(212, 172, 132), hat=None, scale=1.0):
    """Low-poly person, local origin at feet, facing +Z. hat: 'caping'|'peci'|'hijab'|None"""
    local = []
    # legs
    local.append(box([0.16, 0.7, 0.18], [-0.12, 0.35, 0], pants))
    local.append(box([0.16, 0.7, 0.18], [0.12, 0.35, 0], pants))
    # body / shirt
    local.append(box([0.5, 0.65, 0.28], [0, 1.02, 0], shirt))
    # arms
    local.append(box([0.12, 0.55, 0.12], [-0.32, 0.95, 0], shirt))
    local.append(box([0.12, 0.55, 0.12], [0.32, 0.95, 0], shirt))
    # head
    local.append(sphere(0.19, [0, 1.55, 0], skin))
    if hat == 'caping':  # topi petani dari anyaman
        local.append(cone(0.38, 0.18, [0, 1.68, 0], THATCH, sections=12))
    elif hat == 'peci':
        local.append(cyl(0.19, 0.12, [0, 1.72, 0], DARK, sections=10))
    elif hat == 'hijab':
        local.append(sphere(0.23, [0, 1.56, -0.02], shirt, scale=(1, 1.05, 1)))
        local.append(box([0.3, 0.35, 0.12], [0, 1.25, -0.18], shirt))
    # scale (for children) then rotate/translate
    for m in local:
        if scale != 1.0:
            m.apply_scale(scale)
        add(rot_y_mesh(m, rot, x, z))

# petani di sawah
person(-26, -10, 0.6, (90, 140, 90), (70, 60, 50), hat='caping')
person(-24, 12, -0.8, (200, 120, 60), (60, 55, 45), hat='caping')
person(27, -11, 2.4, (120, 160, 90), (80, 70, 60), hat='caping')
# warga di jalan & sekitar rumah
person(-10, 1.8, 1.57, (70, 110, 170), (50, 50, 60), hat='peci')
person(6, -1.8, -1.57, (200, 80, 80), (60, 60, 70))
person(-11, -8, 0.3, (240, 200, 60), (90, 110, 170), scale=0.65)  # anak
person(19, 16, -0.5, (90, 180, 140), (70, 70, 80), scale=0.7)     # anak di saung
# ibu-ibu
person(-10, 12, 2.8, (180, 90, 160), (90, 70, 90), hat='hijab')
person(-7, 5, 0.9, (220, 140, 80), (100, 80, 100), hat='hijab')
person(20, -6, -1.2, (140, 90, 180), (80, 70, 90), hat='hijab')
# bapak di depan masjid & rumah panggung
person(-14, 11, 3.1, (240, 240, 240), (60, 60, 60), hat='peci')
person(3, -9, 0.2, (60, 140, 120), (70, 60, 50))

# ---------- kolam, lampu, pagar, ayam ----------
add(cyl(3.8, 0.3, [25, 0.15, 8], POND, sections=24))
add(cyl(4.1, 0.2, [25, 0.1, 8], STONE, sections=24))
for dx, dz in [(-1, 0.5), (1, -0.5), (0.5, 1)]:
    add(cyl(0.7, 0.06, [25+dx, 0.32, 8+dz], GREEN, sections=10))
    add(sphere(0.18, [25+dx, 0.45, 8+dz], (240, 140, 180)))

# street lamps along main road
for x in range(-28, 29, 8):
    if x == -2:
        continue
    add(cyl(0.08, 3.2, [x, 1.6, 2.8], STONE_D, sections=8))
    add(sphere(0.28, [x, 3.35, 2.8], (255, 220, 130)))

# bamboo fence in front of north houses
fence = []
for x in np.arange(-19, 19, 0.7):
    if -4 < x < 0:
        continue
    f = trimesh.creation.cylinder(radius=0.05, height=1.1, sections=6)
    f.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]))
    f.apply_translation([x, 0.55, -7.5])
    fence.append(coloured(f, BAMBOO))
fence.append(coloured(trimesh.creation.box(extents=[38, 0.08, 0.08]), BAMBOO))
fence[-1].apply_translation([0, 1.0, -7.5])
add(fence)

# chickens near joglo
for cx, cz, a in [(-10, -8, 0.5), (-9, -7, 2.0)]:
    parts = [
        sphere(0.28, [cx, 0.28, cz], WHITE, scale=(1, 0.9, 1.3)),
        sphere(0.16, [cx, 0.55, cz + 0.3], WHITE),
        cone(0.08, 0.2, [cx, 0.55, cz + 0.5], (255, 160, 40), sections=6),
    ]
    # rotate beak cone to point forward - keep simple, it's tiny
    add(parts)

# hills at the far corners (backdrop)
for hx, hz, hr, hh in [(-30, -30, 13, 9), (30, -30, 11, 7), (-32, 30, 12, 8), (32, 30, 10, 6)]:
    add(cone(hr, hh, [hx, -0.5, hz], GRASS2, sections=24))

# ---------- export ----------
scene = trimesh.Scene()
for i, m in enumerate(meshes):
    # ensure normals / watertight-ish for export
    try:
        m.fix_normals()
    except Exception:
        pass
    scene.add_geometry(m, node_name=f"kampung_{i:03d}")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
scene.export(OUT)
print(f"meshes={len(meshes)} size={os.path.getsize(OUT)} bytes")
print(f"bounds={scene.bounds}")
print(f"wrote {OUT}")
