const MODULE_ID = "gmj-seventies-dice";
const SYSTEM = { id: MODULE_ID, name: "GM Jeremy's Seventies Dice" };
const FACES = `modules/${MODULE_ID}/faces`;

/*
 * 70s retro / brutalist dice. Each face is its own image (tools/build_faces.py):
 * a brown enamel background painted in 3D on the Dice So Nice! meshes, a cream
 * bezel, 70s art anchored to each face's real corners and edges (rainbow arcs,
 * arches, suns, cream blocks, a brutalist building) and a centred cream serif
 * number with a dark halo. Plain (non-metallic) finish.
 * The d4 uses cream text numbers over a matching rainbow-arch texture.
 */
const DICE = {
  d6:   ["1", "2", "3", "4", "5", "6"],
  d8:   ["1", "2", "3", "4", "5", "6", "7", "8"],
  d10:  ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
  d12:  ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"],
  d20:  Array.from({ length: 20 }, (_, i) => String(i + 1)),
  d100: ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"]
};

Hooks.once("diceSoNiceReady", async (dice3d) => {
  dice3d.addSystem(SYSTEM, "default");

  const base = {
    category: "GM Jeremy's Seventies Dice",
    edge: "#d9b77a",
    material: "plastic",
    visibility: "hidden"
  };
  dice3d.addColorset({ ...base, name: `${MODULE_ID}-faces`, description: "Seventies Faces",
    background: "#3e1e14", foreground: "#f6e4bc", outline: "#2a120a", texture: "none" }, "default");

  await dice3d.addTexture(`${MODULE_ID}-d4`, {
    name: "Seventies d4 Pattern",
    composite: "source-over",
    source: `modules/${MODULE_ID}/textures/d4-pattern.png`,
    bump: "",
    material: "plastic"
  });
  dice3d.addColorset({ ...base, name: `${MODULE_ID}-d4`, description: "Seventies d4",
    background: "#3e1e14", foreground: "#f6e4bc", outline: "#2a120a", texture: `${MODULE_ID}-d4` }, "default");

  await dice3d.addDicePreset({ type: "d4", labels: ["1", "2", "3", "4"], system: SYSTEM.id, colorset: `${MODULE_ID}-d4` });
  for (const [type, labels] of Object.entries(DICE)) {
    await dice3d.addDicePreset({
      type,
      labels: labels.map(l => `${FACES}/${type}/${l}.png`),
      system: SYSTEM.id,
      colorset: `${MODULE_ID}-faces`
    });
  }
});
