#!/usr/bin/env node
// Guard in front of DietCode hooks (AGENTS.md DietCode row): only text may go to ScaleDown,
// never raw game bytes. Usage: guard.mjs <hook-name>. On any doubt, pass through untouched ("{}").
import { spawnSync } from "child_process";
import { readFileSync } from "fs";
const ROOT = new URL("../..", import.meta.url).pathname.replace(/\/$/, "");
const hook = process.argv[2];
const input = readFileSync(0, "utf8");
const pass = () => { process.stdout.write("{}"); process.exit(0); };
let key;
try { key = readFileSync(`${ROOT}/workspace/tools/sdcli/.sdkey`, "utf8").trim(); } catch { pass(); }
if (!key) pass();
if (hook === "post-tool-use") {
  let j; try { j = JSON.parse(input); } catch { pass(); }
  const ti = JSON.stringify(j.tool_input ?? "");
  // Paths and commands that touch raw game files or byte dumps.
  if (/(^|[\/"'\s])apk\/|workspace\/apk|\.so\b|\.pak\b|\.apk\b|\.obb\b|evidence\/media|global-metadata|\.sdkey|\b(xxd|hexdump|od|strings|base64)\b/i.test(ti)) pass();
  const r = j.tool_response;
  const t = typeof r === "string" ? r : (r && (r.output ?? r.content ?? r.text ?? r.stdout)) ?? "";
  const s = typeof t === "string" ? t : JSON.stringify(t);
  if (!s) pass();
  const np = (s.match(/[^\x09\x0a\x0d\x20-\x7e -￿]/g) || []).length / s.length;
  const hexRun = /(?:[0-9a-f]{2}[\s:]){48,}/i.test(s) || /[0-9a-f]{96,}/i.test(s) || /[A-Za-z0-9+\/]{200,}={0,2}/.test(s);
  if (np > 0.02 || hexRun) pass();
}
const res = spawnSync("node", [`${ROOT}/workspace/tools/dietcode/dist/hooks/${hook}.js`], {
  input, encoding: "utf8", timeout: 60000,
  env: { ...process.env, SCALEDOWN_API_KEY: key, SCALEDOWN_BASE_URL: "https://api.scaledown.ai" },
});
if (res.status !== 0 || !res.stdout) pass();
process.stdout.write(res.stdout);
