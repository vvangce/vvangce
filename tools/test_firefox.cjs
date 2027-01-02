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

async function checkStackHover(page) {
  // The category image, note links and plain labels are siblings. Crossing
  // their boundaries must not change the paper elsewhere in the same row.
  const panel = page.locator("#zh .stack-panel").first();
  const image = panel.locator("img");
  const source = page.locator('#zh img[data-file$="/stack-source.svg"]');
  await Promise.all([image, source].map(el => el.evaluate(img => img.decode())));
  for (const target of [image, source]) {
    const { x, y } = await target.boundingBox();
    const clip = { x: Math.ceil(x) + 3, y: Math.ceil(y) + 3, width: 8, height: 8 };
    const paper = () => page.screenshot({ clip });
    await page.mouse.move(0, 0);
    const resting = await paper();
    await target.hover({ position: { x: 8, y: 8 } });
    assert((await paper()).equals(resting), "Hover changed the stack background");
    if (target === image) {
      await panel.locator("[data-reading]").first().hover();
      assert((await paper()).equals(resting), "A note highlighted the whole stack");
    }
  }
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
    const signature = page.locator("#zh .signature");
    for (const width of [1280, 390, 320]) {
      await page.setViewportSize({ width, height: 820 });
      await image.evaluate(i => i.decode());
      if (width === 1280) await checkStackHover(page);
      const [early, final] = await Promise.all([signature.boundingBox(), image.boundingBox()]);
      for (const key of ["x", "y", "width", "height"]) {
        assert(Math.abs(early[key] - final[key]) < 0.1, "Title moved at " + width + "px");
      }
      results.push(...await inkBounds(image, width < 600));
    }
    // The placeholder is a valid image too. Check the actual file after scrolling.
    const calendar = page.locator('#zh img[data-file$="/contributions.svg"]');
    await calendar.scrollIntoViewIfNeeded();
    await page.waitForFunction(img => img.currentSrc === img.src && img.complete && img.naturalWidth > 0,
      await calendar.elementHandle());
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
      const part = ["1280px", "390px", "320px"][i >> 2] + (i & 2 ? " book" : " title");
      assert(Math.abs(value - base[i]) < .018,
        scale + "x " + part + (i % 2 ? " height " : " width ") + value + " vs 1x " + base[i]);
    });
    console.log("Firefox " + scale + "x matches 1x on desktop and mobile");
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
