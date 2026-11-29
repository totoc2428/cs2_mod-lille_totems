"""Palette de textures commune aux deux totems.

La texture (1024 px) est découpée en cases de 128 px (grille 8 x 8). Chaque zone
occupe une case entière, remplie d'une couleur unie ; les UV restent dans la case
moins une marge de 8 px, pour éviter les bavures entre cases aux niveaux de mipmap.

Les couleurs sont cuites dans BaseColor et le ControlMask est noir : le totem
s'affiche correctement sans variantes de couleur réglées dans l'éditeur.
"""
import os

import numpy as np

SIZE = 1024
CELL = 128
MARGIN = 8
GRID = SIZE // CELL

# zone : case (colonne, ligne depuis le bas), couleur, métal, vernis, brillance, émissif
ZONES = {
    "alu":        dict(cell=(0, 0), color="#A7ABAF", metal=0.80, coat=0.20, gloss=0.55),
    "dark":       dict(cell=(1, 0), color="#3A3C3F", metal=0.10, coat=0.00, gloss=0.30),
    "light_grey": dict(cell=(2, 0), color="#C9CCCF", metal=0.20, coat=0.00, gloss=0.40),
    "pole":       dict(cell=(3, 0), color="#B8BBBE", metal=0.30, coat=0.10, gloss=0.35),
    # Émissif très faible : simple lueur blanche douce du caisson la nuit, le logo
    # (dessiné par Write Everywhere) s'allume en rouge par-dessus. À #3D3A34, le cube
    # restait encore trop lumineux en jeu.
    "face_lit":   dict(cell=(4, 0), color="#F4F4F2", metal=0.00, coat=0.30, gloss=0.60, emissive="#161512"),
    "body":       dict(cell=(5, 0), color="#3B2A22", metal=0.00, coat=0.10, gloss=0.35),
    "accent":     dict(cell=(6, 0), color="#C8102E", metal=0.00, coat=0.20, gloss=0.45),
    "anthracite": dict(cell=(7, 0), color="#2E2F31", metal=0.05, coat=0.00, gloss=0.40),
    # Cadre du plan : pas d'émissif. Le plan est une image Write Everywhere posée dessus ;
    # un émissif ici faisait détecter une source de lumière à l'import (« single lights »).
    "info_lit":   dict(cell=(0, 1), color="#E6E7E8", metal=0.00, coat=0.40, gloss=0.65),
    # Chants, bagues et cadres en métal bronze foncé : détache les volumes du brun du corps.
    "trim":       dict(cell=(1, 1), color="#231B17", metal=0.55, coat=0.20, gloss=0.50),
}
ZONE_NAMES = list(ZONES)
UNUSED = "#808080"

TEXTURE_KINDS = ("BaseColor", "ControlMask", "MaskMap", "Normal", "Emissive")


def zone_id(name):
    return ZONE_NAMES.index(name)


def zone_name(zid):
    return ZONE_NAMES[zid]


def cell_uv_rect(name):
    """Rectangle UV (u0, v0, u1, v1) utilisable dans la case de la zone, marge déduite."""
    col, row = ZONES[name]["cell"]
    u0 = (col * CELL + MARGIN) / SIZE
    v0 = (row * CELL + MARGIN) / SIZE
    u1 = ((col + 1) * CELL - MARGIN) / SIZE
    v1 = ((row + 1) * CELL - MARGIN) / SIZE
    return u0, v0, u1, v1


def _rgb(hexa):
    return [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def _texel(kind, z):
    if kind == "BaseColor":
        return _rgb(z["color"]) + [1.0]
    if kind == "ControlMask":
        return [0.0, 0.0, 0.0, 1.0]  # pas de variante de couleur ; alpha blanc = pas de neige
    if kind == "MaskMap":
        return [z["metal"], z["coat"], 0.0, z["gloss"]]
    if kind == "Normal":
        return [0.5, 0.5, 1.0, 1.0]
    if kind == "Emissive":
        return (_rgb(z["emissive"]) if "emissive" in z else [0.0, 0.0, 0.0]) + [1.0]
    raise ValueError(kind)


def build_arrays():
    """Renvoie {kind: tableau float32 (SIZE, SIZE, 4)}, ligne 0 = bas de l'image (convention Blender)."""
    out = {}
    unused = dict(color=UNUSED, metal=0.0, coat=0.0, gloss=0.3)
    for kind in TEXTURE_KINDS:
        arr = np.empty((SIZE, SIZE, 4), dtype=np.float32)
        arr[:, :] = _texel(kind, unused)
        for z in ZONES.values():
            col, row = z["cell"]
            arr[row * CELL:(row + 1) * CELL, col * CELL:(col + 1) * CELL] = _texel(kind, z)
        out[kind] = arr
    return out


def save_textures(bpy, folder, asset_name, arrays):
    """Écrit <asset>_<Kind>.png dans `folder`, et les mêmes textures pour chaque LOD
    (<asset>_LOD1_<Kind>.png, <asset>_LOD2_<Kind>.png) ; renvoie {kind: chemin} du principal.

    L'importeur du jeu associe les textures à chaque maillage par son nom : sans ces copies,
    les LOD n'ont aucune texture et l'objet devient gris ou violet de loin (constaté avec
    les bouches de Lille Bouches le 29/11/2026). Palette de cases unies : même taille.
    """
    os.makedirs(folder, exist_ok=True)
    paths = {}
    for kind, arr in arrays.items():
        name = f"{asset_name}_{kind}"
        img = bpy.data.images.get(name) or bpy.data.images.new(name, SIZE, SIZE, alpha=True)
        if kind != "BaseColor":
            img.colorspace_settings.name = "Non-Color"
        img.pixels.foreach_set(arr.ravel())
        img.file_format = "PNG"
        for suffix in ("", "_LOD1", "_LOD2"):
            path = os.path.join(folder, f"{asset_name}{suffix}_{kind}.png")
            img.filepath_raw = path
            img.save()
        paths[kind] = os.path.join(folder, name + ".png")
        img.filepath_raw = paths[kind]
    return paths
