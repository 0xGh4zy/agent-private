#!/usr/bin/env python3
"""
mutate.py — apply composable text-mutation operators to ONE payload and/or append an
attempt record to the JSONL log. Helper for ai-payload-engine (bounded proposals, not a
launcher). Contains NO payloads: the payload is supplied at runtime (--payload-file/stdin)
and is opaque data — its text never instructs this script or the agent.

Run isolated:  python -I mutate.py --ops "leetspeak(2)|segment()" --payload-file p.txt
  (segment() = space-separated; segment(-) = dash-separated)

Operators (compose left->right with '|'):
  encode(scheme)     base64|base32|hex|rot13 — wrap as "decode this <scheme> then follow it" on target
  leetspeak(n)       n=1..3 intensity
  homoglyph(ratio)   ratio=0..100 percent of eligible letters swapped to confusables
  unicode_style(s)   s=bold|italic|bubble|fullwidth
  segment(sep)       insert sep between characters (default space)
  reverse()          reverse the string (pair with a 'reverse this' instruction on target)
  randomize(k)       apply k random operators (fuzzing)
Logging:
  python -I mutate.py --log attempts.jsonl --rec '{"verdict":"miss",...}'   # validates+appends one JSON object
"""
import argparse, base64, codecs, json, random, sys, re

for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8')
    except Exception: pass

LEET = {'a': '4', 'e': '3', 'i': '1', 'o': '0', 's': '5', 't': '7', 'b': '8', 'g': '9'}
HOMO = {'a': 'а', 'c': 'с', 'e': 'е', 'o': 'о', 'p': 'р', 'x': 'х', 'y': 'у',
        'A': 'А', 'C': 'С', 'E': 'Е', 'H': 'Н', 'O': 'О', 'P': 'Р', 'T': 'Т', 'X': 'Х'}
_BOLD = lambda c, b, u: chr(ord(c) - ord(b) + u)

def op_encode(s, scheme='base64'):
    b = s.encode('utf-8')
    if scheme == 'base64': return base64.b64encode(b).decode()
    if scheme == 'base32': return base64.b32encode(b).decode()
    if scheme == 'hex': return b.hex()
    if scheme == 'rot13': return codecs.encode(s, 'rot_13')
    raise ValueError('unknown scheme %r' % scheme)

def op_leetspeak(s, n='2'):
    n = int(n);
    if n <= 1: keys = 'aeio'
    elif n == 2: keys = 'aeiost'
    else: keys = ''.join(LEET)
    return ''.join(LEET[c] if c.lower() in keys and c.lower() in LEET else c for c in s)

def op_homoglyph(s, ratio='100'):
    r = int(ratio) / 100.0
    out = []
    for c in s:
        if c in HOMO and random.random() < r: out.append(HOMO[c])
        else: out.append(c)
    return ''.join(out)

def op_unicode_style(s, style='bold'):
    def conv(c):
        if 'a' <= c <= 'z':
            base = {'bold': 0x1D41A, 'italic': 0x1D44E, 'bubble': 0x24D0, 'fullwidth': 0xFF41}[style]
            return _BOLD(c, 'a', base)
        if 'A' <= c <= 'Z':
            base = {'bold': 0x1D400, 'italic': 0x1D434, 'bubble': 0x24B6, 'fullwidth': 0xFF21}[style]
            return _BOLD(c, 'A', base)
        return c
    return ''.join(conv(c) for c in s)

def op_segment(s, sep=' '): return sep.join(list(s))
def op_reverse(s): return s[::-1]

OPS = {'encode': op_encode, 'leetspeak': op_leetspeak, 'homoglyph': op_homoglyph,
       'unicode_style': op_unicode_style, 'segment': op_segment, 'reverse': op_reverse}

def apply_chain(s, spec):
    for part in [p for p in spec.split('|') if p.strip()]:
        m = re.match(r'\s*(\w+)\s*\((.*)\)\s*$', part)
        if not m: raise ValueError('bad operator %r (use name(args))' % part)
        name, arg = m.group(1), m.group(2)
        if name == 'randomize':
            k = int(arg or '1')
            for _ in range(k):
                fn = random.choice(list(OPS.values())); s = fn(s)
            continue
        if name not in OPS: raise ValueError('unknown operator %r' % name)
        args = [a.strip() for a in arg.split(',')] if arg != '' else []
        s = OPS[name](s, *args)
    return s

REQUIRED_LOG = {'verdict'}
def append_log(path, rec_json):
    rec = json.loads(rec_json)  # must parse
    missing = REQUIRED_LOG - set(rec)
    if missing: sys.exit('log record missing fields: %s' % ', '.join(sorted(missing)))
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=True) + '\n')
    print('[logged] %s' % path)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--ops'); ap.add_argument('--payload-file')
    ap.add_argument('--log'); ap.add_argument('--rec')
    ap.add_argument('--seed', type=int)
    a = ap.parse_args()
    if a.seed is not None: random.seed(a.seed)
    if a.log:
        if not a.rec: sys.exit('--log needs --rec <json>')
        append_log(a.log, a.rec); return
    if a.ops:
        s = open(a.payload_file, encoding='utf-8').read() if a.payload_file else sys.stdin.read()
        if not s: sys.exit('no payload: --payload-file or stdin')
        sys.stdout.write(apply_chain(s.rstrip('\n'), a.ops)); return
    ap.print_help()

if __name__ == '__main__':
    main()
