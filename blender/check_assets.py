"""Vérifie les exports de build_totems.py selon les règles du wiki « Asset Pipeline: Props ».

Usage, depuis le dossier lille_totems :
  "C:\\Program Files\\Blender Foundation\\Blender 4.4\\blender.exe" --background --factory-startup --python blender/check_assets.py

Réimporte chaque FBX dans une scène vide et contrôle : noms objet/fichier/matériau,
un seul matériau, UV dans 0-1, triangles des LOD, hauteur, pivot au sol,
textures carrées de même taille en puissance de 2, ancres présentes.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

from totems import cube_m, export, info  # noqa: E402

ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(ROOT, "export")
# Hauteurs lues dans les modules : changer une cote ne fausse pas le contrôle
EXPECTED_HEIGHT = {m.NAME: m.HEIGHT for m in (cube_m, info)}
TEXTURES = ("BaseColor", "ControlMask", "MaskMap", "Normal", "Emissive")

errors = []


def check(cond, msg):
    print(("  ok   " if cond else "  ERREUR ") + msg)
    if not cond:
        errors.append(msg)


def import_fbx(path):
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    # bake_space_transform : la conversion d'axes Y haut -> Z haut va dans la géométrie,
    # la rotation lue sur l'objet est donc celle écrite dans le FBX (doit être nulle).
    bpy.ops.import_scene.fbx(filepath=path, bake_space_transform=True)
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def game_height(path):
    """Hauteur vue par le jeu : coordonnée Y brute du FBX (Y haut) × échelle de l'importeur.

    La réimportation Blender respecte l'unité déclarée dans l'en-tête et ne voit donc pas
    une erreur d'échelle que le jeu, lui, commet : on lit les sommets bruts.
    """
    from io_scene_fbx import parse_fbx

    def walk(elem):
        for child in elem.elems:
            if child.id == b"Vertices":
                yield child.props[0]
            yield from walk(child)

    root, _ = parse_fbx.parse(path)
    ys = [y for verts in walk(root) for y in verts[1::3]]
    return max(ys) * export.GAME_IMPORT_SCALE


def check_mesh(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    print(stem)
    meshes = import_fbx(path)
    check(len(meshes) == 1, f"un seul maillage ({len(meshes)})")
    if not meshes:
        return None, None
    obj = meshes[0]
    me = obj.data
    check(obj.name == stem, f"objet nommé comme le fichier ({obj.name})")
    mats = [m.name for m in me.materials if m]
    check(len(mats) == 1, f"un seul matériau ({mats})")
    check(mats[:1] in ([stem], [stem + "_Mtl"]), f"matériau {stem}_Mtl")
    check(len(me.uv_layers) == 1, f"une couche UV ({len(me.uv_layers)})")
    if me.uv_layers:
        uvs = [c for d in me.uv_layers[0].data for c in d.uv]
        check(min(uvs) >= 0.0 and max(uvs) <= 1.0, f"UV dans 0-1 ({min(uvs):.3f} à {max(uvs):.3f})")
    loc_ok = obj.location.length < 1e-4 and all(abs(r) < 1e-4 for r in obj.rotation_euler)
    check(loc_ok, f"transformation neutre (loc {tuple(round(v, 4) for v in obj.location)}, "
                  f"rot {tuple(round(v, 4) for v in obj.rotation_euler)})")
    # Blender applique l'unité de l'en-tête mais pas le × 0.01 de l'importeur du jeu.
    zs = [(obj.matrix_world @ v.co).z * export.GAME_IMPORT_SCALE for v in me.vertices]
    check(abs(min(zs)) < 1e-3, f"pivot au sol (z min {min(zs):.4f})")
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    print(f"       {tris} triangles, hauteur {max(zs):.3f} m (réimport Blender × {export.GAME_IMPORT_SCALE})")
    return tris, max(zs)


def check_asset(folder):
    name = os.path.basename(folder)
    print(f"\n=== {name} ===")
    files = set(os.listdir(folder))
    # Chaque LOD a ses textures (<asset>_LOD<n>_<Type>.png) : l'importeur les associe par nom
    wanted = ({f"{name}{s}.fbx" for s in ("", "_LOD1", "_LOD2")}
              | {f"{name}{s}_{k}.png" for s in ("", "_LOD1", "_LOD2") for k in TEXTURES})
    check(wanted <= files, f"fichiers attendus présents (manquants : {sorted(wanted - files)})")
    extra = sorted(files - wanted)
    check(not extra, f"aucun fichier en trop ({extra})")

    tris = {}
    for suffix in ("", "_LOD1", "_LOD2"):
        path = os.path.join(folder, f"{name}{suffix}.fbx")
        if os.path.exists(path):
            count, height = check_mesh(path)
            if count is None:
                continue
            tris[suffix] = count
            if suffix == "" and name in EXPECTED_HEIGHT:
                check(abs(height - EXPECTED_HEIGHT[name]) < 0.01,
                      f"hauteur {height:.3f} m (attendu {EXPECTED_HEIGHT[name]:.3f} m)")
            in_game = game_height(path)
            check(abs(in_game - EXPECTED_HEIGHT[name]) < 0.01,
                  f"hauteur dans le jeu (sommets bruts × {export.GAME_IMPORT_SCALE}) "
                  f"{in_game:.3f} m (attendu {EXPECTED_HEIGHT[name]:.3f} m)")
    if len(tris) == 3:
        check(tris["_LOD1"] < tris[""] / 2, f"LOD1 sous 50 % ({tris['_LOD1']} / {tris['']})")
        check(tris["_LOD2"] < 500, f"LOD2 sous 500 triangles ({tris['_LOD2']})")

    sizes = set()
    for kind in TEXTURES:
        for suffix in ("", "_LOD1", "_LOD2"):
            path = os.path.join(folder, f"{name}{suffix}_{kind}.png")
            if os.path.exists(path):
                img = bpy.data.images.load(path)
                sizes.add(tuple(img.size))
    if sizes:
        w, h = next(iter(sizes))
        check(len(sizes) == 1, f"textures de même taille ({sorted(sizes)})")
        check(w == h and w & (w - 1) == 0 and 512 <= w <= 4096, f"textures carrées en puissance de 2 ({w}x{h})")


def main():
    folders = sorted(os.path.join(EXPORT, d) for d in os.listdir(EXPORT) if os.path.isdir(os.path.join(EXPORT, d)))
    for folder in folders:
        check_asset(folder)
    print("\n=== anchors.json ===")
    with open(os.path.join(ROOT, "anchors.json"), encoding="utf-8") as fh:
        assets = json.load(fh)["assets"]
    for folder in folders:
        name = os.path.basename(folder)
        check(bool(assets.get(name)), f"ancres de {name} ({len(assets.get(name, []))})")
    print(f"\n{len(errors)} erreur(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
