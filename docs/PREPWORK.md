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
