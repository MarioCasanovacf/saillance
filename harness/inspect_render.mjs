// Render inventory for a delivered study. Runner-provided dependency, never part of the
// validation path: it needs `playwright` resolvable from the invoking directory plus an
// installed Chrome or Chromium. The Python suite stays hermetic and reads the frozen
// inventories this tool writes.
//
//   node harness/inspect_render.mjs harness/specimens/<file>.html [--viewport 1440] > out.ndjson
//
// It emits one NDJSON record per view: the viewBox, every data mark by name and measured
// geometry, and every text node with its effective on-screen size. It renders no judgment.
// `render_check.py` reads this inventory and checks it against the declared signatures,
// which is the only direction that proves anything: a signature is a claim about a render,
// and only the render can answer it.

import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";

const args = process.argv.slice(2);
const file = args.find((a) => !a.startsWith("--"));
if (!file) {
  console.error("usage: node harness/inspect_render.mjs <specimen.html> [--viewport 1440]");
  process.exit(2);
}
const viewportIndex = args.indexOf("--viewport");
const viewport = viewportIndex === -1 ? 1440 : Number(args[viewportIndex + 1]);

const browser = await chromium.launch({ channel: "chrome" });
const page = await browser.newPage({ viewport: { width: viewport, height: 1000 } });
await page.goto(pathToFileURL(resolve(file)).href, { waitUntil: "load" });

const inventory = await page.evaluate(() => {
  const round = (n) => Math.round(n * 100) / 100;
  const views = [];
  for (const section of document.querySelectorAll("[data-alt]")) {
    const svg = section.querySelector("svg");
    if (!svg) continue;
    const box = svg.viewBox.baseVal;
    const onScreen = svg.getBoundingClientRect();
    const scale = box.width ? onScreen.width / box.width : 0;
    const marks = [...svg.querySelectorAll("[data-mark]")].map((node) => {
      const bounds = node.getBBox();
      return {
        name: node.getAttribute("data-mark"),
        tag: node.tagName,
        x: round(bounds.x),
        y: round(bounds.y),
        width: round(bounds.width),
        height: round(bounds.height),
      };
    });
    const texts = [...svg.querySelectorAll("text")].map((node) => {
      const bounds = node.getBoundingClientRect();
      const declared = parseFloat(getComputedStyle(node).fontSize);
      return {
        text: node.textContent,
        font_units: round(declared),
        font_px: round(declared * scale),
        left: round(bounds.left),
        top: round(bounds.top),
        width: round(bounds.width),
        height: round(bounds.height),
      };
    });
    views.push({
      record: "view",
      alternative_id: section.getAttribute("data-alt"),
      view_box: { x: box.x, y: box.y, width: box.width, height: box.height },
      rendered_width: round(onScreen.width),
      scale: round(scale * 1000) / 1000,
      marks,
      texts,
    });
  }
  return views;
});

const requests = [];
page.on("request", (request) => requests.push(request.url()));

process.stdout.write(
  JSON.stringify({
    record: "specimen",
    file,
    viewport,
    views: inventory.length,
    marks: inventory.reduce((total, view) => total + view.marks.length, 0),
  }) + "\n",
);
for (const view of inventory) process.stdout.write(JSON.stringify(view) + "\n");

await browser.close();
