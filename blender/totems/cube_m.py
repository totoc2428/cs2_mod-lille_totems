"""LilleTotemCube : le cube M lumineux sur mât du métro lillois (imports/pylon/totem_métro.jpg).

Les quatre faces du caisson restent blanches et vierges : le logo de l'exploitant
y sera dessiné par Write Everywhere aux ancres renvoyées par `build`.
Cotes en mètres, relevées sur la photo (le mât fait environ 1/5 de l'arête du cube).
"""
from mathutils import Vector

from . import geometry as g

NAME = "LilleTotemCube"

BASE_R, BASE_H = 0.25, 0.03        # platine de pied
POLE_R = 0.12                       # mât Ø 0,24 (≈ 1/5 de l'arête sur la photo)
COLLAR_R, COLLAR_H = 0.20, 0.08     # collerette sous le cube
EDGE = 1.15                         # arête du caisson
CUBE_Z0 = 4.00                      # dessous du caisson
FRAME_BEVEL = 0.03                  # profil alu arrondi des 12 arêtes
FRAME_INSET = 0.01                  # largeur du cadre autour des faces lumineuses
RECESS = 0.02                       # renfoncement des faces lumineuses
ANCHOR_GAP = 0.003                  # l'image WE flotte 3 mm devant la face
ANCHOR_SIZE = 0.95                  # zone utile pour le logo
HEIGHT = CUBE_Z0 + EDGE             # hauteur totale, contrôlée par check_assets.py

SIDES = {  # nom de l'ancre : normale (Blender)
    "face_avant": (0, -1, 0),
    "face_droite": (1, 0, 0),
    "face_arriere": (0, 1, 0),
    "face_gauche": (-1, 0, 0),
}


def build(lod=0):
    bm = g.new_bmesh()
    half = EDGE / 2
    z1 = CUBE_Z0 + EDGE
    segments = {0: 24, 1: 10, 2: 8}[lod]

    if lod < 2:
        g.cylinder(bm, 0, 0, 0, BASE_H, BASE_R, segments, "dark")
        g.cylinder(bm, 0, 0, BASE_H, CUBE_Z0 - (COLLAR_H if lod == 0 else 0), POLE_R, segments, "pole")
    else:
        g.cylinder(bm, 0, 0, 0, CUBE_Z0, POLE_R, segments, "pole", caps=False)
    if lod == 0:
        g.cylinder(bm, 0, 0, CUBE_Z0 - COLLAR_H, CUBE_Z0, COLLAR_R, segments, "dark")

    # LOD2 n'a pas de renfoncement : ses faces sont reculées de RECESS pour rester
    # derrière les ancres WE (sinon le logo serait caché dans le cube vu de loin).
    side = half if lod < 2 else half - RECESS
    faces = g.box(bm, -side, side, -side, side, CUBE_Z0, z1, "alu")
    if lod == 0:
        faces = g.bevel_faces(bm, faces, FRAME_BEVEL, 2, "alu")

    g.set_zone(bm, [g.main_face(faces, (0, 0, 1))], "light_grey")
    g.set_zone(bm, [g.main_face(faces, (0, 0, -1))], "dark")
    for normal in SIDES.values():
        face = g.main_face(faces, normal)
        g.set_zone(bm, [face], "face_lit")
        if lod < 2:
            g.inset_recess(bm, face, FRAME_INSET if lod == 0 else FRAME_INSET + FRAME_BEVEL, RECESS, "alu")

    anchors = []
    centre_z = CUBE_Z0 + half
    for name, normal in SIDES.items():
        n = Vector(normal)
        pos = n * (half - RECESS + ANCHOR_GAP)
        pos.z = centre_z
        anchors.append(dict(name=name, pos=pos, normal=n, width=ANCHOR_SIZE, height=ANCHOR_SIZE,
                            usage="logo exploitant (métro)"))
    return g.finish(bm), anchors
