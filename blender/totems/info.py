"""LilleTotemInfo : totem d'information de station.

Forme reprise de l'esquisse SketchUp de l'utilisateur, inspirée du totem piéton MEL
(imports/pylon/totem-pieton-mel-lille.jpg) :
- un mât rond du sol au sommet, plus épais que le panneau ;
- un chapeau cubique plus large que le mât, à son sommet (pictogramme de l'exploitant) ;
- un panneau accroché au mât, décollé du sol, dont le haut arrive juste sous le chapeau ;
- un pied étroit sous le panneau, contre le mât.
Empilement du totem de Saint-Denis (imports/pylon/totem-idfm-...jpg) : pictogramme
en haut, puis nom de station, puis lignes, puis information. Recto (-Y) et verso (+Y)
identiques. Tous les contenus sont posés par Write Everywhere aux ancres de `build`.

Le pivot est au pied du mât (axe du mât en x = 0) ; le panneau s'étend vers +X.
"""
import math

from mathutils import Vector

from . import geometry as g

NAME = "LilleTotemInfo"

# Mât, plus épais que le panneau (Ø 0,24 contre 0,20)
MAST_R = 0.12
# Chapeau cubique au sommet, centré sur l'axe du mât
CAP_EDGE = 0.32
CAP_BEVEL = 0.015
PICTO_SIZE = CAP_EDGE - 0.04          # logo sur les faces avant et arrière, 2 cm de marge
# Panneau : sa face intérieure entre dans le mât, assez pour qu'aucun jour ne se voie
# aux coins (à y = ±0,10, la surface du mât est en x ≈ 0,066)
PANEL = dict(x0=0.04, x1=MAST_R + 0.90, y=0.10, z0=0.70, z1=3.22)
PANEL_BEVEL = 0.01
# Faces avant/arrière renfoncées de 6 mm dans un chant métal de 2,5 cm (détail LOD0)
PANEL_RIM = 0.025
PANEL_RECESS = 0.006
CAP_Z0 = PANEL["z1"] + 0.02           # le haut du panneau arrive juste sous le chapeau
HEIGHT = CAP_Z0 + CAP_EDGE              # hauteur totale, contrôlée par check_assets.py
# Bagues métal : pied du mât et col sous le chapeau
FOOT = dict(r=MAST_R + 0.03, h=0.05)
NECK = dict(r=MAST_R + 0.015, h=0.03)
# Pied étroit sous le panneau, contre le mât
LEG = dict(x0=0.04, x1=MAST_R + 0.12, y=0.08)
LEG_BEVEL = 0.008
# Cadres en saillie sur chaque face du panneau : lunette métal, fond renfoncé de 4 mm
FRAME_X0, FRAME_X1 = MAST_R + 0.05, PANEL["x1"] - 0.05
FRAME_PROUD = 0.012
FRAME_BEZEL = 0.015
FRAME_RECESS = 0.004
NAME_Z = (2.72, 3.14)
LINES_Z = (1.70, 2.62)
INFO_Z = (0.80, 1.60)

ANCHOR_GAP = 0.003

assert PANEL["x0"] < math.sqrt(MAST_R ** 2 - PANEL["y"] ** 2), "jour visible entre mât et panneau"
assert MAST_R * 2 > PANEL["y"] * 2, "le mât doit être plus épais que le panneau"


def _recess_faces(bm, faces, normals, rim, depth, inner_zone, rim_zone):
    """Renfonce les grandes faces de `normals` : chant de `rim`, fond en `inner_zone`."""
    for n in normals:
        face = g.main_face(faces, n)
        g.set_zone(bm, [face], inner_zone)
        g.inset_recess(bm, face, rim, depth, rim_zone)


def _frame(bm, z, zone, lod):
    """Cadre en saillie : lunette métal et fond `zone` renfoncé (LOD0), simple pavé sinon."""
    y = PANEL["y"] + FRAME_PROUD
    faces = g.box(bm, FRAME_X0, FRAME_X1, -y, y, z[0], z[1], "trim")
    front_back = ((0, -1, 0), (0, 1, 0))
    if lod == 0:
        _recess_faces(bm, faces, front_back, FRAME_BEZEL, FRAME_RECESS, zone, "trim")
    else:
        for n in front_back:
            g.set_zone(bm, [g.main_face(faces, n)], zone)


def build(lod=0):
    bm = g.new_bmesh()
    segments = {0: 24, 1: 8, 2: 6}[lod]
    front_back = ((0, -1, 0), (0, 1, 0))

    # Mât sans fonds : le sol et le chapeau le ferment (triangles invisibles évités)
    g.cylinder(bm, 0, 0, 0, CAP_Z0, MAST_R, segments, "body", caps=False)
    if lod == 0:
        g.cylinder(bm, 0, 0, 0, FOOT["h"], FOOT["r"], segments, "trim")
        g.cylinder(bm, 0, 0, CAP_Z0 - NECK["h"], CAP_Z0, NECK["r"], segments, "trim")
    h = CAP_EDGE / 2
    cap = g.box(bm, -h, h, -h, h, CAP_Z0, HEIGHT, "accent")
    if lod == 0:
        g.bevel_faces(bm, cap, CAP_BEVEL, 2, "accent")

    # Panneau : chants métal, faces brunes (renfoncées en LOD0)
    panel = g.box(bm, PANEL["x0"], PANEL["x1"], -PANEL["y"], PANEL["y"], PANEL["z0"], PANEL["z1"], "trim")
    if lod == 0:
        panel = g.bevel_faces(bm, panel, PANEL_BEVEL, 1, "trim")
        _recess_faces(bm, panel, front_back, PANEL_RIM, PANEL_RECESS, "body", "trim")
    else:
        for n in front_back:
            g.set_zone(bm, [g.main_face(panel, n)], "body")

    leg = g.box(bm, LEG["x0"], LEG["x1"], -LEG["y"], LEG["y"], 0, PANEL["z0"], "body")
    if lod == 0:
        g.bevel_faces(bm, leg, LEG_BEVEL, 1, "trim")

    _frame(bm, LINES_Z, "anthracite", lod)
    _frame(bm, INFO_Z, "info_lit", lod)

    frame_cx = (FRAME_X0 + FRAME_X1) / 2
    frame_w = FRAME_X1 - FRAME_X0
    anchors = []
    for side, sign in (("recto", -1), ("verso", 1)):
        n = Vector((0, sign, 0))
        specs = [
            ("picto", 0.0, h, CAP_Z0 + h, PICTO_SIZE, PICTO_SIZE,
             "logo exploitant (métro), sur le chapeau"),
            # Ancres devant le plan extérieur (chant du panneau, lunette des cadres), pas devant
            # les fonds renfoncés : les LOD1/LOD2 n'ont pas de renfoncement et leurs faces
            # cacheraient sinon le contenu Write Everywhere vu de loin.
            ("nom", frame_cx, PANEL["y"], sum(NAME_Z) / 2, frame_w, NAME_Z[1] - NAME_Z[0],
             "nom de la station, texte blanc"),
            ("lignes", frame_cx, PANEL["y"] + FRAME_PROUD, sum(LINES_Z) / 2, frame_w - 0.04,
             LINES_Z[1] - LINES_Z[0] - 0.04, "pastilles des lignes desservies"),
            ("info", frame_cx, PANEL["y"] + FRAME_PROUD, sum(INFO_Z) / 2, frame_w - 0.04,
             INFO_Z[1] - INFO_Z[0] - 0.04, "plan / informations"),
        ]
        for name, x, depth, z, w, hgt, usage in specs:
            pos = Vector((x, sign * (depth + ANCHOR_GAP), z))
            anchors.append(dict(name=f"{name}_{side}", pos=pos, normal=n, width=round(w, 3),
                                height=round(hgt, 3), usage=usage))
    return g.finish(bm), anchors
