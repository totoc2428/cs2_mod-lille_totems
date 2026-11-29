/*!
 * Cities: Skylines II UI Module
 *
 * Id: LilleTotems
 * Author: Lille Totems
 * Version: 1.0.0
 * Dependencies:
 */
// Module d'interface de Lille Totems, écrit à la main (sans compilation) : le jeu le charge
// depuis le dossier du mod parce qu'il porte le nom de l'assembly (LilleTotems.mjs).
//
// Ajoute au panneau d'information du cube M la section « Logos du cube » : un menu déroulant
// qui choisit les logos des faces. La section C# est LilleTotems.Systems.CubeLogoSection
// (Systems/CubeLogoSection.cs) : liaisons CubeLogo, CubeLogoLabels et SetCubeLogo du groupe
// « LilleTotems ». Les libellés viennent du C#, dans la langue du jeu.

const React = window.React;
const api = window["cs2/api"];
const ui = window["cs2/ui"];
const modding = window["cs2/modding"];
const h = React.createElement;

const GROUP = "LilleTotems";
const SECTION = "LilleTotems.Systems.CubeLogoSection";

const choice$ = api.bindValue(GROUP, "CubeLogo", 0);
const labels$ = api.bindValue(GROUP, "CubeLogoLabels", "");
const setChoice = (value) => api.trigger(GROUP, "SetCubeLogo", value);

const PANEL = "game-ui/game/components/selected-info-panel/shared-components/";
let InfoSection = null;
let InfoRow = null;
let dropdownTheme = null;

const CubeLogoSection = () => {
  const choice = api.useValue(choice$);
  const labels = (api.useValue(labels$) || "").split("|");
  const title = labels[0] || "";
  const options = labels.slice(1);

  const items = options.map((label, value) =>
    h(ui.DropdownItem, {
      key: value,
      theme: dropdownTheme,
      value: value,
      selected: value === choice,
      closeOnSelect: true,
      onChange: () => setChoice(value),
    }, label));
  const dropdown = h(ui.Dropdown, { theme: dropdownTheme, content: items },
    h(ui.DropdownToggle, null, options[choice] || options[0] || ""));

  if (!InfoSection || !InfoRow) {
    // Repli si le jeu a déplacé ses composants : un simple bloc
    return h("div", { style: { display: "flex", alignItems: "center", margin: "8rem 24rem" } },
      h("span", { style: { flex: 1 } }, title), dropdown);
  }
  return h(InfoSection, { disableFocus: true },
    h(InfoRow, { left: title, right: dropdown, uppercase: true, disableFocus: true }));
};

const register = (moduleRegistry) => {
  try {
    InfoSection = modding.getModule(PANEL + "info-section/info-section.tsx", "InfoSection");
    InfoRow = modding.getModule(PANEL + "info-row/info-row.tsx", "InfoRow");
    dropdownTheme = modding.getModule("game-ui/menu/themes/dropdown.module.scss", "classes");
  } catch (e) {
    console.warn("LilleTotems : composants du panneau introuvables", e);
  }
  moduleRegistry.extend(
    "game-ui/game/components/selected-info-panel/selected-info-sections/selected-info-sections.tsx",
    "selectedInfoSectionComponents",
    (components) => {
      components[SECTION] = CubeLogoSection;
      return components;
    });
};

export const hasCSS = false;
export default register;
