# Lille Totems : totems de station au design lillois

Mod pour Cities: Skylines II, compagnon de [Station Pylon Asset](https://mods.paradoxplaza.com/mods/115701/Windows) et de `lille_transport`. Il ajoute deux props :

| Prop             | Modèle                                                                                                                                                                                                                       | Hauteur |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- |
| `LilleTotemCube` | Cube M lumineux sur mât, le signal historique du métro lillois (`imports/pylon/totem_métro.jpg` du projet `métro_lille`)                                                                                                     | 5,15 m  |
| `LilleTotemInfo` | Totem d'information : mât rond surmonté d'un cube rouge, panneau brun accroché au mât et décollé du sol sur un pied étroit (style du totem piéton MEL), empilement pictogramme / nom / lignes / plan du totem de Saint-Denis | 3,56 m  |

![Aperçu](blender/out/preview.png)

**État : modèles 3D et code écrits, compilés et vérifiés sur les DLL installées. Pas encore testés en jeu.**

Prérequis : Write Everywhere (92908) et Station Entrance Visuals (95823).

Facultatif : Station Pylon Asset (115701), pour relier un totem à une station (nom et lignes).

Facultatifs :

- Station Pylon Asset (115701) : nom de la station, pastilles des lignes et panneau de sélection. Sans lui, ces zones restent vides.
- `lille_transport` : logos d'Ilévia, logo de marque du bandeau et plan du réseau. Sans lui, logos génériques de SEV, bandeau et cadre du plan vides.

## Logos et textes : dessinés par Write Everywhere

Les modèles ne contiennent **aucun logo ni texte**. Les faces du cube et les cadres du totem sont vierges. Write Everywhere y dessinera, comme pour les pylônes de Station Pylon Asset :

- le logo de l'exploitant de la ville (Ilévia avec `lille_transport`), selon les modes de la station : le cube montre le logo choisi dans son panneau (ou, en automatique, les deux premiers modes de la station parmi métro, train et tram), le totem d'information montre le logo du mode principal (bus < tram < train < métro) ;
- le nom de la station et les pastilles des lignes (formules de Station Pylon).

Les emplacements sont dans `anchors.json` (zones orange de `blender/out/preview_zones.png`). Les modèles restent ainsi publiables sans marque déposée.

## Générer les modèles

Blender 4.4 suffit, sans module externe. Depuis ce dossier :

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" --background --factory-startup --python blender/build_totems.py
```

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" --background --factory-startup --python blender/check_assets.py
```

Le premier script construit tout. Le second vérifie les exports selon le wiki [Asset Pipeline: Props](https://cs2.paradoxwikis.com/Asset_Pipeline:_Props) : noms, un seul matériau `_Mtl`, UV dans 0–1, LOD1 sous 50 % des triangles, LOD2 sous 500, pivot au sol, hauteur et textures.

| Sortie                     | Contenu                                                                                                                                                                                                                                                                                                                                                                                                                               |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `export/<Asset>/`          | `<Asset>.fbx`, `_LOD1.fbx`, `_LOD2.fbx` et les textures `_BaseColor`, `_ControlMask`, `_MaskMap`, `_Normal`, `_Emissive` (1024 px), en trois jeux : `<Asset>_<Type>.png`, `<Asset>_LOD1_<Type>.png`, `<Asset>_LOD2_<Type>.png`. L'importeur du jeu associe les textures à chaque maillage par son nom : sans les copies des LOD, ceux-ci n'ont aucune texture (gris ou violet de loin). C'est le dossier à donner à l'éditeur du jeu. |
| `anchors.json`             | Ancres des zones Write Everywhere, dans le repère du jeu, prêtes pour les `.wedefault.xml`                                                                                                                                                                                                                                                                                                                                            |
| `blender/out/totems.blend` | Scène pour retouches à la main : les totems et leurs LOD à l'origine, sans les objets de l'aperçu                                                                                                                                                                                                                                                                                                                                     |
| `blender/out/preview*.png` | Aperçus : couleurs réelles, et zones Write Everywhere en orange                                                                                                                                                                                                                                                                                                                                                                       |

Tout le contenu généré est écrasé à chaque lancement. Pour changer une cote, modifier les constantes en tête de `blender/totems/cube_m.py` ou `info.py`, puis relancer.

## Organisation du code des modèles

| Fichier                               | Rôle                                                                                                                       |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `blender/totems/geometry.py`          | Primitives bmesh (pavé, cylindre, biseau, renfoncement). Chaque face porte une zone de texture.                            |
| `blender/totems/cube_m.py`, `info.py` | Les deux props, en trois niveaux de détail (`build(lod)`), plus leurs ancres                                               |
| `blender/totems/textures.py`          | Palette : texture découpée en cases de 128 px, une couleur unie par zone (alu, gris foncé, faces lumineuses, brun, rouge…) |
| `blender/totems/export.py`            | Dépliage UV en palette, objets et matériaux, export FBX, `anchors.json`                                                    |

Les couleurs sont cuites dans `BaseColor`. `ControlMask` est noir : pas de variante de couleur, donc un rendu identique avec ou sans réglage dans l'éditeur. Seules les faces du cube M sont émissives, et très faiblement (`#161512`) : une lueur blanche douce la nuit, sous le M dessiné par Write Everywhere qui, lui, s'allume en rouge. Le cadre du plan n'est pas émissif (un émissif y faisait détecter une source de lumière à l'import).

Le totem d'information a ses détails en LOD0 seulement : chants et bagues en métal bronze (`trim`), faces du panneau renfoncées de 6 mm, cadres à lunette métal et fond renfoncé de 4 mm. Les ancres Write Everywhere sont placées devant le plan extérieur (chant, lunette), pour rester visibles sur les LOD1/LOD2 qui n'ont pas ces renfoncements.

## Le mod de code

Il reprend le fonctionnement de Station Pylon Asset (SPA), sans le dupliquer :

| Fichier                                                                               | Rôle                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Mod.cs`                                                                              | Attend Write Everywhere et SEV, puis lance les intégrations ci-dessous (celles de SPA seulement s'il est présent)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `Integration/WeBridge.cs`                                                             | Enregistre `layouts/` auprès de Write Everywhere, comme `StationPylon.Mod.RegisterModFiles`. WE applique `<Prefab>.wedefault.xml` à chaque objet du prefab de ce nom.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `Integration/StationPylonPanel.cs`                                                    | SPA n'ouvre son panneau que pour les objets nommés `NewStationPylonCube` / `NewStationPylonPrism`. Un postfix Harmony l'ouvre aussi pour `LilleTotemCube` et `LilleTotemInfo`. Le choix de la station, du type de lignes, etc. reste le code de SPA.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `Integration/SevLogos.cs`, `Integration/StationModes.cs`, `Formulas/TotemFormulas.cs` | Logos de mode. `StationPylonLink.Modes` trouve les modes de la station (bus, tram, train, métro) : lignes comptées par SEV pour chaque type, ou quais Modular Transport Station installés, reconnus à leur nom. Formules WE : `GetCubeLogoNS` et `GetCubeLogoEW` (faces du cube, en rouge : choix du menu **Logos du cube**, ou automatique selon la station), `GetStationLogoWhite` (cube rouge du totem d'information) et `GetStationLogo` (plaques blanches des bouches de `lille_bouches`, en marron), qui prennent le mode principal dans l'ordre bus < tram < train < métro. Les images viennent de `lille_transport` (rôles `<Mode><White/Black/Red>`), sinon des formules et icônes génériques de SEV. Sans station reliée, c'est le M. `GetMetroLogo` et `GetMetroLogoWhite` restent comme anciens noms. |
| `Domain/CubeLogoData.cs`, `Systems/CubeLogoSection.cs`, `Resources/LilleTotems.mjs`   | Menu **Logos du cube** du panneau d'information du cube. `CubeLogoSection` est une section du panneau d'objet sélectionné, comme celle de Station Pylon. `LilleTotems.mjs` est un module d'interface écrit à la main, sans compilation, et chargé par le jeu parce qu'il porte le nom de l'assembly : il dessine le menu déroulant. Le choix est un composant `CubeLogoData` posé sur le cube et enregistré dans la sauvegarde. Il n'existe pas en « Automatique ».                                                                                                                                                                                                                                                                                                                                               |
| `Integration/OperatorBranding.cs`                                                     | Formules `GetBrandLogo` et `GetNetworkMap` : demandent à `lille_transport` (`LilleTransport.OperatorImages.GetCurrent`, par réflexion) le logo de marque et le plan de l'exploitant de la ville. Image `Transparent` sinon.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| `Integration/StationPylonLink.cs`                                                     | Formules `GetStationName`, `GetLineCount` et `GetLineSource` : station reliée dans SPA (par réflexion). Sans SPA ou sans station : nom vide, aucune pastille. Un totem non relié n'affiche pas son propre nom, sauf s'il a été renommé. Un totem posé en sous-objet d'un bâtiment (bouches de `lille_bouches`) prend la station de ce bâtiment : nom par `BuildingName.GetMainBuildingName` de SEV, lignes du bâtiment.                                                                                                                                                                                                                                                                                                                                                                                           |
| `Integration/PrefabLookup.cs`                                                         | Recherche des prefabs par nom : `TryGetPrefab(PrefabID)` ne retrouve pas les modèles importés, dont l'identifiant contient le hachage de l'asset                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `Integration/TotemMenu.cs`, `Systems/TotemMenuSystem.cs`                              | Au chargement d'une partie ou de l'éditeur, ajoute aux deux prefabs un `UIObject` qui les range dans l'onglet **Métro** du menu Transports (catégorie `TransportationSubway`, juste après les pylônes de SPA), avec leur icône, et un `PlaceableObject` (1 000 ₵, comme SPA) s'il manque                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `LocaleSource.cs`                                                                     | Noms et descriptions des totems dans le menu (français, anglais)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `Resources/icons/`                                                                    | Icônes du menu (256 px, créées avec Asset Icon Creator), servies sous `coui://lilletotems/icons/<Prefab>.png`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `tools/generate_layouts.py`                                                           | Écrit `Resources/layouts/prefabLayouts/*.wedefault.xml` depuis `anchors.json`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |

Contenu des gabarits :

| Totem               | Zone                       | Contenu                                                                                                                                                  |
| ------------------- | -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Cube M              | 4 faces                    | Logo métro de l'exploitant (90 % de la face), qui s'allume en rouge la nuit                                                                              |
| Totem d'information | Cube rouge, recto et verso | Logo métro blanc                                                                                                                                         |
|                     | Haut du panneau            | Logo de marque de l'exploitant (`GetBrandLogo`, image `BrandOnDark` de `lille_transport`), puis nom de la station reliée (`GetStationName`), texte blanc |
|                     | Cadre anthracite           | Pastilles des lignes (sous-gabarit `LilleTotems:LineIcon`, `layouts/LineIcon.welayout.xml`, nombre donné par `GetLineCount`), grille 3 × 3               |
|                     | Cadre clair                | Plan du réseau (`GetNetworkMap`, image `Map` de `lille_transport`), sans lumière : le cadre n'est pas émissif                                            |

### Compiler et installer

Jeu fermé, depuis ce dossier :

```powershell
python tools/generate_layouts.py
```

```powershell
dotnet build -c Release
```

La compilation copie `LilleTotems.dll`, `0Harmony.dll`, `layouts/` et `icons/` dans `%USERPROFILE%\AppData\LocalLow\Colossal Order\Cities Skylines II\Mods\LilleTotems\`. `-p:Deploy=false` compile sans copier.

### Dans le jeu

1. Importer les deux modèles dans l'éditeur (voir plus bas) **sous leurs noms exacts**, `LilleTotemCube` et `LilleTotemInfo` : le mod reconnaît les totems par ce nom.
2. Les deux totems sont dans le menu **Transports > Métro**, avec leur icône. L'onglet suit le déblocage du métro (jalon du jeu).
3. Poser un totem, le sélectionner : le panneau de Station Pylon apparaît. Choisir la station avec la pipette et le type de lignes.
4. Le logo suit l'option _City line operator_ de SEV (Ilévia avec `lille_transport`) et les modes de la station : ajouter un quai de tram à une station de métro fait passer les faces est-ouest du cube au T.
5. Cliquer sur un cube M : la section **Logos du cube** du panneau d'information propose :
   - **Automatique** : selon la station. Ce sont les deux premiers modes présents parmi métro, train et tram, le premier sur les faces nord-sud (avant et arrière), le second sur les côtés. Un seul mode occupe les quatre faces. Sans station, c'est le M.
   - **Métro**, **Tram** ou **Train** : le même logo sur les quatre faces.
   - **Métro et tram**, **Métro et train** ou **Train et tram** : le premier au nord-sud, le second à l'est-ouest.
     Le choix est enregistré avec la ville.

Les totems ne sont pas proposés en amélioration de station (Modular Transport Station, par exemple) : le jeu n'accepte en amélioration que des bâtiments, dont l'emprise au sol (lot de 8 m minimum) est bien trop grande pour un totem.

Pour changer une icône, remplacer `Resources/icons/<Prefab>.png` (par exemple par une nouvelle image d'Asset Icon Creator, qui les enregistre dans `ModsData\AssetIconCreator\StaticObjectPrefab.<Prefab>.png`), puis recompiler.

Le journal est `Logs\LilleTotems.Mod.log`. Au démarrage, on doit y lire « Gabarits Write Everywhere enregistrés », « Formules de logos de Station Entrance Visuals reliées », « Panneau de Station Pylon ouvert aux totems lillois », puis « Intégration terminée ». Au chargement d'une partie : « LilleTotemCube ajouté à l'onglet Métro » et la même ligne pour `LilleTotemInfo`.

### À régler en jeu

- **Grille des lignes** : elle suit la convention de SPA (première pastille côté +X local, puis vers −X), mais son sens n'a pas pu être vérifié hors du jeu. Si elle déborde du cadre, l'ajuster dans l'éditeur de gabarits de Write Everywhere, puis reporter les valeurs dans `tools/generate_layouts.py`.
- **Taille du texte** du nom et des logos : mêmes ordres de grandeur que SPA, à affiner à l'œil.
- **Exploitant sans logo « Black »** : hors station reliée, le cube affiche la version `...Black` du logo blanc de l'exploitant. Pour un exploitant de `lille_transport`, prévoir l'image `<Cle>_SubwayBlack.png`.

## Importer les modèles dans le jeu (à faire à la main)

1. Menu principal > Éditeur > import d'asset, puis choisir `export/LilleTotemCube`.
2. Vérifier :
   - le pied posé au sol et la hauteur, à côté d'un lampadaire ;
   - l'orientation : la face avant du totem d'information doit regarder dans le même sens que le recto d'un pylône Station Pylon ;
   - la lueur des faces la nuit.
3. Même chose avec `export/LilleTotemInfo`.

L'export FBX (`-Z` avant, `Y` haut, transformation appliquée) suit les réglages usuels pour Unity. Il n'a pas encore été validé dans le jeu : c'est le « cube test » du guide. Si l'axe ou l'échelle sont faux, corriger `export_fbx` et `to_game` dans `export.py`, puis relancer.

## Droits

Les modèles sont originaux, inspirés du mobilier lillois. Aucun logo n'y figure. Les logos Ilévia restent fournis par `lille_transport`.
