#!/usr/bin/env python3
"""Print the named colour-math windows used in the colour-key checks (local inspection only).

Run scripts/assemble_apk.sh or scripts/assemble_apk_a2.sh without --packs first.
Requires Capstone. No entry-point discovery, arbitrary-address option, client execution
or file output. Keep the disassembly in workspace/ if redirecting it.
"""
import argparse
import hashlib
import struct
import zipfile
from pathlib import Path

from bcgs_ctor_temperature import A1_RUNTIME_PAGE, A1_PAGE_ROTATION, A2_VA_DELTA, XOR_KEY_A1, read_runtime

ROOT = Path(__file__).resolve().parents[1] / 'workspace' / 'apk'
MEMBER = 'lib/arm64-v8a/libunity.so'
# Pin the member, not just its name. Use the repo’s existing colour-method reader.
BUILDS = {
    'A-1': ('splits/split_config.arm64_v8a.apk', '7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9'),
    'A-2': ('a2/config.arm64_v8a.apk', '4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111'),
}
WINDOWS = {
    'A-1': {
        'band-rgb': [(0x9983734, 0x9983794)],
        'wheel': [(0xBBB0648, 0xBBB069C), (0xAA466F8, 0xAA46930)],
        'fold': [(0x9982F88, 0x9982FC8), (0x9983774, 0x9983794), (0x998338C, 0x9983394),
                 (0x99833FC, 0x998348C)],
        'range': [(0x9982FC8, 0x9983000), (0x9983000, 0x9983014), (0x9983094, 0x99830AC), (0x99830BC, 0x99830D4),
                  (0x99830F4, 0x9983110), (0x9983224, 0x9983274)],
        'save': [(0xBBB0244, 0xBBB0264), (0xAA46548, 0xAA46688),
                 (0xBBB02EC, 0xBBB0314), (0xBBB0368, 0xBBB0390)],
    },
    'A-2': {
        'band-rgb': [(0x52DBD94, 0x52DBDC8), (0x9BCBA10, 0x9BCBA64)],
        'wheel': [(0x52DC424, 0x52DC638)],
        'fold': [(0x9BCB0EC, 0x9BCB160), (0x9BCB3C0, 0x9BCB3E8),
                 (0x9BCB600, 0x9BCB608), (0x9BCB700, 0x9BCB778)],
        'range': [(0x9BCB160, 0x9BCB224)],
    },
}
# The named .rodata VAs equal the file offsets in both registered members (unlike A-2 il2cpp).
LUMA_WORD_OFFSETS = {'A-1': (0x3BD828, 0x3BE64C, 0x3BE360),
                     'A-2': (0x6A9AF8, 0x6AAE98, 0x6AAA68)}


def window(blob, build, start, end):
    if build == 'A-2':  # all selected A-2 windows are plain
        return blob[start - A2_VA_DELTA:end - A2_VA_DELTA]
    # E-0282's placement applies to the ConstrainKeys head only. The named
    # range that straddles its page boundary is split there in WINDOWS.
    shift = A1_PAGE_ROTATION if (start & ~0xfff) == A1_RUNTIME_PAGE else 0
    return read_runtime(blob, start, end - start, XOR_KEY_A1, shift=shift)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('build', choices=BUILDS)
    ap.add_argument('topic', choices=WINDOWS['A-1'])
    args = ap.parse_args()
    spans = WINDOWS[args.build].get(args.topic)
    if not spans:
        ap.error('save is an A-1-only question')
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    path, expected = BUILDS[args.build]
    with zipfile.ZipFile(ROOT / path) as split:
        blob = split.read(MEMBER)
    if hashlib.sha256(blob).hexdigest() != expected:
        raise SystemExit('libunity member hash does not match the registered build')
    if args.topic == 'band-rgb':
        words = tuple(struct.unpack_from('<I', blob, i)[0] for i in LUMA_WORD_OFFSETS[args.build])
        print('Rec.601 R/G/B words:', *(f'{w:#010x}' for w in words))
        if words != (0x3e991687, 0x3f1645a2, 0x3de978d5):
            raise SystemExit('unexpected colour luma coefficients')
    cs = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    for start, end in spans:
        insns = list(cs.disasm_lite(window(blob, args.build, start, end), start))
        if len(insns) * 4 != end - start:
            raise SystemExit(f'incomplete disassembly at {start:#x}..{end:#x}')
        print(f'\n{args.build} {args.topic} [{start:#x}, {end:#x})')
        for pc, _, op, args_text in insns:
            print(f'  {pc:08x}  {op:8} {args_text}')


if __name__ == '__main__':
    main()
