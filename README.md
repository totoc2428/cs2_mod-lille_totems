**English** · [Français](README.fr.md)

# Lille Totems: Lille-style station totems

Mod for Cities: Skylines II, companion of [Station Pylon Asset](https://mods.paradoxplaza.com/mods/115701/Windows) and [Lille Transport](https://github.com/totoc2428/cs2_mod-lille_transport). It adds two props:

| Prop             | Model                                                                                                                                                                                                    | Height |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ |
| `LilleTotemCube` | Illuminated M cube on a pole, the historic sign of the Lille metro                                                                                                                                       | 5.15 m |
| `LilleTotemInfo` | Information totem: round pole topped with a red cube, brown panel hung on the pole and lifted off the ground on a narrow foot (style of the MEL pedestrian totem), with pictogram, name, lines and map | 3.56 m |

![Preview](blender/out/preview.png)

**Status: 3D models and code written, built and checked against the installed game DLLs. Not yet tested in game.**

Part of the Lille metro project, with [Lille Transport](https://github.com/totoc2428/cs2_mod-lille_transport) (Ilévia operator, station signs) and [Lille Bouches](https://github.com/totoc2428/cs2_mod-lille_bouches) (metro entrances).

## Requirements

- [Write Everywhere](https://mods.paradoxplaza.com/mods/92908/Windows) (92908)
- [Station Entrance Visuals](https://mods.paradoxplaza.com/mods/95823/Windows) (95823)

Optional:

- [Station Pylon Asset](https://mods.paradoxplaza.com/mods/115701/Windows) (115701): station name, line badges and the station selection panel. Without it, these areas stay empty.
- [Lille Transport](https://github.com/totoc2428/cs2_mod-lille_transport): Ilévia logos, brand logo of the header and network map. Without it, generic SEV logos, and an empty header and map frame.

## Build and install

Requires the [.NET SDK](https://dotnet.microsoft.com/download), Python 3 and an installed copy of the game. With the game closed, from this folder:

```powershell
python tools/generate_layouts.py
```

```powershell
dotnet build -c Release
```

The build copies `LilleTotems.dll`, `0Harmony.dll`, `LilleTotems.mjs`, `layouts/` and `icons/` to `%USERPROFILE%\AppData\LocalLow\Colossal Order\Cities Skylines II\Mods\LilleTotems\`. The game is looked for in `D:\SteamLibrary\steamapps\common\Cities Skylines II`; elsewhere, add `-p:GameManagedPath="<game>\Cities2_Data\Managed"`. `-p:Deploy=false` builds without copying.

### Import the models (by hand, once)

The models are ready in `export/`:

1. Main menu > Editor > asset import, then choose `export/LilleTotemCube`. Keep the **exact name** `LilleTotemCube`: the mod recognises the totems by this name.
2. Check:
   - the foot sits on the ground, and the height looks right next to a street light;
   - the orientation: the front of the information totem must face the same way as the front of a Station Pylon pylon;
   - the glow of the faces at night.
3. Same with `export/LilleTotemInfo`, named `LilleTotemInfo`.

The FBX export (`-Z` forward, `Y` up, transform applied) follows the usual Unity settings. It has not yet been validated in game: this is the « test cube » of the guide. If the axis or scale is wrong, fix `export_fbx` and `to_game` in `blender/totems/export.py`, then run the model build again.

## Using it in game

1. Both totems are in the **Transportation > Subway** menu, with their icon. The tab follows the unlocking of the metro (game milestone).
2. Place a totem and select it: the Station Pylon panel appears. Pick the station with the eyedropper, and the line type.
3. The logo follows the SEV _City line operator_ option (Ilévia with Lille Transport) and the station's modes: adding a tram platform to a metro station turns the east-west faces of the cube to T.
4. Click an M cube: the **Cube logos** section of the info panel offers:
   - **Automatic**: from the station. The first two modes present among metro, train and tram, in that order: the first on the north-south faces (front and back), the second on the sides. A single mode fills all four faces. With no station, it is the M.
   - **Metro**, **Tram** or **Train**: the same logo on all four faces.
   - **Metro and tram**, **Metro and train** or **Train and tram**: the first north-south, the second east-west.

   The choice is saved with the city.

The information totem shows the logo of the station's main mode, in the order bus < tram < train < metro.

The totems are not offered as station upgrades (Modular Transport Station, for example): the game only accepts buildings as upgrades, and their footprint (8 m lot minimum) is far too large for a totem.

To change an icon, replace `Resources/icons/<Prefab>.png` (for example with a new image from Asset Icon Creator, which saves them in `ModsData\AssetIconCreator\StaticObjectPrefab.<Prefab>.png`), then rebuild.

### Log

`Logs\LilleTotems.Mod.log` (written in French). At start-up it should show « Gabarits Write Everywhere enregistrés » (layouts registered), « Formules de logos de Station Entrance Visuals reliées » (SEV logo formulas bound), « Panneau de Station Pylon ouvert aux totems lillois » (Station Pylon panel opened to the totems), then « Intégration terminée » (integration done). When a game loads: « LilleTotemCube ajouté à l'onglet Métro » (added to the Subway tab), and the same line for `LilleTotemInfo`. Each choice in the cube menu writes « Cube N : logos « X » ».

### To adjust in game

- **Line grid**: it follows the SPA convention (first badge on the local +X side, then towards −X), but its direction could not be checked outside the game. If it overflows the frame, adjust it in the Write Everywhere layout editor, then copy the values into `tools/generate_layouts.py`.
- **Text size** of the name and logos: same orders of magnitude as SPA, to fine-tune by eye.
- **Operator without a red logo**: the cube takes the operator's dark (`Black`) logo, then the generic SEV icon. For a Lille Transport operator, provide `<Key>_SubwayRed.png` (and the other modes).

## Logos and text: drawn by Write Everywhere

The models contain **no logo and no text**. The cube faces and the totem frames are blank. Write Everywhere draws on them, as on the Station Pylon Asset pylons:

- the logo of the city's operator (Ilévia with Lille Transport), according to the station's modes (see [Using it in game](#using-it-in-game));
- the station name and the line badges (Station Pylon formulas).

The positions are in `anchors.json` (orange areas of `blender/out/preview_zones.png`). The models can thus be published with no trademark in them.

| Totem             | Area                    | Content                                                                                                                                     |
| ----------------- | ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| M cube            | 4 faces                 | Red logo (90 % of the face), chosen in the **Cube logos** menu or automatic, lit at night                                                   |
| Information totem | Red cube, front and back | White logo of the station's main mode                                                                                                      |
|                   | Top of the panel        | Operator brand logo (`GetBrandLogo`, `BrandOnDark` image of Lille Transport), then the name of the linked station (`GetStationName`), white text |
|                   | Dark grey frame         | Line badges (subtemplate `LilleTotems:LineIcon`, `layouts/LineIcon.welayout.xml`, count given by `GetLineCount`), 3 × 3 grid                |
|                   | Light frame             | Network map (`GetNetworkMap`, `Map` image of Lille Transport), unlit: the frame is not emissive                                             |

## Building the models

Blender 4.4 is enough, with no external module. From this folder:

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" --background --factory-startup --python blender/build_totems.py
```

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" --background --factory-startup --python blender/check_assets.py
```

The first script builds everything. The second checks the exports against the [Asset Pipeline: Props](https://cs2.paradoxwikis.com/Asset_Pipeline:_Props) wiki: names, a single `_Mtl` material, UVs within 0–1, LOD1 under 50 % of the triangles, LOD2 under 500, pivot on the ground, height and textures.

| Output                     | Content                                                                                                                                                                                                                                                                                                                                                            |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `export/<Asset>/`          | `<Asset>.fbx`, `_LOD1.fbx`, `_LOD2.fbx` and the `_BaseColor`, `_ControlMask`, `_MaskMap`, `_Normal`, `_Emissive` textures (1024 px), in three sets: `<Asset>_<Type>.png`, `<Asset>_LOD1_<Type>.png`, `<Asset>_LOD2_<Type>.png`. The game importer matches textures to each mesh by name: without the LOD copies, the LODs have no texture (grey or purple from afar). This is the folder to give to the game editor. |
| `anchors.json`             | Anchors of the Write Everywhere areas, in game coordinates, ready for the `.wedefault.xml` files                                                                                                                                                                                                                                                                   |
| `blender/out/totems.blend` | Scene for manual edits: the totems and their LODs at the origin, without the preview objects                                                                                                                                                                                                                                                                       |
| `blender/out/preview*.png` | Previews: real colours, and Write Everywhere areas in orange                                                                                                                                                                                                                                                                                                       |

All generated content is overwritten on each run. To change a dimension, edit the constants at the top of `blender/totems/cube_m.py` or `info.py`, then run again.

### Model code

| File                                  | Role                                                                                                                  |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `blender/totems/geometry.py`          | bmesh primitives (box, cylinder, bevel, recess). Each face carries a texture area.                                    |
| `blender/totems/cube_m.py`, `info.py` | The two props, in three levels of detail (`build(lod)`), plus their anchors                                           |
| `blender/totems/textures.py`          | Palette: texture split into 128 px cells, one flat colour per area (aluminium, dark grey, lit faces, brown, red…)      |
| `blender/totems/export.py`            | Palette UV unwrap, objects and materials, FBX export, `anchors.json`                                                  |

The colours are baked into `BaseColor`. `ControlMask` is black: no colour variation, so the same look with or without settings in the editor. Only the M cube faces are emissive, and very faintly (`#161512`): a soft white glow at night, under the M drawn by Write Everywhere, which lights up in red. The map frame is not emissive (an emissive there made the importer detect a light source).

The information totem has its details in LOD0 only: bronze metal edges and rings (`trim`), panel faces recessed by 6 mm, frames with a metal bezel and a background recessed by 4 mm. The Write Everywhere anchors are placed in front of the outer plane (edge, bezel), so that they stay visible on LOD1/LOD2, which do not have these recesses.

## The code mod

It reuses how Station Pylon Asset (SPA) works, without duplicating it:

| File                                                                                  | Role |
| ------------------------------------------------------------------------------------- | ---- |
| `Mod.cs`                                                                              | Waits for Write Everywhere and SEV, then starts the integrations below (the SPA ones only if SPA is present) |
| `Integration/WeBridge.cs`                                                             | Registers `layouts/` with Write Everywhere, like `StationPylon.Mod.RegisterModFiles`. WE applies `<Prefab>.wedefault.xml` to every object of the prefab with that name. |
| `Integration/StationPylonPanel.cs`                                                    | SPA only opens its panel for objects named `NewStationPylonCube` / `NewStationPylonPrism`. A Harmony postfix also opens it for `LilleTotemCube` and `LilleTotemInfo`. Choosing the station, the line type, etc. stays SPA's code. |
| `Integration/SevLogos.cs`, `Integration/StationModes.cs`, `Formulas/TotemFormulas.cs` | Mode logos. `StationPylonLink.Modes` finds the station's modes (bus, tram, train, metro): lines counted by SEV for each type, or installed Modular Transport Station platforms, recognised by their name. WE formulas: `GetCubeLogoNS` and `GetCubeLogoEW` (cube faces, in red: choice from the **Cube logos** menu, or automatic from the station), `GetStationLogoWhite` (red cube of the information totem) and `GetStationLogo` (white plates of the Lille Bouches entrances, in brown), which take the main mode in the order bus < tram < train < metro. The images come from Lille Transport (roles `<Mode><White/Black/Red>`), otherwise from the SEV formulas and generic icons. With no linked station, it is the M. `GetMetroLogo` and `GetMetroLogoWhite` remain as old names. |
| `Domain/CubeLogoData.cs`, `Systems/CubeLogoSection.cs`, `Resources/LilleTotems.mjs`   | **Cube logos** menu of the cube's info panel. `CubeLogoSection` is a section of the selected-object panel, like Station Pylon's. `LilleTotems.mjs` is a hand-written UI module, with no build step, loaded by the game because it carries the assembly's name: it draws the drop-down. The choice is a `CubeLogoData` component set on the cube and saved with the city. It does not exist for « Automatic ». |
| `Integration/OperatorBranding.cs`                                                     | Formulas `GetBrandLogo` and `GetNetworkMap`: ask Lille Transport (`LilleTransport.OperatorImages.GetCurrent`, by reflection) for the brand logo and map of the city's operator. `Transparent` image otherwise. |
| `Integration/StationPylonLink.cs`                                                     | Formulas `GetStationName`, `GetLineCount` and `GetLineSource`: station linked in SPA (by reflection). Without SPA or without a station: empty name, no badge. An unlinked totem does not show its own name, unless it was renamed. A totem placed as a sub-object of a building (Lille Bouches entrances) takes that building's station: name through SEV's `BuildingName.GetMainBuildingName`, lines of the building. |
| `Integration/PrefabLookup.cs`                                                         | Finds prefabs by name: `TryGetPrefab(PrefabID)` does not find imported models, whose identifier contains the asset hash |
| `Integration/TotemMenu.cs`, `Systems/TotemMenuSystem.cs`                              | When a game or the editor loads, adds to both prefabs a `UIObject` that puts them in the **Subway** tab of the Transportation menu (category `TransportationSubway`, right after the SPA pylons), with their icon, and a `PlaceableObject` (₵1,000, like SPA) if missing |
| `LocaleSource.cs`                                                                     | Names and descriptions of the totems in the menu (French, English) |
| `Resources/icons/`                                                                    | Menu icons (256 px, made with Asset Icon Creator), served as `coui://lilletotems/icons/<Prefab>.png` |
| `tools/generate_layouts.py`                                                           | Writes `Resources/layouts/prefabLayouts/*.wedefault.xml` from `anchors.json` |

## Rights

The models are original, inspired by Lille street furniture. They contain no logo. The Ilévia logos are provided by Lille Transport; they are trademarks of Ilévia and of the Métropole Européenne de Lille, and this mod is not affiliated with either of them.
