#!/usr/bin/env python3
"""T-72 audit: which field strings do the reference parsers accept that the game rejects?

Answers issue #185. No game files are read, and no game code is executed; the game's grammar is
embedded here from Evidence.md (E-0149, E-0151) plus the 2026-11-26 re-read of A-1.2 recorded as
E-0328 (loop), E-0329 (overflow bounds), E-0330 (whitespace) and E-0331 (digits):

  Split on '_' and require exactly 22 parts. A part is a UTF-16 code-unit field:
    1. skip leading game-whitespace (unconditional IsWhiteSpace loop, VA 0xa93d040);
    2. optional single ASCII '+' (0x2b) or '-' (0x2d) -- the only two sign bytes, cmp at
       0xa93d07c/0xa93d084;
    3. at least one ASCII digit '0'-'9' (sub w10,w9,#0x3a / cmn w10,#0xa at 0xa93d0d8-0xa93d0e0),
       accumulated as acc = acc*10 + (c & 0x0f);
    4. every remaining code unit must be game-whitespace (ProcessTrailingWhitespace, style bit 1
       is what permits it, E-0151);
    5. the result must fit Int32: checked before each multiply against 0x0ccccccc/0x0ccccccd,
       with only acc == 214748364 and digit 8 accepted for the negative sign -- i.e. the exact
       range [-2147483648, 2147483647] (E-0329). Acc 214748364 & d == 8 & '+' overflows.

  game-whitespace (E-0330): {U+0009..U+000D} ∪ {U+0085} ∪ {code points whose single-code-unit
  Unicode category is Zs, Zl or Zp}, which is exactly what the compiled arms decide: ASCII 9..13
  unconditionally, else the runtime byte table < 0x0E (i.e. SpaceSeparator/LineSeparator/
  ParagraphSeparator), plus the second-chance arm for U+0085 and U+205F (the latter already Zs).
  U+FEFF (Cf) is NOT whitespace; U+001C..U+001F (Cc) are NOT whitespace; U+2028/U+2029 are.

  Note: the Int32 rail arms read from A-1 (acc == 0x0ccccccc boundary at 0xa93d0f8/0xa93d1e8;
  d == 8 rejects regardless of sign, d == 9 with a '-' sign survives and wraps in 32 bits) are
  recorded as a candidate defect in Evidence.md E-0329. The battery deliberately keeps the
  documented Int32 grammar [-2147483648, 2147483647]; it does NOT encode the candidate defect.

Parsers compared against that grammar:
  py-ref-a   scripts/grade_reference.py   parse_code        (T-59 executable reference)
  py-ref-b   scripts/bcgs_grade_model.py  parse             (T-42 float32 reference model)
  js-ref     tools/webapp/grade.mjs       parseCode         (T-59 web port, this repo)
  generator  the public CODM-share-code-generator's decode(), run from the local checkout passed
             with --generator (default: workspace/tools/generator). The local checkout's decode()
             is what the battery exercised; no comparison against the generator's main branch was
             performed in T-72.

Usage:
  python3 scripts/sharecode_parser_audit.py                 # matrix + divergence summary
  python3 scripts/sharecode_parser_audit.py --selftest      # grammar-checker self-check
  python3 scripts/sharecode_parser_audit.py --json OUT.json # dump the full matrix
  python3 scripts/sharecode_parser_audit.py --no-js         # Python-only (no node needed)
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import unicodedata
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRADE_REFERENCE = ROOT / 'scripts' / 'grade_reference.py'
BCGS_MODEL = ROOT / 'scripts' / 'bcgs_grade_model.py'
JS_REF = ROOT / 'tools' / 'webapp' / 'grade.mjs'
NODE_FALLBACK = ROOT / 'workspace' / 'tools' / 'node' / 'node_modules' / 'node-linux-x64' / 'bin' / 'node'

INT32_MIN, INT32_MAX = -2**31, 2**31 - 1
NEUTRAL = '0_1_30_300_1000_1500_' + '_'.join(['0_0_0_1000'] * 4)

# ---------------------------------------------------------------- the game's grammar (E-0328..E-0331)

def game_ws(c: str) -> bool:
    if c in '\t\n\v\f\r':
        return True
    if c == '\x85':  # NEL: category Cc in the bundled tables, rescued by the second-chance arm
        return True
    return unicodedata.category(c) in ('Zs', 'Zl', 'Zp')


def game_field_ok(field: str) -> bool:
    """One split-on-'_' part of a share code, under the grammar read from A-1 (E-0328..E-0331)."""
    i = 0
    n = len(field)
    while i < n and game_ws(field[i]):
        i += 1
    neg = False
    if i < n and field[i] in '+-':
        neg = field[i] == '-'
        i += 1
    start = i
    acc = 0
    while i < n and '0' <= field[i] <= '9':
        d = ord(field[i]) - ord('0')
        acc = acc * 10 + d
        i += 1
    if i == start:
        return False  # at least one ASCII digit required
    if acc > INT32_MAX + (1 if neg else 0):
        return False  # acc == 2147483648 only legal for the negative sign
    if neg:
        acc = -acc
    if acc < INT32_MIN:
        return False
    while i < n and game_ws(field[i]):
        i += 1
    return i == n


def game_ok(code: str) -> bool:
    parts = code.split('_')
    if len(parts) != 22:
        return False
    return all(game_field_ok(p) for p in parts)

# ---------------------------------------------------------------- the parsers under test

def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def py_ref_a_ok(code: str) -> bool:
    try:
        return isinstance(_load('grade_reference', GRADE_REFERENCE).parse_code(code), list)
    except Exception:
        return False


def py_ref_b_ok(code: str) -> bool:
    try:
        _load('bcgs_grade_model', BCGS_MODEL).parse(code)
        return True
    except BaseException:  # parse() raises SystemExit on rejection
        return False


def find_node() -> str | None:
    node = shutil.which('node')
    if node:
        return node
    if NODE_FALLBACK.exists():
        return str(NODE_FALLBACK)
    return None


JS_RUNNER = r"""
const cases = [];
let buf = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (c) => { buf += c; });
process.stdin.on('end', async () => {
  for (const line of buf.split('\n')) {
    if (!line.trim()) continue;
    const { i, code } = JSON.parse(line);
    let ok = false;
    try { ok = !!mod.parseCode(code); } catch { ok = false; }
    cases.push(JSON.stringify({ i, ok }));
  }
  process.stdout.write(cases.join('\n') + '\n');
});
"""

GEN_RUNNER = r"""
const { decode } = await import(GEN_PATH);
const cases = [];
let buf = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (c) => { buf += c; });
process.stdin.on('end', async () => {
  for (const line of buf.split('\n')) {
    if (!line.trim()) continue;
    const { i, code } = JSON.parse(line);
    cases.push(JSON.stringify({ i, ok: decode(code) !== null }));
  }
  process.stdout.write(cases.join('\n') + '\n');
});
"""


def run_js(node: str, runner: str, env_path: str, cases: list[str]) -> list[bool] | None:
    payload = '\n'.join(json.dumps({'i': i, 'code': c}) for i, c in enumerate(cases))
    flags = ['--input-type=module', '--experimental-strip-types', '--no-warnings'] if 'GEN_PATH' in runner else ['--input-type=module', '--no-warnings']
    runner = runner.replace('GEN_PATH', json.dumps(env_path))
    mod = f"const mod = await import({json.dumps(env_path)});\n" if 'GEN_PATH' not in runner else ''
    proc = subprocess.run([node, *flags, '-e', mod + runner], input=payload,
                          capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        print('js runner failed:', proc.stderr.strip()[:500], file=sys.stderr)
        return None
    out = [False] * len(cases)
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        out[rec['i']] = rec['ok']
    return out

# ---------------------------------------------------------------- the battery

def field_code(field: str, idx: int = 7):
    parts = NEUTRAL.split('_')
    parts[idx] = field
    return '_'.join(parts)


CASES: list[tuple[str, str]] = [
    # digits and signs in a mid-code field
    ('digit zero', '0'), ('digit nine', '9'), ('plain 1', '1'), ('double zero', '00'),
    ('leading zeros', '0002147483647'), ('max int32', '2147483647'),
    ('max int32 + 1', '2147483648'), ('max int32 + 2', '2147483649'),
    ('leading zeros of overflow', '0002147483648'), ('min int32', '-2147483648'),
    ('min int32 - 1', '-2147483649'), ('neg leading zeros of min', '-0002147483648'),
    ('plus max int32', '+2147483647'), ('plus max int32 + 1', '+2147483648'),
    ('plus zero', '+0'), ('minus zero', '-0'), ('plain 10', '10'),
    ('18 digits', '99999999999999999999'), ('int64 max', '9223372036854775807'),
    ('neg 18 digits', '-99999999999999999999'),
    # ASCII sign battery
    ('plus five', '+5'), ('minus five', '-5'), ('double plus', '++5'), ('double minus', '--5'),
    ('plus-minus', '+-5'), ('minus-plus', '-+5'),
    ('U+2212 minus', '\u22125'), ('U+2013 en dash', '\u20135'), ('U+FF0B fullwidth plus', '\uff0b5'),
    ('U+FF0D fullwidth minus', '\uff0d5'), ('U+2795 heavy plus', '\u2795'),
    # whitespace on both sides (Latin1 set)
    ('space right', '7 '), ('space left', ' 7'), ('space both', ' 7 '), ('many spaces', '   7   '),
    ('tab', '\t7'), ('LF', '\n7'), ('CR', '\r7'), ('VT', '\v7'), ('FF', '\f7'), ('CRLF pair', '\r\n7\r\n'),
    ('U+0085 NEL', '\x857'), ('U+00A0 NBSP', '\xa07'), ('U+00A0 both sides', '\xa0 7 \xa0'),
    ('U+001C FS', '\x1c7'), ('U+001D GS', '\x1d7'), ('U+001E RS', '\x1e7'), ('U+001F US', '\x1f7'),
    ('U+001C both sides', '\x1c7\x1d'), ('U+0085 wrapped', '\x857\x85'),
    # whitespace beyond Latin1 (Zs/Zl/Zp)
    ('U+1680 ogham space', '\u16807'), ('U+2000 en quad', '\u20007'), ('U+2007 figure space', '\u20077'),
    ('U+200A hair space', '\u200a7'), ('U+2028 line sep', '\u20287'), ('U+2029 para sep', '\u20297'),
    ('U+202F narrow nbsp', '\u202f7'), ('U+205F med math space', '\u205f7'), ('U+3000 ideographic', '\u30007'),
    # non-whitespace that looks like it
    ('U+200B zero width space', '\u200b7'), ('U+FEFF BOM/ZWNBSP', '\ufeff7'), ('U+FEFF both sides', '\ufeff7\ufeff'),
    ('U+202A bidi embed', '\u202a7'), ('U+202E bidi override', '\u202e7'), ('U+2060 word joiner', '\u20607'),
    ('U+00AD soft hyphen', '\xad7'), ('U+180E mongolian vowel', '\u180e7'), ('U+FFF9 interlinear', '\ufff97'),
    ('trailing U+FEFF', '7\ufeff'), ('leading U+FEFF', '\ufeff7'),
    # Unicode digits (Nd)
    ('Arabic-Indic 123', '\u0661\u0662\u0663'), ('Arabic-Indic 456', '\u0664\u0665\u0666'),
    ('Extended Arabic-Indic 123', '\u06f1\u06f2\u06f3'), ('Devanagari 123', '\u0967\u0968\u0969'),
    ('Bengali 123', '\u09e7\u09e8\u09e9'), ('Kannada 99', '\u0cef\u0cef'),
    ('fullwidth 123', '\uff11\uff12\uff13'), ('fullwidth 5', '\uff15'), ('fullwidth zero', '\uff10\uff10'),
    ('fullwidth int32 max', '\uff12\uff11\uff14\uff17\uff14\uff18\uff11\uff11\uff14\uff11'),
    ('astral double-struck zero', '\U0001d7d8'), ('plus fullwidth digits', '+\uff11\uff12\uff13'),
    ('minus fullwidth digits', '-\uff11\uff12\uff13'), ('mixed ascii + fullwidth', '1\uff12'),
    ('Arabic-Indic max int32', '\u0662\u0661\u0664\u0667\u0664\u0668\u0663\u0666\u0664\u0667'),
    ('Arabic-Indic overflow', '\u0662\u0661\u0664\u0667\u0664\u0668\u0663\u0666\u0664\u0668'),
    # underscores
    ('underscore inside', '1_0'), ('double underscore', '1__0'), ('trailing underscore', '1_'),
    ('leading underscore', '_1'), ('PEP 515 thousands', '1_000'), ('fullwidth digit + underscore', '\uff11_0'),
    # mixed sign/whitespace positions
    ('ws before sign', ' +5'), ('ws after sign', '+ 5'), ('ws around sign', ' + 5'), ('ws sign tab', '+\t5'),
    ('inner space', '1 2'), ('inner tab', '1\t2'),
    # formats the game rejects
    ('hex prefix', '0x10'), ('binary prefix', '0b101'), ('octal prefix', '0o17'),
    ('thousands comma', '1,000'), ('decimal point', '1.0'), ('plus decimal', '+1.0'), ('exponent', '1e3'),
    ('bare sign', '+'), ('bare minus', '-'), ('NaN', 'NaN'), ('null', 'null'), ('infinity', 'inf'),
    # whitespace-only and empty fields
    ('single space', ' '), ('NBSP only', '\xa0'), ('empty field', ''),
]

WHOLE_CODE_CASES: list[tuple[str, str]] = [
    ('neutral code', NEUTRAL),
    ('21 fields', '_'.join(NEUTRAL.split('_')[:21])),
    ('23 fields', NEUTRAL + '_0'),
    ('trailing separator', NEUTRAL + '_'),
    ('leading separator', '_' + NEUTRAL),
    ('empty code', ''),
    ('preset 5 (game accepts, gated later)', '5_' + '_'.join(NEUTRAL.split('_')[1:])),
    ('preset 9', '9_' + '_'.join(NEUTRAL.split('_')[1:])),
    ('enabled 7', '0_7_' + '_'.join(NEUTRAL.split('_')[2:])),
    ('field with leading space after separator', field_code(' 1')),
    ('field with trailing space before separator', field_code('1 ')),
    ('whole code padded with FEFF', '\ufeff' + NEUTRAL),
    ('whole code padded with spaces', '  ' + NEUTRAL + '  '),
    ('mid-code FEFF field', field_code('\ufeff7')),
    ('mid-code U+001C-wrapped field', field_code('\x1c7\x1d')),
    ('brightness out of store range but Int32-legal', field_code('9999', 8)),
    ('int64-sized field', field_code('99999999999')),
    ('fullwidth field mid-code', field_code('\uff11\uff12\uff13')),
]


def build_battery() -> list[tuple[str, str]]:
    out = []
    for label, field in CASES:
        out.append((label, field_code(field)))
    out.extend(WHOLE_CODE_CASES)
    return out

# ---------------------------------------------------------------- main

def main(argv: list[str]) -> int:
    no_js = '--no-js' in argv
    selftest = '--selftest' in argv
    json_out = None
    if '--json' in argv:
        json_out = Path(argv[argv.index('--json') + 1])
    generator = ROOT / 'workspace' / 'tools' / 'generator' / 'src' / 'lib' / 'codm.ts'
    if '--generator' in argv:
        generator = Path(argv[argv.index('--generator') + 1])

    # self-check the embedded grammar checker before trusting its verdicts
    sanity = [
        (game_ok(NEUTRAL), True), (game_ok(field_code('+5')), True), (game_ok(field_code(' 5 ')), True),
        (game_ok(field_code('2147483647')), True), (game_ok(field_code('2147483648')), False),
        (game_ok(field_code('-2147483648')), True), (game_ok(field_code('-2147483649')), False),
        (game_ok(field_code('１２３')), False), (game_ok(field_code('\ufeff7')), False),
        (game_ok(field_code('\x1c7\x1d')), False), (game_ok(field_code('\x857')), True),
        (game_ok('5_' + NEUTRAL.split('_', 1)[1]), True),
        (game_ok(field_code('1_0')), False), (game_ok(field_code('+ 5')), False),
    ]
    bad = [i for i, (got, want) in enumerate(sanity) if got != want]
    if bad:
        print('grammar self-check failed at', bad, file=sys.stderr)
        return 2
    print(f'grammar self-check: {len(sanity)} cases ok')
    if selftest:
        return 0

    cases = build_battery()
    verdicts: list[dict] = []
    js_verdicts = None
    gen_verdicts = None
    node = None if no_js else find_node()
    if node:
        js_verdicts = run_js(node, JS_RUNNER, JS_REF.as_uri(), [c for _, c in cases])
        if generator.exists():
            gen_verdicts = run_js(node, GEN_RUNNER, generator.as_uri(), [c for _, c in cases])
        else:
            print(f'generator checkout not found at {generator} — generator column skipped', file=sys.stderr)
    elif not no_js:
        print('node not found — JS columns skipped (use --no-js to silence)', file=sys.stderr)

    # the JS runner imports grade.mjs as `mod`; wrap it for uniformity
    columns = ['game', 'py-ref-a', 'py-ref-b']
    if js_verdicts is not None:
        columns.append('js-ref')
    if gen_verdicts is not None:
        columns.append('generator')

    divergence = {c: 0 for c in columns[1:]}
    for i, (label, code) in enumerate(cases):
        row = {
            'case': label,
            'game': game_ok(code),
            'py-ref-a': py_ref_a_ok(code),
            'py-ref-b': py_ref_b_ok(code),
        }
        if js_verdicts is not None:
            row['js-ref'] = js_verdicts[i]
        if gen_verdicts is not None:
            row['generator'] = gen_verdicts[i]
        verdicts.append(row)
        for c in columns[1:]:
            if row[c] != row['game']:
                divergence[c] += 1

    header = f"{'case':44} {'game':5} " + ' '.join(f'{c:9}' for c in columns[1:])
    print(header)
    print('-' * len(header))
    for row in verdicts:
        mark = lambda b: 'acc' if b else 'REJ'
        print(f"{row['case']:44} {mark(row['game']):5} " + ' '.join(f'{mark(row[c]):9}' for c in columns[1:]))

    print()
    print(f'{len(cases)} cases; mismatches vs game grammar:')
    for c, n in divergence.items():
        print(f'  {c}: {n}')
    if json_out:
        json_out.write_text(json.dumps(verdicts, indent=1, ensure_ascii=False))
        print('matrix written to', json_out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
