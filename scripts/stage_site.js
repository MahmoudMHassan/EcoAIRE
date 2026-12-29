// Only these files belong in the static site. Start in an empty directory.
const fs = require("node:fs");
const path = require("node:path");

const files = [
  "index.html", "styles.css", "app.js", "plots.js", "data/studies.js", "data/methods.js", "data/passages.js",
  ...["lakes", "plots", "density", "growth", "survey", "basins"].map(id => `assets/passages/${id}.png`),
  "data/processed/biotic-resistance.jsonld",
  "assets/mark.svg", "assets/lake.webp", "assets/studies.webp",
  "assets/fonts/dm-sans.woff2", "assets/fonts/stix-two-text.woff2",
  "assets/fonts/dm-sans-OFL.txt", "assets/fonts/stix-two-text-OFL.txt"
];

function stageSite(root) {
  if (fs.readdirSync(root).length) throw new Error("Site directory must be empty");
  for (const file of files) {
    const source = path.resolve(file);
    if (fs.realpathSync(source) !== source || !fs.statSync(source).isFile()) {
      throw new Error("Expected regular site file: " + file);
    }
    const target = path.join(root, file);
    fs.mkdirSync(path.dirname(target), {recursive:true});
    fs.copyFileSync(source, target, fs.constants.COPYFILE_EXCL);
  }
}

module.exports = { files, stageSite };
