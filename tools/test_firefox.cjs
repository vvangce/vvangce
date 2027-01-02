// Optional visual regression test. Requires Playwright and its Firefox build.
const assert = require("node:assert/strict");
const { resolve } = require("node:path");
const { pathToFileURL } = require("node:url");
const { firefox } = require("playwright");

async function inkBounds(image, compact) {
  // Measure the painted paths, not the CSS box. A distorted SVG can still
  // report exactly the intended layout width and height.
  const png = await image.screenshot({ scale: "device" });
  return image.page().evaluate(async ({ src, compact }) => {
    const photo = new Image();
    photo.src = src;
    await photo.decode();
    const canvas = document.createElement("canvas");
    const w = canvas.width = photo.width, h = canvas.height = photo.height;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(photo, 0, 0);
    const rgba = ctx.getImageData(0, 0, w, h).data;
    const boxes = [[w, h, -1, -1], [w, h, -1, -1]];
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const k = 4 * (y * w + x);
        if (rgba[k + 3] < 128 || rgba[k + 1] > 150) continue;
        const book = compact ? y >= h * .4 : x >= w * .58;
        const b = boxes[Number(book)];
        b[0] = Math.min(b[0], x);
        b[1] = Math.min(b[1], y);
        b[2] = Math.max(b[2], x);
        b[3] = Math.max(b[3], y);
      }
    }
    return boxes.map(([x, y, r, b]) => [(r - x + 1) / w, (b - y + 1) / h]);
  }, { src: "data:image/png;base64," + png.toString("base64"), compact });
}

async function measure(scale) {
  // deviceScaleFactor alone does not exercise Gecko's SVG image viewport.
  const browser = await firefox.launch({
    firefoxUserPrefs: { "layout.css.devPixelsPerPx": String(scale) }
  });
  try {
    const page = await browser.newPage({ deviceScaleFactor: scale });
    await page.goto(pathToFileURL(resolve(__dirname, "../index.html")).href + "#zh");
    const results = [];
    const image = page.locator('#zh img[data-file$="/hello.svg"]');
    for (const width of [1280, 390]) {
      await page.setViewportSize({ width, height: 820 });
      await image.evaluate(i => i.decode());
      results.push(...await inkBounds(image, width < 600));
    }
    return results.flat();
  } finally {
    await browser.close();
  }
}

(async () => {
  const base = await measure(1);
  assert(base.every(n => n > .1 && n < .99), "Missing title or illustration");
  for (const scale of [2, 1.5]) {
    const result = await measure(scale);
    result.forEach((value, i) => {
      const part = ["desktop title", "desktop book", "mobile title", "mobile book"][i >> 1];
      assert(Math.abs(value - base[i]) < .018,
        scale + "x " + part + (i % 2 ? " height " : " width ") + value + " vs 1x " + base[i]);
    });
    console.log("Firefox " + scale + "x matches 1x on desktop and mobile");
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
