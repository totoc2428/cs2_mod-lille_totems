"""Construit les totems du métro lillois et les exporte pour l'éditeur de Cities: Skylines II.

Usage, depuis le dossier lille_totems :
  "C:\\Program Files\\Blender Foundation\\Blender 4.4\\blender.exe" --background --factory-startup --python blender/build_totems.py

Produit :
  export/<Asset>/<Asset>.fbx, <Asset>_LOD1.fbx, <Asset>_LOD2.fbx et les 5 textures PNG
  anchors.json          ancres des zones Write Everywhere
  blender/out/totems.blend
  blender/out/preview.png (couleurs) et preview_zones.png (zones WE en orange)
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from totems import cube_m, export, info, textures  # noqa: E402

ASSETS = (cube_m, info)
EXPORT = os.path.join(ROOT, "export")
OUT = os.path.join(HERE, "out")
LOD2_MAX_TRIS = 500


def reset_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)


def new_collection(name):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def build_asset(mod, arrays):
    name = mod.NAME
    folder = os.path.join(EXPORT, name)
    textures.save_textures(bpy, folder, name, arrays)
    images = {k: bpy.data.images[f"{name}_{k}"] for k in textures.TEXTURE_KINDS}
    coll = new_collection(name)

    objs, anchors = [], None
    for lod in (0, 1, 2):
        bm, a = mod.build(lod)
        if lod == 0:
            anchors = a
        obj_name = name if lod == 0 else f"{name}_LOD{lod}"
        objs.append(export.make_object(obj_name, bm, images, coll))

    tris = [export.triangles(o) for o in objs]
    print(f"{name} : triangles principal {tris[0]}, LOD1 {tris[1]}, LOD2 {tris[2]}")
    if not tris[1] < 0.5 * tris[0]:
        raise RuntimeError(f"{name}_LOD1 a {tris[1]} triangles, il en faut moins de {tris[0] / 2:.0f}")
    if not tris[2] < LOD2_MAX_TRIS:
        raise RuntimeError(f"{name}_LOD2 a {tris[2]} triangles (max {LOD2_MAX_TRIS})")

    for obj in objs:
        print("  " + os.path.relpath(export.export_fbx(obj, folder), ROOT))
    return objs[0], anchors


# --- Aperçu -------------------------------------------------------------------

def flat_material(name, rgba):
    img = bpy.data.images.new(name, 4, 4, alpha=True)
    img.pixels.foreach_set(list(rgba) * 16)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    mat.node_tree.links.new(tex.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    nodes.active = tex
    return mat


def quad(name, centre, normal, width, height, mat, coll):
    # Axe « haut » du quad : Z, sauf pour un quad horizontal (Z ∥ normale) où on prend +Y
    up = Vector((0, 0, 1)) if abs(normal.z) < 0.99 else Vector((0, 1, 0))
    right = up.cross(normal).normalized()
    hw, hh = right * (width / 2), up * (height / 2)
    verts = [centre - hw - hh, centre + hw - hh, centre + hw + hh, centre - hw + hh]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [(0, 1, 2, 3)])
    me.uv_layers.new()  # sans UV, le rendu Workbench ignore la texture
    me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    return obj


def save_with_retry(image, path, scene, attempts=5):
    """Écrit le rendu ; réessaie si une visionneuse garde le PNG ouvert un instant."""
    for i in range(attempts):
        try:
            image.save_render(path, scene=scene)
            return
        except RuntimeError:
            if i == attempts - 1:
                raise
            time.sleep(1.0)


def render_preview(mains, anchors):
    for main in mains:  # les originaux et leurs LOD restent à l'origine, hors rendu
        for c in main.users_collection:
            c.hide_render = True
    coll = new_collection("Apercu")
    zones = bpy.data.collections.new("Apercu_zones_WE")
    coll.children.link(zones)
    highlight = flat_material("apercu_zone_WE", (1.0, 0.55, 0.1, 1.0))
    offsets = {cube_m.NAME: Vector((-1.4, 0, 0)), info.NAME: Vector((0.6, 0, 0))}

    for main in mains:
        off = offsets[main.name]
        dup = bpy.data.objects.new(main.name + "_apercu", main.data)
        dup.location = off
        coll.objects.link(dup)
        for a in anchors[main.name]:
            quad(f"zone_{main.name}_{a['name']}", a["pos"] + off + a["normal"] * 0.002, a["normal"],
                 a["width"], a["height"], highlight, zones)

    quad("sol", Vector((0, 0, 0)), Vector((0, 0, 1)), 30, 30, flat_material("sol", (0.55, 0.53, 0.5, 1)), coll)

    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("camera")
    cam_data.lens = 32
    cam = bpy.data.objects.new("camera", cam_data)
    cam.location = Vector((4.6, -8.6, 3.0))
    cam.rotation_euler = (Vector((0, 0, 2.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(cam)
    scene.camera = cam

    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "TEXTURE"
    shading.show_shadows = True
    shading.show_cavity = True
    scene.world = scene.world or bpy.data.worlds.new("monde")
    scene.world.color = (0.55, 0.72, 0.92)
    scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    for fichier, avec_zones in (("preview.png", False), ("preview_zones.png", True)):
        zones.hide_render = not avec_zones
        path = os.path.join(OUT, fichier)
        bpy.ops.render.render()
        save_with_retry(bpy.data.images["Render Result"], path, scene)
        print("  " + os.path.relpath(path, ROOT))


def main():
    reset_scene()
    os.makedirs(OUT, exist_ok=True)
    arrays = textures.build_arrays()
    mains, anchors = [], {}
    for mod in ASSETS:
        main_obj, a = build_asset(mod, arrays)
        mains.append(main_obj)
        anchors[mod.NAME] = a
    export.write_anchors(os.path.join(ROOT, "anchors.json"), anchors)
    print("  anchors.json")
    # Enregistré avant l'aperçu : le .blend ne contient que les totems et leurs LOD,
    # visibles au rendu, sans sol, caméra ni zones orange.
    blend = os.path.join(OUT, "totems.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("  " + os.path.relpath(blend, ROOT))
    render_preview(mains, anchors)
    print("Terminé.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
