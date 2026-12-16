// Elevação 16/12/2026 — axe-core real sobre docs/index.html (jsdom) +
// prova executável de que esc() neutraliza payload XSS.
// Ferramentas pinadas instaladas pelo job `axe` do CI em tools-axe/:
//   npm ci --prefix tools-axe (axe-core 4.14.1 + jsdom 27.4.0 pinados no lockfile)
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";

const require = createRequire(join(process.cwd(), "tools-axe", "package.json"));
const { JSDOM } = require("jsdom");
const axe = require("axe-core");

const html = readFileSync("docs/index.html", "utf8");
const dom = new JSDOM(html, { url: "https://exemplo.local/" });
const resultado = await axe.run(dom.window.document.documentElement, {
  // jsdom não calcula layout/contraste; contraste é conferido no
  // navegador real do job console (A39) e na revisão visual.
  rules: { "color-contrast": { enabled: false } },
});
const graves = resultado.violations.filter((v) => ["critical", "serious"].includes(v.impact));
if (graves.length) {
  console.error("axe: violações critical/serious:", graves.map((v) => v.id).join(", "));
  process.exit(1);
}
console.log("axe: 0 violações critical/serious;", resultado.violations.length, "menores registradas");

// esc() executado de verdade contra payload
const appJs = readFileSync("docs/app.js", "utf8");
const inicio = appJs.indexOf("function esc(");
if (inicio < 0) { console.error("esc() não encontrado"); process.exit(1); }
let profundidade = 0, fim = -1;
for (let i = appJs.indexOf("{", inicio); i < appJs.length; i++) {
  if (appJs[i] === "{") profundidade++;
  if (appJs[i] === "}" && --profundidade === 0) { fim = i + 1; break; }
}
const esc = new Function(appJs.slice(inicio, fim) + "; return esc;")();
const payload = '<img src=x onerror="alert(1)">';
const escapado = esc(payload);
if (escapado.includes("<img") || !escapado.includes("&lt;img")) {
  console.error("esc() não neutralizou payload:", escapado);
  process.exit(1);
}
console.log("esc(): payload neutralizado ->", escapado);
