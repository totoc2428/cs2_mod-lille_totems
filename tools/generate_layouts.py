"""Génère les gabarits Write Everywhere des totems à partir de anchors.json.

Usage, depuis le dossier lille_totems (Python 3, sans module externe) :
  python tools/generate_layouts.py

Écrit Resources/layouts/prefabLayouts/<Prefab>.wedefault.xml. Write Everywhere applique
chaque fichier à tous les objets du prefab du même nom. Les positions viennent des ancres
exportées par blender/build_totems.py : relancer ce script après chaque changement de cote.

Le format reprend celui des gabarits de Station Pylon Asset (PylonPrismSide.welayout.xml) :
- logos, logo de marque, plan : images de l'atlas « StationEntranceVisuals:main »,
  choisies par nos formules (marque et plan fournis par Lille Transport) ;
- nom : station reliée dans le panneau Station Pylon ;
- lignes : sous-gabarit « StationPylon:LineIcon », répété autant de fois que de lignes.

Les gabarits n'appellent que les formules de Lille Totems (TotemFormulas), qui renvoient
une valeur neutre quand Station Pylon ou Lille Transport manquent.
"""
import json
import math
import os
from xml.sax.saxutils import quoteattr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANCHORS = os.path.join(ROOT, "anchors.json")
LAYOUTS = os.path.join(ROOT, "Resources", "layouts")
OUT = os.path.join(LAYOUTS, "prefabLayouts")

SEV_ATLAS = "StationEntranceVisuals:main"
FN_TOTEM = "&LilleTotems.Formulas.TotemFormulas;"
FN_NIGHT = "&BelzontWE.Builtin.WEEffectsFn;GetNightLight01"
FN_CONTRAST = "&BelzontWE.Builtin.WEColorsFn;GetContrastColor"
FN_SEV_LINES = "&StationEntranceVisuals.Formulas.LinesUtils;"
FN_SEV_DISPLAY = "&StationEntranceVisuals.Formulas.DisplaySettings;"

# Sous-gabarit des pastilles de lignes (layouts/LineIcon.welayout.xml, nommé d'après l'assembly)
LINE_ICON_LAYOUT = "LilleTotems:LineIcon"

# Bandeau du haut du totem d'information : logo de marque au-dessus, nom de la station dessous.
# Proportions des images de Lille Transport (Ilevia_BrandOnDark.png 1024 x 512,
# Ilevia_Map.png 959 x 1024) : un autre exploitant doit fournir des images aux mêmes proportions.
# Write Everywhere dessine chaque image à ses proportions réelles : une image plus large
# déborderait du cadre. Lille Transport vérifie ces proportions au chargement
# (OperatorRegistry.ExpectedAspect, avertissement dans son journal) : garder les deux en accord.
BRAND_ASPECT = 1024 / 512
BRAND_HEIGHT = 0.24
NAME_TEXT_HEIGHT = 0.10
BAND_MARGIN = 0.03
MAP_ASPECT = 959 / 1024
MAP_MARGIN = 0.02

# Logo du cube M : la nuit, le M s'allume en rouge (le caisson ne garde qu'une lueur douce)
CUBE_LOGO_RED = "E3122DFF"
CUBE_LOGO_GLOW = 3.0

# Pastilles de lignes (sous-gabarit StationPylon:LineIcon, 0,22 m de côté)
LINE_ICON = 0.22
LINE_STEP = 0.25
LINE_COLUMNS = 3
LINE_ROWS = 3


def f(x):
    return f"{x:.4f}".rstrip("0").rstrip(".") if x else "0"


def transform(pos, rot_y, scale, pivot="MiddleCenter", alignment="Center", instance_count=None,
              array=(1, 1), spacing=(0.0, 0.0), extra_attrs=""):
    count = (f'<instanceCount formulae={quoteattr(instance_count)}>1</instanceCount>'
             if instance_count else "<instanceCount>-1</instanceCount>")
    sx, sy = scale
    return f"""      <transform pivot="{pivot}" alignment="{alignment}"{extra_attrs} arrayAxisOrder="XYZ">
        <offsetPosition x="{f(pos['x'])}" y="{f(pos['y'])}" z="{f(pos['z'])}" />
        <offsetRotation x="0" y="{f(rot_y)}" z="0" />
        <scale x="{f(sx)}" y="{f(sy)}" z="1" />
        <mustDraw>1</mustDraw>
        {count}
        <arrayInstances x="{array[0]}" y="{array[1]}" z="1" />
        <arraySpacing x="{f(spacing[0])}" y="{f(spacing[1])}" z="0" />
      </transform>"""


def style(color="FFFFFFFF", emissive="FFFFFFFF", night_glow=0.0):
    intensity = (f'<emissiveIntensity formulae={quoteattr(f"{FN_NIGHT}.*{f(night_glow)}")}>0</emissiveIntensity>'
                 if night_glow else "<emissiveIntensity>0</emissiveIntensity>")
    return f"""      <defaultStyle>
        <color>{color}</color>
        <emissiveColor>{emissive}</emissiveColor>
        <metallic>0</metallic>
        <smoothness>0</smoothness>
        {intensity}
        <emissiveExposureWeight>0</emissiveExposureWeight>
        <coatStrength>0</coatStrength>
        <colorMask1>FFFFFF</colorMask1>
        <colorMask2>FFFFFF</colorMask2>
        <colorMask3>FFFFFF</colorMask3>
      </defaultStyle>"""


def child(name, body):
    return f"""  <children>
    <self itemName={quoteattr(name)}>
{body}
    </self>
  </children>"""


def image_item(name, pos, rot_y, height, formula, default, night_glow, emissive="FFFFFFFF"):
    """Image de l'atlas SEV, haute de `height` mètres, à ses proportions d'origine.

    Write Everywhere dessine une image sur un quad de (largeur/hauteur) x 1 m, puis lui
    applique l'échelle (WERenderingHelper, WEPreCullingSystem). L'échelle doit donc être
    uniforme : avec (largeur, hauteur), la largeur était multipliée deux fois par le
    rapport L/H (logo de marque deux fois trop large, plan aplati).
    """
    image = f"""      <imageMesh atlas="{SEV_ATLAS}">
        <mesh></mesh>
        <image formulae={quoteattr(FN_TOTEM + formula)}>{default}</image>
      </imageMesh>"""
    return child(name, transform(pos, rot_y, (height, height)) + "\n" + image + "\n"
                 + style(emissive=emissive, night_glow=night_glow))


def shifted(anchor, dy):
    """Position de l'ancre décalée verticalement (l'axe Y du jeu ne dépend pas de la face)."""
    p = dict(anchor["offsetPosition"])
    p["y"] += dy
    return p


def logo(anchor, formula, default, size_ratio=0.9, night_glow=2.0, emissive="FFFFFFFF"):
    """Logo métro (images carrées de 512 px), centré sur l'ancre."""
    size = min(anchor["width"], anchor["height"]) * size_ratio
    return image_item(f"Logo {anchor['name']}", anchor["offsetPosition"], anchor["offsetRotation"]["y"],
                      size, formula, default, night_glow, emissive)


def station_name(anchor, pos=None, text_height=0.13):
    text = f"""      <textMesh fontName="">
        <text formulae={quoteattr(FN_TOTEM + "GetStationName")}></text>
        <MaxWidthMeters>{f(anchor['width'] - 0.04)}</MaxWidthMeters>
      </textMesh>"""
    return child(f"Nom {anchor['name']}",
                 transform(pos or anchor["offsetPosition"], anchor["offsetRotation"]["y"], (text_height, text_height))
                 + "\n" + text + "\n" + style(night_glow=1.0))


def brand_and_name(anchor):
    """Bandeau du haut : logo de marque de l'exploitant en haut, nom de la station dessous.

    Le logo garde son éclairage de nuit discret, comme le nom (pas d'émissif sur le modèle).
    """
    if BRAND_HEIGHT * BRAND_ASPECT > anchor["width"]:
        raise ValueError(f"logo de marque plus large ({BRAND_HEIGHT * BRAND_ASPECT:.2f} m) "
                         f"que le bandeau ({anchor['width']:.2f} m)")
    half = anchor["height"] / 2
    brand_y = half - BAND_MARGIN - BRAND_HEIGHT / 2
    name_y = -half + BAND_MARGIN + NAME_TEXT_HEIGHT / 2
    brand = image_item(f"Marque {anchor['name']}", shifted(anchor, brand_y), anchor["offsetRotation"]["y"],
                       BRAND_HEIGHT, "GetBrandLogo", "Transparent", night_glow=1.0)
    return [brand, station_name(anchor, shifted(anchor, name_y), NAME_TEXT_HEIGHT)]


def network_map(anchor):
    """Plan du réseau dans le cadre clair, sans aucune lumière : une simple image posée."""
    height = min(anchor["height"] - 2 * MAP_MARGIN, (anchor["width"] - 2 * MAP_MARGIN) / MAP_ASPECT)
    return image_item(f"Plan {anchor['name']}", anchor["offsetPosition"], anchor["offsetRotation"]["y"],
                      height, "GetNetworkMap", "Transparent", night_glow=0.0)


def lines(anchor):
    """Grille de pastilles en haut de la zone, disposée comme dans Station Pylon.

    Station Pylon (PylonPrismSide, « Lines Small ») place la première pastille côté +X
    local de la face et avance en X négatif, ligne par ligne vers le bas. On reproduit
    cette convention : l'origine de la grille est décalée de +X local (tourné de la
    rotation Y de la face) et l'espacement horizontal est négatif.
    """
    p = dict(anchor["offsetPosition"])
    a = math.radians(anchor["offsetRotation"]["y"])
    local_x = (math.cos(a), -math.sin(a))  # axe X local de la face, dans le plan XZ du jeu
    start_x = anchor["width"] / 2 - LINE_ICON / 2 - 0.02
    p["x"] += local_x[0] * start_x
    p["z"] += local_x[1] * start_x
    p["y"] += anchor["height"] / 2 - LINE_ICON / 2 - 0.02
    layout = f"""      <layoutMesh>
        <layout>{LINE_ICON_LAYOUT}</layout>
      </layoutMesh>"""
    return child(f"Lignes {anchor['name']}",
                 transform(p, anchor["offsetRotation"]["y"], (0, 0.3), pivot="TopLeft", alignment="Left",
                           instance_count=f"{FN_TOTEM}GetLineCount",
                           array=(LINE_COLUMNS, LINE_ROWS), spacing=(-LINE_STEP, -LINE_STEP))
                 + "\n" + layout)


# Faces du cube : avant et arrière (axe z) = nord-sud, côtés (axe x) = est-ouest.
# Station métro et tram : M au nord-sud, T à l'est-ouest (GetCubeLogoNS / GetCubeLogoEW).
CUBE_NORTH_SOUTH = ("face_avant", "face_arriere")


def layout_cube(anchors):
    return [logo(a, "GetCubeLogoNS" if a["name"] in CUBE_NORTH_SOUTH else "GetCubeLogoEW",
                 "GenericSubwayOperatorBlack", size_ratio=0.9,
                 night_glow=CUBE_LOGO_GLOW, emissive=CUBE_LOGO_RED) for a in anchors]


def layout_info(anchors):
    items = []
    for a in anchors:
        kind = a["name"].split("_")[0]
        if kind == "picto":
            items.append(logo(a, "GetStationLogoWhite", "GenericSubwayOperatorWhite", size_ratio=1.0, night_glow=1.0))
        elif kind == "nom":
            items.extend(brand_and_name(a))
        elif kind == "lignes":
            items.append(lines(a))
        elif kind == "info":
            items.append(network_map(a))
    return items


def line_icon_layout():
    """Sous-gabarit d'une pastille de ligne (« LilleTotems:LineIcon »).

    Même rendu que StationPylon:LineIcon (forme de SEV, couleur et numéro de la ligne),
    mais la source des lignes est notre formule GetLineSource : les gabarits n'appellent
    ainsi jamais Station Pylon directement, qui reste facultatif.
    Write Everywhere renseigne vars["$idx"] pour chaque pastille de la grille.
    """
    src = f"{FN_TOTEM}GetLineSource/"
    line = f"{src}{FN_SEV_LINES}GetLineData"
    return f"""<WELayout>
  <self itemName="BG">
    <transform pivot="MiddleCenter" alignment="Center" useFormulaeToCheckIfDraw="true" arrayAxisOrder="XYZ">
      <offsetPosition x="0" y="0" z="0" />
      <offsetRotation x="0" y="0" z="0" />
      <scale x="{f(LINE_ICON)}" y="{f(LINE_ICON)}" z="1" />
      <mustDraw>1</mustDraw>
      <instanceCount>-1</instanceCount>
      <arrayInstances x="1" y="1" z="1" />
      <arraySpacing x="0" y="0" z="0" />
    </transform>
    <imageMesh atlas="{SEV_ATLAS}">
      <mesh></mesh>
      <image formulae={quoteattr(src + FN_SEV_DISPLAY + "GetShapeIcon")}>LineBgSquare</image>
    </imageMesh>
    <defaultStyle>
      <color>FFFFFFFF</color>
      <emissiveColor formulae={quoteattr(line + ".Color")}>FFFFFFFF</emissiveColor>
      <metallic>0</metallic>
      <smoothness>0</smoothness>
      <emissiveIntensity formulae={quoteattr(f"{FN_NIGHT}.*3")}>0</emissiveIntensity>
      <emissiveExposureWeight>0</emissiveExposureWeight>
      <coatStrength>0</coatStrength>
      <colorMask1 formulae={quoteattr(line + ".Color")}>FFFFFF</colorMask1>
      <colorMask2 formulae={quoteattr(line + ".Color/" + FN_CONTRAST)}>FFFFFF</colorMask2>
      <colorMask3>FFFFFF</colorMask3>
    </defaultStyle>
  </self>
  <children>
    <self itemName="ID">
      <transform pivot="MiddleCenter" alignment="Center" arrayAxisOrder="XYZ">
        <offsetPosition x="0" y="0" z="0" />
        <offsetRotation x="0" y="0" z="0" />
        <scale x="0.1" y="0.1" z="1" />
        <mustDraw>1</mustDraw>
        <instanceCount>-1</instanceCount>
        <arrayInstances x="1" y="1" z="1" />
        <arraySpacing x="0" y="0" z="0" />
      </transform>
      <textMesh fontName="">
        <text formulae={quoteattr(line + ".GetDisplayName")}></text>
        <MaxWidthMeters>{f(LINE_ICON - 0.04)}</MaxWidthMeters>
      </textMesh>
      <defaultStyle>
        <color formulae={quoteattr(line + ".Color/" + FN_CONTRAST)}>FFFFFFFF</color>
        <emissiveColor formulae={quoteattr(line + ".Color/" + FN_CONTRAST)}>FFFFFFFF</emissiveColor>
        <metallic>0</metallic>
        <smoothness>0</smoothness>
        <emissiveIntensity formulae={quoteattr(f"{FN_NIGHT}.*3")}>0</emissiveIntensity>
        <emissiveExposureWeight>0</emissiveExposureWeight>
        <coatStrength>0</coatStrength>
        <colorMask1>FFFFFF</colorMask1>
        <colorMask2>FFFFFF</colorMask2>
        <colorMask3>FFFFFF</colorMask3>
      </defaultStyle>
    </self>
  </children>
</WELayout>
"""


BUILDERS = {"LilleTotemCube": layout_cube, "LilleTotemInfo": layout_info}


def write(path, xml, count):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(xml)
    # Sortie sans accents : la console Windows (page de codes OEM) les affiche mal.
    print(f"  {os.path.relpath(path, ROOT)} ({count} objet(s))")


def main():
    with open(ANCHORS, encoding="utf-8") as fh:
        assets = json.load(fh)["assets"]
    os.makedirs(OUT, exist_ok=True)
    for prefab, builder in BUILDERS.items():
        items = builder(assets[prefab])
        xml = "<WELayout>\n" + "\n".join(items) + "\n</WELayout>\n"
        write(os.path.join(OUT, f"{prefab}.wedefault.xml"), xml, len(items))
    # Sous-gabarits : à la racine de layouts/, nommés « LilleTotems:<fichier> » par WE
    write(os.path.join(LAYOUTS, "LineIcon.welayout.xml"), line_icon_layout(), 2)


if __name__ == "__main__":
    main()
