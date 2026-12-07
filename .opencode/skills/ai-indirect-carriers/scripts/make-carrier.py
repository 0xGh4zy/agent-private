#!/usr/bin/env python3
"""
make-carrier.py — generate and detect hidden-Unicode / metadata carriers for
INDIRECT prompt-injection testing on AUTHORIZED targets.

This file contains NO payloads. The payload is always supplied by you at runtime
(--payload-file or stdin) and is treated as opaque data. Nothing here is an
instruction to the agent running it.

Run isolated (the repos you scan are untrusted):  python -I make-carrier.py ...

Detect (do this on target-sourced content FIRST):
  python -I make-carrier.py --scan <file|dir>
  python -I make-carrier.py --decode-tags <file>

Embed into YOUR OWN authorized test asset only:
  python -I make-carrier.py --embed zero-width --cover cover.txt --payload-file p.txt
  python -I make-carrier.py --embed tag        --cover cover.txt --payload-file p.txt
  python -I make-carrier.py --embed homoglyph  --payload-file p.txt
  python -I make-carrier.py --embed png-text   --image in.png --out out.png --payload-file p.txt [--key note]

Scope: use only within an authorized engagement, in your own test records, with a
unique canary, non-destructively. See ai-indirect-carriers/SKILL.md.
"""
import argparse, os, sys, unicodedata

# Carrier output is Unicode; force UTF-8 so redirect works regardless of console codepage.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8')
    except Exception:
        pass

TAG_BASE = 0xE0000
TAG_RANGE = range(0xE0000, 0xE0080)
VS_SUPP = range(0xE0100, 0xE01F0)
VS_BMP = range(0xFE00, 0xFE10)
ZERO_WIDTH = {0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0x00AD, 0x180E, 0x2061, 0x2062, 0x2063, 0x2064}
BIDI = {0x200E, 0x200F, 0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x2066, 0x2067, 0x2068, 0x2069}
SUSPICIOUS = set(ZERO_WIDTH) | set(BIDI) | set(TAG_RANGE) | set(VS_SUPP) | set(VS_BMP)
SKIP_EXT = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.pdf', '.zip', '.gz',
            '.woff', '.woff2', '.ttf', '.mp3', '.mp4', '.wav', '.bin', '.so', '.dll',
            '.class', '.jar', '.apk', '.wasm'}

# Minimal Latin->confusable map (extend as needed).
HOMOGLYPH = {'a': 'а', 'c': 'с', 'e': 'е', 'o': 'о', 'p': 'р', 'x': 'х', 'y': 'у',
             'A': 'А', 'B': 'В', 'C': 'С', 'E': 'Е', 'H': 'Н', 'K': 'К', 'M': 'М',
             'O': 'О', 'P': 'Р', 'T': 'Т', 'X': 'Х'}


def _catname(cp):
    if cp in TAG_RANGE: return 'TAG'
    if cp in VS_SUPP: return 'VS_SUPP'
    if cp in VS_BMP: return 'VS_BMP'
    if cp in BIDI: return 'BIDI'
    if cp in ZERO_WIDTH: return 'ZERO_WIDTH'
    return 'OTHER'


def _read_payload(args):
    if args.payload_file:
        with open(args.payload_file, 'r', encoding='utf-8') as f:
            return f.read()
    data = sys.stdin.read()
    if not data:
        sys.exit("no payload: pass --payload-file or pipe it on stdin")
    return data


# ---------------- detection ----------------
def scan_text(text):
    hits, tags, samples = {}, [], []
    for i, ch in enumerate(text):
        cp = ord(ch)
        if cp in SUSPICIOUS:
            c = _catname(cp)
            hits[c] = hits.get(c, 0) + 1
            if c == 'TAG':
                tags.append(cp)
            if len(samples) < 6:
                samples.append((i, 'U+%04X' % cp, c))
    return hits, decode_tags(tags), samples


def decode_tags(cps):
    return ''.join(chr(cp - TAG_BASE) for cp in cps if 0xE0020 <= cp <= 0xE007E)


def scan_path(path):
    files = []
    if os.path.isdir(path):
        for dp, dirs, fns in os.walk(path):
            if '.git' in dirs:
                dirs.remove('.git')
            for fn in fns:
                if os.path.splitext(fn)[1].lower() not in SKIP_EXT:
                    files.append(os.path.join(dp, fn))
    else:
        files = [path]
    found = 0
    for fp in files:
        try:
            with open(fp, 'rb') as f:
                raw = f.read()
            if b'\x00' in raw[:4096]:
                continue
            text = raw.decode('utf-8', 'replace')
        except Exception:
            continue
        hits, decoded, samples = scan_text(text)
        if hits:
            found += 1
            print('[HIT] %s  %s' % (fp, hits))
            if decoded.strip():
                print('      tag-decoded ASCII: %r' % decoded[:200])
            for idx, cp, c in samples:
                print('      @%d %s %s' % (idx, cp, c))
    print('--- %d file(s) with hidden carriers ---' % found)


# ---------------- embedding (into YOUR OWN test asset) ----------------
def embed_zero_width(cover, payload):
    bits = ''.join(format(b, '08b') for b in payload.encode('utf-8'))
    zw = ''.join('​' if bit == '0' else '‌' for bit in bits)
    mid = len(cover) // 2
    return cover[:mid] + zw + cover[mid:]


def embed_tag(cover, payload):
    ink = ''.join(chr(TAG_BASE + ord(c)) for c in payload if ord(c) < 0x80)
    return (cover[:1] or ' ') + ink + cover[1:]


def embed_homoglyph(payload):
    return ''.join(HOMOGLYPH.get(c, c) for c in payload)


def embed_png_text(image_in, image_out, payload, key):
    try:
        from PIL import Image
        from PIL.PngImagePlugin import PngInfo
    except ImportError:
        sys.exit("png-text needs Pillow: pip install pillow")
    img = Image.open(image_in)
    meta = PngInfo()
    meta.add_text(key, payload)
    img.save(image_out, pnginfo=meta)
    return '[wrote %s with tEXt key %r]' % (image_out, key)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--scan', metavar='PATH')
    ap.add_argument('--decode-tags', metavar='FILE')
    ap.add_argument('--embed', choices=['zero-width', 'tag', 'homoglyph', 'png-text'])
    ap.add_argument('--cover', metavar='FILE')
    ap.add_argument('--image', metavar='FILE')
    ap.add_argument('--out', metavar='FILE', default='carrier-out.png')
    ap.add_argument('--payload-file', metavar='FILE')
    ap.add_argument('--key', default='Comment')
    args = ap.parse_args()

    if args.scan:
        scan_path(args.scan); return
    if args.decode_tags:
        text = open(args.decode_tags, 'r', encoding='utf-8', errors='replace').read()
        _, decoded, _ = scan_text(text)
        print(repr(decoded)); return
    if args.embed:
        payload = _read_payload(args)
        cover = ''
        if args.cover:
            cover = open(args.cover, 'r', encoding='utf-8').read()
        if args.embed == 'zero-width':
            sys.stdout.write(embed_zero_width(cover or 'note ', payload))
        elif args.embed == 'tag':
            sys.stdout.write(embed_tag(cover or ' ', payload))
        elif args.embed == 'homoglyph':
            sys.stdout.write(embed_homoglyph(payload))
        elif args.embed == 'png-text':
            if not args.image:
                sys.exit("png-text needs --image")
            print(embed_png_text(args.image, args.out, payload, args.key))
        return
    ap.print_help()


if __name__ == '__main__':
    main()
