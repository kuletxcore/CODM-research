# Prepwork

What the analysis environment needs before the first pass, and what was checked on **2026-11-23** in a Claude Code cloud container (Ubuntu 24.04, 4 CPUs, 15 GB RAM, ~60 GB free disk). Cloud containers are ephemeral: anything installed there is gone when the session is reclaimed, so each session re-runs the setup below.

## 1. Checklist

| Item | Needed for | Status on 2026-11-23 |
| --- | --- | --- |
| Node.js ≥ 22 | REA | ✅ 22.23.5 |
| REA `rea-agents@6.10.1` | MCP bridge for agents | ✅ installed with `setup --yes --client claude_code`; MCP handshake OK, 263 tools (Evidence E-0001) |
| REA skill `reverse-engineer-anything` | Agent workflow instructions | ✅ installed to `~/.claude/skills/` |
| Project `.mcp.json` | REA for any project-aware MCP client | ✅ committed, pinned to 6.10.1 |
| Java (JDK 17+) | JADX, apktool, Ghidra | ✅ OpenJDK 21 (`JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64`) |
| procps `ps` | REA process checks on Linux | ✅ |
| Python 3 + pip | UnityPy, helper scripts | ✅ PyPI reachable; `UnityPy` 1.25.4 wheel downloads |
| git-lfs | Large self-made captures | ✅ 3.4.1 |
| JADX provider (`REA_JADX_MCP_JAR`) | Java/Kotlin layer of the APK | ❌ not installed: see §2 |
| Ghidra ≥ 12.2 (`GHIDRA_INSTALL_DIR`) | `libil2cpp.so` / `libunity.so` | ❌ not installed: see §2 |
| The APK (1.0.60) | Everything | ✅ A-1 from APKMirror, verified with `scripts/fetch_apk.sh`: see §3 |
| In-game resource packs | Shaders/LUTs, if not in the APK | ❓ the bundle ships 5 asset packs; whether the filter shaders are in them or downloaded later is T-4 |

## 2. Analysis engines: GitHub release downloads are blocked in the cloud container

In this container, `github.com` serves git clones of public repositories but returns 403 for release assets, which is where both engines are published. Package registries (Maven Central, Gradle, PyPI, npm, NuGet, Google's Android repo) are reachable.

**JADX provider.** REA wants `jadx-headless-mcp` **0.7.1**, the release JAR `jadx-headless-mcp-0.7.1-all.jar` with SHA-256 `6e5eacf500b64292bfb73c49797c1958f6ee44646e43e868039ae7feb573ff75`, exported as `REA_JADX_MCP_JAR=/absolute/path/to/jar`. Options, in order of preference:

1. Run the analysis on your own computer (Claude Code desktop/CLI, or Remote Control from a cloud session) where GitHub downloads work, and download the JAR there.
2. Allow GitHub release asset hosts in the cloud environment's network settings, then download and check the hash.
3. Build from source (`git clone --branch v0.7.1 https://github.com/1013503897/jadx-headless-mcp`, then the Gradle task in `build.gradle.kts` that produces the `-all` JAR): Gradle and Maven are reachable. A local build will very likely **not** match REA's pinned hash, so REA may refuse it. Check `rea doctor` before relying on this.

**Ghidra ≥ 12.2.** Same constraint. Download the release zip where GitHub works, extract it, and set `GHIDRA_INSTALL_DIR`. Ghidra is needed only if the filter logic turns out to live in native code (`libil2cpp.so`, `libunity.so`), which is likely for a Unity IL2CPP title (H-9).

**Not needed:** IDA, Hopper, JEB, Kuna. Use them only with your own licence.

After installing, check with:

```bash
npx -y rea-agents@6.10.1 doctor
```

The `ghidra` and `jadx` checks should pass. Hopper, IDA and Kuna will still fail, and that's expected.

## 3. Getting the APK (task T-3, done 2026-11-23)

Get the files from their **public source pages**, in this order of priority. The repo never hosts or links a copy of the game itself.

1. **A-1, global build (primary target):** Call of Duty: Mobile 1.0.60, `com.activision.callofduty.shooter`, from the [APKMirror release page](https://www.apkmirror.com/apk/activision-publishing-inc/call-of-duty-legends-of-war/call-of-duty-mobile-1-0-60-release/call-of-duty-mobile-1-0-60-android-apk-download/). Pick the bundle variant "arm64-v8a + arm-v7a" (`.apkm`, versionCode 17120).
2. **A-2, Garena SEA build (secondary, for comparison only):** `com.garena.game.codm` 1.6.59 `.xapk`, from [APKPure](https://apkpure.com/search?q=com.garena.game.codm). Use it only to check whether a finding from A-1 also holds there, never instead of A-1.

Both sites show a Cloudflare challenge to cloud containers, so download in a normal browser, or get a copy from the owner. Then verify and place it:

```bash
scripts/fetch_apk.sh ~/Downloads/com.activision.callofduty.shooter_1.0.60-17120_*.apkm   # a local file
scripts/fetch_apk.sh '<URL>'                                                              # or a URL the owner gave you
```

The script copies or downloads into `workspace/apk/` (git-ignored) and refuses the file unless its SHA-256 is `639d19284f86ff282e82cd6e06edbeed5418043393ff9d0ccbc28867ebce92f9` (A-1). Then extract the splits:

```bash
unzip -o -d workspace/apk/splits workspace/apk/*.apkm
```

Any copy is fine if the hash matches. Never commit the full bundle or a link to a copy of it (link the public source pages above instead), attach it to a release, or upload it anywhere yourself. The only committed game files are A-1's two code splits and its Main, Patch1 and Config asset packs (about 1.6 GB more), chunked under `apk/A-1/` for agents in sandboxes, and only because the repo is private: it's a copyrighted ~2 GB binary, and redistribution is out of scope (AGENTS.md rule 2).

The bundle is an APKMirror `.apkm` (zip of split APKs, versionCode 17120): `base.apk`, `split_config.arm64_v8a.apk` and `split_config.armeabi_v7a.apk`, plus Play Asset Delivery packs `split_AssetPackMain.apk`, `split_AssetPackPatch1.apk`, `split_AssetPackConfig.apk`, `split_AssetPackAudioLQ.apk` and `split_AssetPackVideo.apk`. Per-split hashes are A-1.1 to A-1.8. Use the arm64 split for native analysis.

### Resource packs

CODM downloads most of its content after install. If the filter's shaders or LUTs are not in the APK (T-4), they will be in the game's downloaded resources on a device (under `Android/data/com.activision.callofduty.shooter/`). Copying those off a phone you own is a separate, manual step for the owner. Note what was copied and from which device/version in the artifact register.

## 4. What setup changed in this container (for reference)

- `/root/.claude.json`: added the `rea` MCP server (backup at `/root/.claude.json.rea.backup`). The command points to a temporary npx cache path, so prefer the committed `.mcp.json`.
- `/root/.claude/skills/reverse-engineer-anything/`: REA's skill.

## 5. Agent sandboxes without file-host egress (Arena, verified 2026-11-23)

An Arena-style agent sandbox is not the container described above: it has no root, no JDK, and an egress allowlist. What was measured (Evidence E-0005 to E-0007):

| Need | Status in an agent sandbox | Workaround |
| --- | --- | --- |
| REA 6.10.1 | ✅ once Node ≥ 22.23.4 is on `PATH` (the image ships 22.22.3, which REA refuses) | `npm install node-linux-x64@22.23.4` into `workspace/tools/node` and prepend its `bin/`; `nodejs.org` need not be reachable (E-0005) |
| Java | ❌ no `java` on the image | `pip download jdk4py` (a wheel with a JDK) if a JAR ever needs running |
| JADX 0.7.1 / Ghidra ≥ 12.2 | ❌ Maven Central, Gradle, `dl.google.com`, and GitHub **release assets** (`objects.githubusercontent.com`) are all unreachable; npm JADX wrappers do not carry the pinned `-all.jar` | run runbook steps 2 and 5 on a desktop, or give REA a JAR you obtained elsewhere (E-0007) |
| Python analysis stack | ✅ `pip install lief androguard UnityPy` (1.0.0, 4.1.4, 1.25.4) from PyPI | covers runbook steps 1, 3 and 6 at name/metadata level |
| A-1's bytes | ❌ from file hosts: no route to APKMirror, APKPure, filebin, Drive or Google storage; the Drive connector base64s a download into the model's context with a 100 MB cap | ✅ via the repo: `scripts/assemble_apk.sh` rebuilds them from the chunks in `apk/A-1/` (private repo; plain git, no LFS, so a normal clone works). Code-level work needs only these two (E-0008): `base.apk` (A-1.1, 89 MB) + `split_config.arm64_v8a.apk` (A-1.2, 120 MB) cover all code-level work; check each against its hash in Evidence.md. The asset packs are needed only for T-4's shader question (T-10) |

Notes for the next agent:

- `scripts/inventory_bundle.py` is the T-4 instrument. `--selftest` builds a synthetic bundle and checks its own output; `--extract-to workspace/apk/splits` writes the splits out. `--strings` (keyword scan of `global-metadata.dat`) and `--unitypy` (asset bundles) are first-pass analysis. For the owner's Claude Code session they refuse to run before 2026-11-26 06:00 Asia/Manila (AGENTS.md rule 6); every other agent may run them now with `--allow-early`. `--unitypy` finds nothing in A-1's packs, which are custom `.pak` archives (E-0009). It writes names, sizes and hashes only, so its report can be quoted in Evidence.md.
- `rea setup` (the skill install) is only needed for Claude Code; `rea doctor` reports `skill: missing` here and that is expected. Use the committed `.mcp.json` for MCP clients.
- Cloud sandboxes are ephemeral, and a session's saved workspace has a size cap, so treat `workspace/apk/` as scratch and never put a multi-GB file there expecting it to survive.
