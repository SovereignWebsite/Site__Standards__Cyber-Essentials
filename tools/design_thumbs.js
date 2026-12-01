// design_thumbs.js: screenshot the first phone screen of each home design for the "Choose a design" panel.
// Usage: serve site/ (python3 -m http.server 8765 -d site), then
//   node tools/design_thumbs.js [base-url]        (default http://localhost:8765)
// Writes site/assets/designs/d1.webp .. d5.webp (390 x 844; design 1 in the dark scheme, as it is
// designed dark first, the others light), converting with ffmpeg;
// keeps a .png beside it if ffmpeg is missing. Run it whenever a design's look changes.
const { chromium } = require("playwright");
const { execFileSync } = require("child_process");
const fs = require("fs");
const path = require("path");

const base = process.argv[2] || "http://localhost:8765";
const out = path.join(__dirname, "..", "site", "assets", "designs");

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  for (let n = 1; n <= 5; n++) {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, colorScheme: n === 1 ? "dark" : "light" });
    const page = await ctx.newPage();
    await page.goto(`${base}/designs/${n}/`, { waitUntil: "networkidle" });
    await page.waitForTimeout(600);
    const png = path.join(out, `d${n}.png`);
    await page.screenshot({ path: png });
    await ctx.close();
    try {
      execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", png, "-quality", "80", path.join(out, `d${n}.webp`)]);
      fs.unlinkSync(png);
      console.log(`d${n}.webp`);
    } catch (e) {
      console.log(`d${n}.png (ffmpeg not available, kept PNG)`);
    }
  }
  await browser.close();
})();
