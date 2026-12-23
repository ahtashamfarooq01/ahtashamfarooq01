// Returns today's quote as a small SVG. The day changes at midnight in Pakistan.
const quotes = require("../quotes.json");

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

function render(now, dark) {
  const { text, by } = quotes[Math.floor((now + PAKISTAN) / DAY) % quotes.length];
  const [ink, bar] = dark ? ["#9198a1", "#3d444d"] : ["#59636e", "#d1d9e0"];
  const lines = [...wrap(text, 42), by];
  const height = lines.length * 24 + 4;
  const rows = lines.map((l, i) => `<text x="20" y="${i * 24 + 19}">${escape(l)}</text>`).join("");
  return (
    `<svg xmlns="http://www.w3.org/2000/svg" width="400" height="${height}" viewBox="0 0 400 ${height}" role="img" ` +
    `aria-label="${escape(`${text} ${by}`)}"><rect width="4" height="${height}" fill="${bar}"/>` +
    `<g fill="${ink}" font-size="16" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif">${rows}</g></svg>`
  );
}

module.exports = (req, res) => {
  const dark = new URL(req.url, "http://localhost").searchParams.get("theme") === "dark";
  res.setHeader("Content-Type", "image/svg+xml; charset=utf-8");
  res.setHeader("Cache-Control", "public, max-age=300, s-maxage=300");
  res.end(render(Date.now(), dark));
};
module.exports.render = render;
