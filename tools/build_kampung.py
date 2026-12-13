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

# ---------- isi tambahan v0.2: lebih ramai ----------
# Rumah tambahan
house_biasa(-22, -21, 0, wall=(238, 220, 190), roof=ROOF_D)
house_biasa(8, -22, 0, wall=(210, 230, 220), roof=ROOF)
house_biasa(-16, 25, math.pi, wall=(245, 225, 200), roof=ROOF)
house_biasa(9, 25, math.pi, wall=(225, 215, 240), roof=ROOF_D)

# Balai desa + tiang bendera merah putih
local = []
local.append(box([9.0, 0.5, 6.5], [0, 0.25, 0], STONE))
local.append(box([8.0, 3.0, 5.0], [0, 2.0, 0], (250, 245, 230)))
local.append(box([2.2, 0.5, 0.15], [0, 3.1, 2.55], (40, 110, 70)))  # papan nama
local.append(box([1.2, 2.0, 0.15], [0, 1.5, 2.52], DARK))
for sx in (-1, 1):
    local.append(box([1.1, 1.1, 0.12], [sx*2.6, 2.2, 2.52], (90, 140, 180)))
    local.append(cyl(0.16, 3.0, [sx*3.7, 2.0, 2.4], WOOD, sections=8))
local.extend(gable_roof(8.6, 5.8, 2.0, 3.5, ROOF_D))
for m in local:
    add(rot_y_mesh(m, 0, 21, -23))
add(cyl(0.07, 6.0, [21, 3.0, -19.3], STONE_D, sections=8))
add(box([1.5, 0.45, 0.06], [21.8, 5.55, -19.3], RED))       # bendera merah
add(box([1.5, 0.45, 0.06], [21.8, 5.1, -19.3], WHITE))      # bendera putih
person(19.5, -19, 0.4, (70, 130, 90), (60, 60, 60), hat='peci')

# Pasar kecil: 3 lapak dengan awning warna-warni
def lapak(x, z, awning, fruit):
    local = []
    local.append(box([2.4, 0.9, 1.2], [0, 0.55, 0], WOOD_L))          # meja
    for sx in (-1, 1):
        for sz in (-1, 1):
            local.append(box([0.12, 2.2, 0.12], [sx*1.1, 1.1, sz*0.55], WOOD))
    awn = box([2.8, 0.1, 1.8], [0, 2.3, 0], awning)
    local.append(awn)
    for i, fx in enumerate((-0.7, 0, 0.7)):
        local.append(box([0.55, 0.35, 0.55], [fx, 1.15, 0], WOOD))    # keranjang
        for j in range(3):
            local.append(sphere(0.13, [fx - 0.12 + j*0.12, 1.4, 0], fruit))
    for m in local:
        add(rot_y_mesh(m, math.pi, x, z))
lapak(8, 5.5, RED, (255, 150, 40))
lapak(11, 5.5, (40, 160, 140), (220, 60, 60))
lapak(14, 5.5, (240, 190, 50), (90, 190, 90))
person(8, 7.2, math.pi, (220, 120, 160), (90, 70, 90), hat='hijab')   # pedagang
person(11, 4.0, 0, (80, 120, 200), (60, 60, 70))                     # pembeli
person(14, 7.2, math.pi, (240, 180, 80), (80, 70, 60), hat='hijab')  # pedagang

# Gerobak bakso + pedagang
local = []
local.append(box([1.8, 1.1, 0.9], [0, 0.95, 0], (70, 150, 200)))
local.append(box([1.9, 0.1, 1.0], [0, 1.55, 0], WOOD_L))
local.append(cyl(0.35, 0.12, [-0.6, 0.35, 0.5], DARK, sections=12, rot_x=math.pi/2))
local.append(cyl(0.35, 0.12, [0.6, 0.35, 0.5], DARK, sections=12, rot_x=math.pi/2))
local.append(cyl(0.05, 1.6, [0, 2.2, 0], WOOD, sections=8))
local.append(cone(1.15, 0.45, [0, 2.9, 0], (240, 90, 90), sections=12))  # payung
local.append(cyl(0.3, 0.35, [-0.4, 1.75, 0], STONE, sections=12))       # panci
for m in local:
    add(rot_y_mesh(m, -0.4, 16.5, 3.8))
person(16.5, 5.1, math.pi, (250, 250, 250), (60, 60, 60))

# Pos ronda + kentongan
local = []
local.append(box([3.0, 0.35, 2.6], [0, 0.55, 0], WOOD_L))
for sx in (-1, 1):
    for sz in (-1, 1):
        local.append(box([0.18, 2.0, 0.18], [sx*1.35, 1.4, sz*1.15], WOOD))
local.append(cone(2.4, 1.5, [0, 2.4, 0], ROOF, sections=4, rot_y=math.pi/4))
local.append(box([2.4, 0.15, 0.45], [0, 1.0, 0], WOOD))
local.append(cyl(0.16, 0.7, [1.1, 1.7, 1.0], WOOD, sections=10))  # kentongan
for m in local:
    add(rot_y_mesh(m, 0.3, -18, 4.5))
person(-18, 4.5, 0.3, (90, 90, 160), (55, 55, 65), hat='peci')

# Lapangan + pohon beringin + gawang
add(box([14, 0.12, 9], [-24, 0.06, 23], (96, 176, 84)))
for gx in (-30.5, -17.5):
    add(cyl(0.07, 1.8, [gx, 0.9, 21.5], WHITE, sections=8))
    add(cyl(0.07, 1.8, [gx, 0.9, 24.5], WHITE, sections=8))
    add(box([0.1, 0.1, 3.1], [gx, 1.85, 23], WHITE))
add(sphere(0.32, [-23, 0.32, 23], WHITE))
add(sphere(0.14, [-23, 0.45, 23], DARK))
# beringin besar
add(cyl(0.55, 3.2, [-31, 1.6, 17.5], TRUNK, sections=10))
for dx, dy, dz, r in [(0, 4.4, 0, 2.6), (1.6, 3.8, 0.6, 1.8), (-1.5, 3.9, -0.5, 1.8), (0.4, 5.2, -0.6, 1.7)]:
    add(sphere(r, [-31+dx, dy, 17.5+dz], GREEN_D))
for i in range(5):  # akar gantung
    add(cyl(0.05, 2.2, [-31 + (i-2)*0.9, 2.4, 17.5 + (0.6 if i % 2 else -0.6)], TRUNK, sections=6))
add(box([2.4, 0.18, 0.6], [-28.5, 0.55, 18.5], WOOD))
person(-22, 22, 1.2, (230, 70, 70), (40, 40, 90), scale=0.7)
person(-25, 24, -1.0, (60, 160, 220), (40, 40, 90), scale=0.7)

# Kebun sayur
add(box([11, 0.3, 7], [24, 0.15, 24], SOIL))
for row in range(4):
    for col in range(6):
        add(sphere(0.32, [19.8 + col*1.7, 0.5, 21.6 + row*1.6], (80, 190, 90), scale=(1, 0.75, 1)))
person(24, 20.2, 0, (150, 200, 90), (70, 60, 50), hat='caping')

# Kandang kambing
for fx in range(-33, -26):
    add(cyl(0.06, 1.1, [fx, 0.55, -19], BAMBOO, sections=6))
    add(cyl(0.06, 1.1, [fx, 0.55, -25], BAMBOO, sections=6))
add(box([7, 0.08, 0.08], [-29.5, 1.0, -19], BAMBOO))
add(box([7, 0.08, 0.08], [-29.5, 1.0, -25], BAMBOO))
def kambing(x, z, rot, color=(235, 230, 220)):
    local = []
    local.append(box([0.9, 0.55, 0.45], [0, 0.75, 0], color))
    local.append(box([0.4, 0.35, 0.3], [0.6, 1.0, 0], color))
    for sx in (-0.3, 0.3):
        for sz in (-0.15, 0.15):
            local.append(box([0.11, 0.55, 0.11], [sx, 0.28, sz], color))
    local.append(cone(0.07, 0.3, [0.55, 1.25, 0.12], STONE_D, sections=6))
    local.append(cone(0.07, 0.3, [0.55, 1.25, -0.12], STONE_D, sections=6))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))
kambing(-30, -22, 0.5)
kambing(-28, -23.5, -0.8, color=(190, 160, 130))
kambing(-31.5, -23, 2.2, color=(120, 100, 85))
add(cone(0.8, 0.7, [-27.5, 0.1, -21], THATCH, sections=10))  # tumpukan jerami

# Kerbau di sawah + orang-orangan sawah
local = []
local.append(box([1.9, 1.0, 0.9], [0, 1.0, 0], (85, 80, 85)))
local.append(box([0.7, 0.6, 0.6], [1.25, 1.05, 0], (70, 65, 70)))
for sx in (-0.7, 0.7):
    for sz in (-0.3, 0.3):
        local.append(box([0.22, 0.8, 0.22], [sx, 0.4, sz], (70, 65, 70)))
local.append(box([0.12, 0.12, 1.3], [1.35, 1.45, 0], (220, 210, 190)))  # tanduk
for m in local:
    add(rot_y_mesh(m, 0.7, 26, -14))
add(cyl(0.07, 2.0, [-29, 1.0, 9], WOOD, sections=8))
add(box([1.3, 0.1, 0.1], [-29, 1.65, 9], WOOD))
add(box([0.55, 0.7, 0.25], [-29, 1.3, 9], (200, 90, 70)))
add(sphere(0.2, [-29, 1.95, 9], (212, 172, 132)))
add(cone(0.4, 0.2, [-29, 2.08, 9], THATCH, sections=10))

# Sungai di selatan + jembatan + bebek
add(box([70, 0.18, 3.2], [0, 0.09, 31], (80, 170, 210)))
for i in range(9):
    add(sphere(0.45, [-30 + i*7.5, 0.2, 29.2], STONE, scale=(1, 0.55, 1)))
for i in range(5):
    add(box([3.2, 0.18, 0.75], [-2, 0.55, 29.4 + i*0.8], WOOD_L))  # papan jembatan
for sx in (-1, 1):
    add(box([0.12, 0.12, 3.6], [-2 + sx*1.55, 1.25, 31], WOOD))
    for pz in (29.6, 31, 32.4):
        add(box([0.12, 0.9, 0.12], [-2 + sx*1.55, 0.85, pz], WOOD))
def bebek(x, z, rot):
    local = []
    local.append(sphere(0.32, [0, 0.35, 0], WHITE, scale=(1.25, 0.85, 1)))
    local.append(sphere(0.17, [0.35, 0.62, 0], WHITE))
    local.append(box([0.25, 0.08, 0.18], [0.55, 0.6, 0], (255, 170, 40)))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))
bebek(24, 7.2, 0.6); bebek(26, 8.6, -1.2); bebek(6, 31, 1.4); bebek(8.5, 30.6, 0.2)

# Kendaraan: motor, sepeda, pickup
def motor(x, z, rot, color):
    local = []
    local.append(cyl(0.34, 0.12, [0.65, 0.34, 0], DARK, sections=14, rot_x=math.pi/2))
    local.append(cyl(0.34, 0.12, [-0.65, 0.34, 0], DARK, sections=14, rot_x=math.pi/2))
    local.append(box([1.15, 0.32, 0.3], [0, 0.62, 0], color))
    local.append(box([0.55, 0.14, 0.32], [-0.25, 0.88, 0], DARK))  # jok
    local.append(box([0.1, 0.55, 0.1], [0.62, 0.85, 0], STONE_D))
    local.append(box([0.08, 0.08, 0.55], [0.62, 1.12, 0], STONE_D))  # stang
    for m in local:
        add(rot_y_mesh(m, rot, x, z))
motor(5, 1.4, 0, RED)
motor(-16, -1.4, math.pi, BLUE)
person(5, 1.4, -math.pi/2, (60, 60, 60), (50, 50, 70))  # pengendara (berdiri di motor, low-poly)
def sepeda(x, z, rot):
    local = []
    local.append(cyl(0.36, 0.06, [0.55, 0.36, 0], DARK, sections=14, rot_x=math.pi/2))
    local.append(cyl(0.36, 0.06, [-0.55, 0.36, 0], DARK, sections=14, rot_x=math.pi/2))
    local.append(box([1.0, 0.08, 0.08], [0, 0.75, 0], (40, 160, 120)))
    local.append(box([0.35, 0.08, 0.25], [-0.35, 0.95, 0], DARK))
    local.append(box([0.08, 0.08, 0.45], [0.55, 1.0, 0], STONE_D))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))
sepeda(20, -5.2, 0.5)
# pickup bak terbuka
local = []
local.append(box([1.5, 0.85, 1.5], [1.15, 0.95, 0], (240, 240, 240)))   # kabin
local.append(box([0.7, 0.55, 1.4], [1.55, 1.35, 0], (90, 140, 180)))    # kaca
local.append(box([2.2, 0.7, 1.6], [-0.9, 0.85, 0], (90, 150, 90)))      # bak
local.append(box([2.0, 0.5, 1.4], [-0.9, 1.3, 0], THATCH))              # muatan jerami
for wx in (1.25, -1.25):
    for wz in (-0.8, 0.8):
        local.append(cyl(0.42, 0.18, [wx, 0.42, wz], DARK, sections=14, rot_x=math.pi/2))
for m in local:
    add(rot_y_mesh(m, 0, -24, 0.9))

# Umbul-umbul sepanjang jalan utama
umbul_colors = [RED, (240, 190, 50), (40, 160, 140), (80, 120, 220), (230, 120, 180)]
for i, ux in enumerate(range(-20, 25, 8)):
    uz = -3.2 if i % 2 == 0 else 3.2
    add(cyl(0.05, 4.2, [ux, 2.1, uz], BAMBOO, sections=6))
    add(box([0.55, 2.2, 0.05], [ux + 0.3, 3.0, uz], umbul_colors[i % len(umbul_colors)]))

# Anak sekolah + tas, warga tambahan
person(-5, 3.5, -0.6, (250, 250, 250), (180, 50, 50), scale=0.75)
add(box([0.35, 0.45, 0.2], [-5.15, 0.95, 3.3], BLUE))
person(-3.8, 4.2, -0.9, (250, 250, 250), (180, 50, 50), scale=0.75)
add(box([0.35, 0.45, 0.2], [-3.95, 0.95, 4.0], RED))
person(28, 18, 2.6, (200, 160, 90), (70, 60, 50), hat='caping')

# Pohon & tanaman tambahan
palm(-20, -26, h=5.5); palm(30, 20, h=5.0); palm(-33, 16, h=4.8)
leafy_tree(16, -26, s=1.1); leafy_tree(-8, 28, s=0.9)
banana(18, 27); banana(-20, 8)
for bx, bz in [(32, -24), (-33, -18)]:  # rumpun bambu
    for i in range(5):
        _bh = 4.0 + (i % 3)
        add(cyl(0.07, _bh, [bx + (i-2)*0.35, _bh/2, bz + (0.3 if i % 2 else -0.3)], (90, 170, 90), sections=6))
    add(sphere(1.1, [bx, 4.6, bz], GREEN))
# semak & bunga di depan rumah
for sx, sz, fc in [(-17, -8, RED), (5, -9, (240, 190, 50)), (17, -8, (230, 120, 180)), (-9, 10, RED), (16, 11, (240, 190, 50))]:
    add(sphere(0.55, [sx, 0.45, sz], GREEN_D, scale=(1, 0.8, 1)))
    for j in range(4):
        add(sphere(0.11, [sx - 0.3 + j*0.2, 0.85, sz + 0.25], fc))
# kucing di dekat warung
local = []
local.append(box([0.55, 0.28, 0.25], [0, 0.32, 0], (240, 160, 80)))
local.append(sphere(0.16, [0.38, 0.45, 0], (240, 160, 80)))
local.append(cyl(0.04, 0.5, [-0.38, 0.55, 0], (240, 160, 80), sections=6, rot_z=0.7))
for m in local:
    add(rot_y_mesh(m, 0.8, 21, -5.5))


# ---------- isi tambahan v0.3 ----------
# Sekolah dasar
local = []
local.append(box([9.5, 0.5, 6.0], [0, 0.25, 0], STONE))
local.append(box([9.0, 3.0, 5.0], [0, 2.0, 0], (250, 240, 210)))
local.append(box([9.2, 0.6, 5.2], [0, 3.2, 0], RED))
local.append(box([2.6, 0.55, 0.15], [0, 3.2, 2.62], WHITE))
for sx in (-3.2, -1.6, 1.6, 3.2):
    local.append(box([1.0, 1.2, 0.12], [sx, 2.1, 2.52], (90, 140, 180)))
local.append(box([1.1, 2.0, 0.15], [0, 1.5, 2.52], DARK))
local.extend(gable_roof(9.4, 5.6, 1.9, 3.5, ROOF_D))
for m in local:
    add(rot_y_mesh(m, 0, -11, -22))
add(cyl(0.06, 5.0, [-11, 2.5, -18.2], STONE_D, sections=8))
add(box([1.2, 0.4, 0.05], [-10.35, 4.65, -18.2], RED))
add(box([1.2, 0.4, 0.05], [-10.35, 4.25, -18.2], WHITE))
person(-9, -18.5, 0.2, (250, 250, 250), (70, 70, 90), hat='hijab')  # guru

# Puskesmas / posyandu
local = []
local.append(box([6.5, 0.4, 5.5], [0, 0.2, 0], STONE))
local.append(box([6.0, 2.8, 4.8], [0, 1.8, 0], WHITE))
local.append(box([0.9, 0.9, 0.14], [0, 2.6, 2.42], RED))            # palang
local.append(box([0.3, 0.9, 0.16], [0, 2.6, 2.43], WHITE))
local.append(box([0.9, 0.3, 0.16], [0, 2.6, 2.43], WHITE))
local.append(box([1.1, 1.9, 0.15], [-1.4, 1.35, 2.42], (60, 160, 140)))
local.append(box([1.1, 1.1, 0.12], [1.5, 1.9, 2.42], (90, 140, 180)))
local.extend(gable_roof(6.6, 5.4, 1.7, 3.2, (60, 160, 140)))
for m in local:
    add(rot_y_mesh(m, math.pi, 3, 22))
person(3, 18.8, math.pi, (250, 250, 250), (240, 240, 240), hat='hijab')  # perawat

# Rumah gadang mini (atap gonjong)
local = []
for sx in (-1, 0, 1):
    for sz in (-1, 1):
        local.append(cyl(0.15, 1.2, [sx*2.4, 0.6, sz*1.7], WOOD, sections=8))
local.append(box([6.2, 0.3, 4.4], [0, 1.35, 0], WOOD_L))
local.append(box([5.6, 2.3, 3.9], [0, 2.65, 0], (150, 70, 50)))
local.append(box([1.0, 1.7, 0.14], [0, 2.4, 1.97], DARK))
for sx in (-1.8, 1.8):
    local.append(box([0.9, 0.9, 0.12], [sx, 2.9, 1.97], (240, 200, 90)))
local.extend(gable_roof(6.6, 4.8, 1.8, 3.8, DARK))
for sx in (-1, 1):  # ujung atap melengkung ke atas
    tip = cone(0.55, 1.6, [sx*3.45, 5.2, 0], DARK, sections=6)
    local.append(tip)
for m in local:
    add(rot_y_mesh(m, 0, 30, -22.5))

# Bengkel motor / tambal ban
local = []
local.append(box([3.6, 0.25, 3.0], [0, 0.12, 0], STONE))
for sx in (-1, 1):
    for sz in (-1, 1):
        local.append(box([0.16, 2.3, 0.16], [sx*1.65, 1.15, sz*1.35], WOOD))
local.append(box([4.0, 0.14, 3.4], [0, 2.45, 0], (70, 90, 120)))
local.append(box([1.8, 0.45, 0.12], [0, 2.05, 1.55], (240, 190, 50)))  # papan bengkel
for i in range(3):  # tumpukan ban
    local.append(cyl(0.42, 0.24, [1.25, 0.3 + i*0.26, 0.9], DARK, sections=14))
local.append(box([1.2, 0.8, 0.6], [-1.0, 0.65, 0.6], RED))  # kotak perkakas
for m in local:
    add(rot_y_mesh(m, 0.2, -13, 7))
person(-13, 5.2, 0.2, (60, 80, 140), (50, 50, 60))
motor(-11.2, 7.5, 0.9, (240, 170, 40))

# Angkringan + lampion
local = []
local.append(box([1.9, 1.0, 0.9], [0, 0.85, 0], WOOD_L))
local.append(box([2.0, 0.1, 1.0], [0, 1.4, 0], WOOD))
local.append(cyl(0.32, 0.1, [-0.65, 0.32, 0.48], DARK, sections=12, rot_x=math.pi/2))
local.append(cyl(0.32, 0.1, [0.65, 0.32, 0.48], DARK, sections=12, rot_x=math.pi/2))
local.append(box([1.9, 0.1, 1.3], [0, 2.35, 0], (60, 120, 90)))  # atap terpal
for sx in (-1, 1):
    local.append(box([0.1, 1.0, 0.1], [sx*0.9, 1.85, 0.45], WOOD))
for i in range(4):  # sate / gorengan di etalase
    local.append(sphere(0.11, [-0.6 + i*0.4, 1.55, 0.15], (230, 170, 90)))
local.append(box([1.8, 0.14, 0.4], [0, 0.55, 1.15], WOOD))  # bangku panjang
for m in local:
    add(rot_y_mesh(m, 0, -6, -4.6))
person(-6, -5.9, 0, (90, 140, 90), (60, 55, 50))
person(-6.6, -3.4, math.pi, (200, 90, 90), (55, 55, 70), scale=0.92)

# Taman bermain: ayunan, perosotan, jungkat-jungkit
add(box([9, 0.1, 3.6], [-24, 0.05, 16], (210, 190, 140)))
for sx in (-1, 1):
    add(cyl(0.07, 2.2, [-27 + sx*1.3, 1.1, 16], (220, 80, 80), sections=8))
add(box([2.9, 0.1, 0.1], [-27, 2.25, 16], (220, 80, 80)))
for sx in (-0.55, 0.55):
    add(box([0.05, 1.1, 0.05], [-27 + sx, 1.65, 15.8], STONE_D))
    add(box([0.05, 1.1, 0.05], [-27 + sx, 1.65, 16.2], STONE_D))
add(box([0.9, 0.1, 0.45], [-27, 1.05, 16], (240, 190, 50)))
# perosotan
slide = box([2.6, 0.12, 0.6], [-22.5, 0.85, 16], (60, 160, 220))
slide.apply_transform(trimesh.transformations.rotation_matrix(0.0, [0, 1, 0]))
add(slide)
add(box([0.7, 1.5, 0.7], [-21.4, 0.75, 16], (240, 140, 60)))
add(box([2.2, 0.12, 0.35], [-24.8, 0.65, 17.3], (90, 190, 90)))  # jungkat-jungkit
add(cone(0.35, 0.6, [-24.8, 0, 17.3], STONE_D, sections=8))
person(-27, 16, 0, (240, 130, 180), (90, 110, 200), scale=0.68)
person(-23.8, 17.3, 1.57, (90, 200, 160), (70, 70, 120), scale=0.68)

# Angkot + becak
local = []
local.append(box([3.6, 1.25, 1.6], [0, 1.05, 0], (240, 200, 60)))
local.append(box([3.7, 0.7, 1.65], [0, 1.85, 0], (250, 240, 210)))
for wx in (-1.25, 0, 1.25):
    local.append(box([0.85, 0.55, 0.1], [wx, 1.9, 0.84], (90, 140, 180)))
    local.append(box([0.85, 0.55, 0.1], [wx, 1.9, -0.84], (90, 140, 180)))
for wx in (1.3, -1.3):
    for wz in (-0.82, 0.82):
        local.append(cyl(0.4, 0.18, [wx, 0.4, wz], DARK, sections=14, rot_x=math.pi/2))
for m in local:
    add(rot_y_mesh(m, math.pi, 12, -1.1))
person(10.2, -2.6, 0.5, (70, 110, 170), (55, 55, 65))
# becak
local = []
local.append(box([1.1, 0.7, 1.1], [0.45, 0.75, 0], (50, 150, 110)))
local.append(box([1.1, 0.9, 0.14], [0.95, 1.15, 0], (50, 150, 110)))
local.append(cyl(0.4, 0.08, [0.45, 0.4, 0.62], DARK, sections=14, rot_x=math.pi/2))
local.append(cyl(0.4, 0.08, [0.45, 0.4, -0.62], DARK, sections=14, rot_x=math.pi/2))
local.append(cyl(0.42, 0.08, [-0.85, 0.42, 0], DARK, sections=14, rot_x=math.pi/2))
local.append(box([0.9, 0.08, 0.08], [-0.3, 0.85, 0], STONE_D))
local.append(box([0.4, 0.1, 0.35], [-0.75, 1.05, 0], DARK))
for m in local:
    add(rot_y_mesh(m, 0, -20, 1.6))

# Perahu + pemancing di sungai
local = []
local.append(box([2.6, 0.45, 0.95], [0, 0.35, 0], WOOD))
local.append(cone(0.5, 0.9, [1.55, 0.15, 0], WOOD, sections=4, rot_y=math.pi/4))
local.append(box([1.8, 0.12, 0.7], [0, 0.62, 0], WOOD_L))
for m in local:
    add(rot_y_mesh(m, 0.25, 15, 31))
person(12.5, 29.2, 0.8, (90, 150, 190), (65, 60, 55), hat='caping')
rod = box([0.05, 0.05, 2.2], [13.1, 1.35, 30.1], WOOD)
add(rod)

# Traktor di sawah
local = []
local.append(box([1.7, 0.75, 0.95], [0, 0.95, 0], (60, 160, 80)))
local.append(box([0.85, 0.85, 0.9], [-0.35, 1.7, 0], (50, 140, 70)))
local.append(box([0.75, 0.6, 0.82], [-0.35, 1.85, 0], (90, 140, 180)))
local.append(cyl(0.55, 0.28, [-0.65, 0.55, 0.58], DARK, sections=14, rot_x=math.pi/2))
local.append(cyl(0.55, 0.28, [-0.65, 0.55, -0.58], DARK, sections=14, rot_x=math.pi/2))
local.append(cyl(0.36, 0.22, [0.75, 0.36, 0.55], DARK, sections=14, rot_x=math.pi/2))
local.append(cyl(0.36, 0.22, [0.75, 0.36, -0.55], DARK, sections=14, rot_x=math.pi/2))
local.append(cyl(0.07, 0.9, [0.65, 1.7, 0.3], DARK, sections=8))
for m in local:
    add(rot_y_mesh(m, 0.5, -26, -13.5))
person(-24.8, -11.5, 2.6, (220, 150, 70), (70, 65, 55), hat='caping')

# Tiang listrik + kabel sepanjang jalan
pole_xs = list(range(-28, 29, 14))
for px in pole_xs:
    add(cyl(0.11, 6.2, [px, 3.1, -3.9], STONE_D, sections=8))
    add(box([0.12, 0.12, 1.6], [px, 5.9, -3.9], STONE_D))
for i in range(len(pole_xs) - 1):
    mid = (pole_xs[i] + pole_xs[i+1]) / 2
    add(box([14, 0.045, 0.045], [mid, 6.05, -4.55], DARK))
    add(box([14, 0.045, 0.045], [mid, 6.05, -3.25], DARK))

# Tower air
for sx in (-1, 1):
    for sz in (-1, 1):
        add(cyl(0.09, 4.2, [18 + sx*0.8, 2.1, 20 + sz*0.8], STONE_D, sections=8))
add(cyl(1.15, 1.7, [18, 5.0, 20], (70, 150, 200), sections=16))
add(cone(1.25, 0.7, [18, 5.85, 20], (50, 120, 170), sections=16))

# Bedug di masjid + papan selamat datang
add(cyl(0.55, 1.5, [-7.6, 0.95, 11], WOOD, sections=14, rot_x=math.pi/2))
add(box([1.3, 0.18, 0.9], [-7.6, 0.35, 11], WOOD))
add(box([0.18, 2.4, 0.18], [30, 1.2, 3.6], WOOD))
add(box([0.18, 2.4, 0.18], [30, 1.2, 6.4], WOOD))
add(box([0.14, 1.1, 3.2], [30, 2.2, 5.0], (40, 120, 80)))
add(box([0.16, 0.35, 2.7], [30, 2.35, 5.0], WHITE))

# Sapi + kuda
def sapi(x, z, rot, color):
    local = []
    local.append(box([1.7, 0.95, 0.85], [0, 1.05, 0], color))
    local.append(box([0.6, 0.55, 0.55], [1.1, 1.15, 0], color))
    for sx in (-0.65, 0.65):
        for sz in (-0.3, 0.3):
            local.append(box([0.2, 0.75, 0.2], [sx, 0.38, sz], color))
    local.append(box([0.1, 0.1, 1.0], [1.15, 1.5, 0], (230, 220, 200)))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))
sapi(17, 25.5, -0.6, (245, 240, 235))
sapi(15.2, 27.5, 0.9, (165, 120, 90))
# kuda di tepi lapangan
local = []
local.append(box([1.8, 0.8, 0.65], [0, 1.25, 0], (140, 95, 60)))
local.append(box([0.75, 0.45, 0.4], [1.15, 1.65, 0], (140, 95, 60)))
for sx in (-0.7, 0.7):
    for sz in (-0.22, 0.22):
        local.append(box([0.16, 1.0, 0.16], [sx, 0.5, sz], (120, 80, 50)))
local.append(box([0.55, 0.18, 0.55], [-0.1, 1.72, 0], RED))  # pelana
for m in local:
    add(rot_y_mesh(m, -0.7, -17, 19.5))

# Lampion melintang jalan di perempatan
for i, lz in enumerate((-2.6, -1.3, 0, 1.3, 2.6)):
    add(sphere(0.26, [-2, 4.3 - abs(lz)*0.12, lz], [(240,90,90),(240,190,50),(90,200,160),(90,150,240),(230,130,200)][i], scale=(1, 0.85, 1)))
add(box([0.05, 0.05, 6.2], [-2, 4.55, 0], DARK))


# ---------- isi tambahan v0.4 ----------
def toko(x, z, rot, sign_color, wall):
    local = []
    local.append(box([4.6, 0.3, 3.8], [0, 0.15, 0], STONE))
    local.append(box([4.2, 2.6, 3.4], [0, 1.6, 0], wall))
    local.append(box([4.4, 0.55, 0.14], [0, 2.75, 1.72], sign_color))
    local.append(box([3.2, 1.5, 0.12], [0, 1.35, 1.72], (90, 140, 180)))
    local.append(box([4.6, 0.12, 1.1], [0, 2.25, 2.15], sign_color))
    local.extend(gable_roof(4.8, 4.0, 1.3, 2.9, ROOF_D))
    for m in local:
        add(rot_y_mesh(m, rot, x, z))

toko(26, -4.8, 0, (240, 170, 40), (250, 240, 210))       # pom mini / toko
add(box([0.7, 1.3, 0.55], [24.2, 0.65, -2.6], RED))       # dispenser pom mini
add(box([0.5, 0.4, 0.1], [24.2, 1.05, -2.3], WHITE))
person(25, -2.4, 0.4, (240, 170, 40), (60, 60, 70))
toko(-24, -4.8, 0, (60, 160, 220), (235, 245, 250))       # konter pulsa
person(-24, -2.4, 0, (60, 160, 220), (55, 55, 65))
toko(17, 12, math.pi, (90, 200, 220), (240, 250, 250))    # laundry kiloan
for i in range(3):  # mesin cuci di depan laundry
    add(box([0.75, 0.95, 0.7], [15.8 + i*1.1, 0.48, 9.6], WHITE))
    add(cyl(0.26, 0.08, [15.8 + i*1.1, 0.55, 9.22], (90, 140, 180), sections=14, rot_x=math.pi/2))
person(17, 9.2, math.pi, (90, 200, 220), (70, 70, 90), hat='hijab')

# Halte bus
local = []
local.append(box([4.2, 0.25, 1.8], [0, 0.12, 0], STONE))
for sx in (-1, 1):
    local.append(box([0.16, 2.4, 0.16], [sx*1.9, 1.2, -0.7], STONE_D))
local.append(box([4.6, 0.14, 2.2], [0, 2.55, 0], (40, 130, 90)))
local.append(box([3.4, 0.16, 0.55], [0, 0.75, -0.35], WOOD))
local.append(box([1.4, 0.45, 0.1], [0, 2.15, 0.85], (40, 130, 90)))
for m in local:
    add(rot_y_mesh(m, 0, -10.5, -3.9))
person(-11.2, -3.6, 0.3, (200, 120, 200), (70, 70, 90), hat='hijab')
person(-9.6, -3.6, -0.2, (90, 170, 120), (60, 60, 70), scale=0.8)

# Tenda hajatan (tarub) + kursi + sound system
local = []
for sx in (-1, 1):
    for sz in (-1, 1):
        local.append(cyl(0.08, 2.8, [sx*2.6, 1.4, sz*1.9], STONE_D, sections=8))
local.append(cone(3.9, 1.6, [0, 2.8, 0], (240, 240, 250), sections=4, rot_y=math.pi/4))
local.append(box([5.6, 0.5, 0.08], [0, 2.55, 2.05], (220, 80, 140)))  # kain dekor
for i in range(4):
    for j in range(2):
        local.append(box([0.45, 0.5, 0.45], [-1.8 + i*1.2, 0.45, -0.7 + j*1.3], RED))  # kursi
local.append(box([0.8, 1.5, 0.7], [2.9, 0.95, 1.4], DARK))   # speaker
local.append(cyl(0.28, 0.1, [2.9, 1.25, 1.02], STONE_D, sections=12, rot_x=math.pi/2))
local.append(cyl(0.2, 0.1, [2.9, 0.65, 1.02], STONE_D, sections=12, rot_x=math.pi/2))
for m in local:
    add(rot_y_mesh(m, 0.15, -20, 26.5))
person(-20, 24.6, math.pi, (180, 90, 200), (80, 70, 90), hat='hijab')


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
