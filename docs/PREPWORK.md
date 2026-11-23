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
| The APK (1.0.60) | Everything | ❌ not obtained: see §3 |
| In-game resource packs | Shaders/LUTs, if not in the APK | ❓ unknown until T-4 |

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

## 3. Getting the APK (task T-3, blocked)

The release page and the direct download link (`…/download/?key=…`) both return a Cloudflare "Just a moment…" challenge (HTTP 403) to the cloud container. The project does not try to get around bot protection. Ways forward:

- **Download it yourself** in a normal browser, then either:
  - put it in a folder on your computer that a Claude session can use through Remote Control (Claude desktop app → Settings → Claude Code → Remote Control), or
  - upload it somewhere the container can fetch with a plain HTTPS GET (a private cloud-storage link). Don't commit it to this repo: it's a copyrighted ~GB-sized binary, and Git LFS is not for that.
- **Have another agent do the download** on a machine with a real browser, then hand over the file the same way.

Once you have the file:

```bash
mkdir -p workspace/apk && mv ~/Downloads/<file> workspace/apk/
sha256sum workspace/apk/*
```

Then add the hash to the artifact register (A-1) in Evidence.md. APKMirror may serve 1.0.60 as a bundle (`.apkm`, a zip of split APKs) rather than a single APK. If so, note which splits exist (base, `config.arm64_v8a`, density/language splits).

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
| A-1's bytes | ❌ no route to APKMirror, APKPure, filebin, Drive or Google storage; the Drive connector base64s a download into the model's context with a 100 MB cap | upload the file into `workspace/apk/`, or run `scripts/inventory_bundle.py` where the file already is and bring back its report (E-0006, T-10) |

Notes for the next agent:

- `scripts/inventory_bundle.py` is the T-4 instrument. `--selftest` builds a synthetic bundle and checks its own output, so it can be trusted before a real file exists; `--strings` adds a keyword scan of `global-metadata.dat` and `--unitypy` reads asset bundles for shader/material names. It writes names, sizes and hashes only, so its report can be quoted in Evidence.md.
- `rea setup` (the skill install) is only needed for Claude Code; `rea doctor` reports `skill: missing` here and that is expected. Use the committed `.mcp.json` for MCP clients.
- Cloud sandboxes are ephemeral, and a session's saved workspace has a size cap, so treat `workspace/apk/` as scratch and never put a multi-GB file there expecting it to survive.
