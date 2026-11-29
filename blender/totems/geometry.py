"""Primitives bmesh utilisées par les deux totems.

Chaque face porte une « zone » (couche entière `zone`) qui dit dans quelle case
de la palette de textures elle sera dépliée (voir textures.py).
Unités : mètres. Axes Blender : Z en haut, la face avant regarde -Y.
"""
import bmesh
from mathutils import Matrix, Vector

from . import textures


def new_bmesh():
    bm = bmesh.new()
    bm.faces.layers.int.new("zone")
    return bm


def _zone_layer(bm):
    return bm.faces.layers.int["zone"]


def _faces_of(verts):
    return list({f for v in verts for f in v.link_faces})


def set_zone(bm, faces, zone):
    layer = _zone_layer(bm)
    zid = textures.zone_id(zone)
    for f in faces:
        f[layer] = zid


def box(bm, x0, x1, y0, y1, z0, z1, zone):
    """Pavé aligné sur les axes. Renvoie ses faces."""
    size = Vector((x1 - x0, y1 - y0, z1 - z0))
    centre = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    m = Matrix.Translation(centre) @ Matrix.Diagonal(size.to_4d())
    verts = bmesh.ops.create_cube(bm, size=1.0, matrix=m)["verts"]
    faces = _faces_of(verts)
    set_zone(bm, faces, zone)
    return faces


def bevel_faces(bm, faces, offset, segments, zone):
    """Biseaute toutes les arêtes des faces données ; les faces du biseau prennent `zone`.

    Le biseau reconstruit aussi les faces d'origine (les anciennes références deviennent
    invalides) : on renvoie donc toutes les faces de la pièce après l'opération.
    """
    edges = list({e for f in faces for e in f.edges})
    res = bmesh.ops.bevel(
        bm, geom=edges, offset=offset, offset_type="OFFSET", segments=segments,
        profile=0.5, affect="EDGES", clamp_overlap=True,
    )
    set_zone(bm, res["faces"], zone)
    return _faces_of({v for f in res["faces"] for v in f.verts})


def cylinder(bm, cx, cy, z0, z1, radius, segments, zone, caps=True):
    """Cylindre vertical d'axe (cx, cy). Renvoie ses faces."""
    m = Matrix.Translation((cx, cy, (z0 + z1) / 2))
    verts = bmesh.ops.create_cone(
        bm, cap_ends=caps, cap_tris=False, segments=segments,
        radius1=radius, radius2=radius, depth=z1 - z0, matrix=m,
    )["verts"]
    faces = _faces_of(verts)
    set_zone(bm, faces, zone)
    return faces


def main_face(faces, normal):
    """La plus grande face dont la normale est `normal` (vecteur unitaire d'axe)."""
    n = Vector(normal)
    faces = [f for f in faces if f.is_valid]
    for f in faces:
        f.normal_update()
    candidates = [f for f in faces if f.normal.dot(n) > 0.999]
    return max(candidates, key=lambda f: f.calc_area()) if candidates else None


def inset_recess(bm, face, thickness, depth, ring_zone):
    """Renfonce une face : cadre de `thickness`, enfoncé de `depth` (positif = vers l'intérieur)."""
    res = bmesh.ops.inset_individual(
        bm, faces=[face], thickness=thickness, depth=-depth, use_even_offset=True,
    )
    set_zone(bm, res["faces"], ring_zone)
    return face


def finish(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    return bm
