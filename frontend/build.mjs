import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const root = __dirname;
const dist = path.join(root, "dist");

const excluded = new Set([
  "node_modules",
  "dist",
  ".git",
  "playwright-report",
  "test-results",
  "e2e",
  "playwright.config.mjs",
  "package.json",
  "package-lock.json",
  "README.md",
  "test_runner.mjs",
  "build.mjs",
]);

function copyRecursive(source, destination) {
  const stat = fs.statSync(source);

  if (stat.isDirectory()) {
    fs.mkdirSync(destination, { recursive: true });

    for (const entry of fs.readdirSync(source)) {
      copyRecursive(
        path.join(source, entry),
        path.join(destination, entry)
      );
    }

    return;
  }

  fs.mkdirSync(path.dirname(destination), { recursive: true });
  fs.copyFileSync(source, destination);
}

if (fs.existsSync(dist)) {
  fs.rmSync(dist, { recursive: true, force: true });
}

fs.mkdirSync(dist, { recursive: true });

for (const entry of fs.readdirSync(root)) {
  if (excluded.has(entry)) continue;

  copyRecursive(
    path.join(root, entry),
    path.join(dist, entry)
  );
}

console.log("========================================");
console.log("Arya University Frontend Build");
console.log("========================================");
console.log(`Output: ${dist}`);
console.log("Status: SUCCESS");
console.log("========================================");