"""Dépliage UV en palette, création des objets, export FBX et ancres Write Everywhere."""
import json
import math
import os

import bpy
from mathutils import Vector

from . import textures

SHARP_ANGLE = math.radians(50)

# Échelle appliquée par l'importeur du jeu aux coordonnées brutes des FBX (AssetPipeline.log).
GAME_IMPORT_SCALE = 0.01
GAME_IMPORT_SCALE_INV = 1.0 / GAME_IMPORT_SCALE


# --- UV -----------------------------------------------------------------------

def unwrap_palette(bm):
    """Projection boîte face par face, puis chaque zone est ramenée dans sa case de palette."""
    uv_layer = bm.loops.layers.uv.verify()
    zl = bm.faces.layers.int["zone"]
    raw = {}  # zone -> [(loop, (u, v))]
    for f in bm.faces:
        n = f.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][axis]
        for loop in f.loops:
            co = loop.vert.co
            raw.setdefault(f[zl], []).append((loop, (co[a], co[b])))
    for zid, items in raw.items():
        u0, v0, u1, v1 = textures.cell_uv_rect(textures.zone_name(zid))
        us = [p[0] for _, p in items]
        vs = [p[1] for _, p in items]
        umin, vmin = min(us), min(vs)
        du = max(max(us) - umin, 1e-6)
        dv = max(max(vs) - vmin, 1e-6)
        s = min((u1 - u0) / du, (v1 - v0) / dv)
        for loop, (u, v) in items:
            loop[uv_layer].uv = (u0 + (u - umin) * s, v0 + (v - vmin) * s)


# --- Objets -------------------------------------------------------------------

def material(name, images):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if images:
        base = nodes.new("ShaderNodeTexImage")
        base.image = images["BaseColor"]
        base.interpolation = "Closest"
        links.new(base.outputs["Color"], bsdf.inputs["Base Color"])
        emi = nodes.new("ShaderNodeTexImage")
        emi.image = images["Emissive"]
        emi.interpolation = "Closest"
        links.new(emi.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
        nodes.active = base  # le rendu Workbench affiche la texture du nœud actif
    return mat


def make_object(name, bm, images, collection):
    unwrap_palette(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=SHARP_ANGLE)
    if me.attributes.get("zone"):
        me.attributes.remove(me.attributes["zone"])
    me.materials.append(material(f"{name}_Mtl", images))
    obj = bpy.data.objects.new(name, me)
    collection.objects.link(obj)
    return obj


def triangles(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


# --- FBX ----------------------------------------------------------------------

def export_fbx(obj, folder):
    os.makedirs(folder, exist_ok=True)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = os.path.join(folder, obj.name + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={"MESH"},
        use_mesh_modifiers=True,
        # Lissage par arête : les arêtes vives (set_sharp_from_angle) sont écrites
        # explicitement, en plus des normales, au cas où l'import les recalcule.
        mesh_smooth_type="EDGE",
        # L'importeur de Cities: Skylines II applique « scale 0.01 » à chaque FBX
        # (AssetPipeline.log). Sans global_scale, les sommets étaient en mètres avec un en-tête
        # cohérent (UnitScaleFactor = 100, soit 100 cm par unité) et les totems arrivaient
        # 100 fois trop petits (5 cm). global_scale=100, cuit dans la géométrie par
        # bake_space_transform, multiplie les sommets par 100 sans toucher à l'en-tête :
        # le jeu obtient la bonne taille, qu'il applique ou non l'unité de l'en-tête avant
        # son 0.01. Une réimportation Blender, qui n'applique pas ce 0.01, voit donc 100 fois
        # la taille réelle. Contrôlé par check_assets.py.
        global_scale=GAME_IMPORT_SCALE_INV,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z",
        axis_up="Y",
        bake_space_transform=True,
        add_leaf_bones=False,
        bake_anim=False,
        path_mode="STRIP",
        embed_textures=False,
    )
    obj.select_set(False)
    return path


# --- Ancres -------------------------------------------------------------------

def to_game(v):
    """Blender (Z haut, avant -Y) -> jeu (Y haut, avant +Z, main gauche).

    Export FBX avant -Z / haut Y : (x, y, z) -> (x, z, -y) ; l'import Unity inverse X.
    Hypothèse à valider par l'import test dans l'éditeur.
    """
    return Vector((-v.x, v.z, -v.y))


def anchor_to_json(a):
    pos = to_game(a["pos"])
    n = to_game(a["normal"])
    rot_y = math.degrees(math.atan2(n.x, n.z)) % 360
    r = lambda x: round(x + 0.0, 4)
    return dict(
        name=a["name"],
        usage=a["usage"],
        offsetPosition=dict(x=r(pos.x), y=r(pos.y), z=r(pos.z)),
        offsetRotation=dict(x=0, y=r(rot_y), z=0),
        width=a["width"],
        height=a["height"],
        blender=dict(x=r(a["pos"].x), y=r(a["pos"].y), z=r(a["pos"].z)),
    )


def write_anchors(path, per_asset):
    data = dict(
        description="Ancres des zones Write Everywhere, en mètres depuis le pivot du prop (au sol). "
                    "offsetPosition/offsetRotation : repère du jeu, à recopier dans les .wedefault.xml. "
                    "Rotation Y : 0 = face tournée vers +Z (comme « Side 1 » de Station Pylon).",
        axes="jeu = (-x, z, -y) Blender ; à confirmer par l'import test",
        assets={name: [anchor_to_json(a) for a in anchors] for name, anchors in per_asset.items()},
    )
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
