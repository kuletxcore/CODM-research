#!/usr/bin/env bash
# Build a SMOL-V -> SPIR-V batch decoder into workspace/tools/smolv/ (E-0500).
#
# SMOL-V is Unity's open-source SPIR-V compressor (Aras Pranckevicius, MIT or public domain,
# https://github.com/aras-p/smol-v). It is a format library in the same class as Capstone,
# zstandard and lz4; it is not one of AGENTS.md's ooz-lineage exceptions. Unity stores each
# Vulkan shader stage as a SMOL-V blob. Pinned source, checked before building:
#   commit 6303e979b59153ee7007fd14e06d3fed8687b64c, codeload tarball SHA-256 below.
# Needs: curl, tar, g++. Output: workspace/tools/smolv/smolv_decode (git-ignored).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
D="$ROOT/workspace/tools/smolv"
COMMIT=6303e979b59153ee7007fd14e06d3fed8687b64c
SHA=7cbd6173a36efe7f6487662dd58dbf2db9b4d7e684f1ed04227ab5cd20dbd656
mkdir -p "$D"
cd "$D"
curl -fsSL "https://codeload.github.com/aras-p/smol-v/tar.gz/$COMMIT" -o smolv.tar.gz
printf '%s  %s\n' "$SHA" smolv.tar.gz | sha256sum -c --strict -
tar xzf smolv.tar.gz
cat > decode_main.cpp <<'EOF'
// Batch SMOL-V -> SPIR-V: input and output are streams of (u32 length, bytes); length 0 = failed.
#include "smolv.h"
#include <cstdio>
#include <cstdint>
#include <vector>
int main(int argc, char** argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s in.bin out.bin\n", argv[0]); return 2; }
    FILE* fi = fopen(argv[1], "rb"); FILE* fo = fopen(argv[2], "wb");
    if (!fi || !fo) return 2;
    uint32_t n; int ok = 0, bad = 0;
    while (fread(&n, 4, 1, fi) == 1) {
        std::vector<uint8_t> in(n);
        if (fread(in.data(), 1, n, fi) != n) return 3;
        size_t outSize = smolv::GetDecodedBufferSize(in.data(), n);
        std::vector<uint8_t> out(outSize);
        uint32_t len = 0;
        if (outSize && smolv::Decode(in.data(), n, out.data(), outSize)) { len = (uint32_t)outSize; ok++; }
        else bad++;
        fwrite(&len, 4, 1, fo); if (len) fwrite(out.data(), 1, len, fo);
    }
    fclose(fo); fprintf(stderr, "decoded %d, failed %d\n", ok, bad); return bad ? 1 : 0;
}
EOF
S="smol-v-$COMMIT/source"
g++ -O2 -std=c++11 -I"$S" decode_main.cpp "$S/smolv.cpp" -o smolv_decode
echo "built $D/smolv_decode"
