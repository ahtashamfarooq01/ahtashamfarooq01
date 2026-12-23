// The profile card: signature and today's quote, on its own dark background so it
// reads the same in every GitHub theme. The day changes at midnight in Pakistan.
const quotes = require("../quotes.json");
const signature = require("../signature.json");

const DAY = 86400000;
const PAKISTAN = 5 * 3600000;
const escape = (s) => s.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

function wrap(text, max) {
  const lines = [""];
  for (const word of text.split(" ")) {
    const line = `${lines[lines.length - 1]} ${word}`.trim();
    if (line.length <= max) lines[lines.length - 1] = line;
    else lines.push(word);
  }
  return lines;
}

function render(now) {
  const { text, by } = quotes[Math.floor((now + PAKISTAN) / DAY) % quotes.length];
  const size = text.length <= 56 ? 34 : 29;
  const lead = Math.round(size * 1.3);
  const lines = wrap(text, size === 34 ? 29 : 35);
  const top = 196;
  const byline = top + (lines.length - 1) * lead + 46;
  const height = byline + 40;
  const rows = lines.map((l, i) => `<text x="44" y="${top + i * lead}">${escape(l)}</text>`).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" width="640" height="${height}" viewBox="0 0 640 ${height}" role="img" aria-label="${escape(`Ahtasham Farooq. ${text} ${by}`)}">
<rect x="1" y="1" width="638" height="${height - 2}" rx="12" fill="#0d1117" stroke="#3d444d" stroke-width="1.5"/>
<g transform="translate(38 28) scale(.9)">
<path fill="#fff" d="${signature.name}"/>
<path fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" d="${signature.line}"/>
</g>
<g fill="#fff" font-size="${size}" font-family="Georgia,'Times New Roman',serif">${rows}</g>
<text x="44" y="${byline}" fill="#b1bac4" font-size="21" font-family="Georgia,'Times New Roman',serif">${escape(by)}</text>
</svg>`;
}

module.exports = (req, res) => {
  res.setHeader("Content-Type", "image/svg+xml; charset=utf-8");
  res.setHeader("Cache-Control", "public, max-age=300, s-maxage=300");
  res.end(render(Date.now()));
};
module.exports.render = render;
