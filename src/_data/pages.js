// Loads each page's sections from src/content/<page>.json (edited in the control panel under Pages)
const fs = require("fs"), path = require("path");
module.exports = () => {
  const dir = path.join(__dirname, "..", "content"), out = {};
  for (const f of fs.readdirSync(dir)) if (f.endsWith(".json")) out[f.replace(".json", "")] = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
  return out;
};
