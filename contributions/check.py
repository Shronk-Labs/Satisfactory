#!/usr/bin/env python3
"""Checks every project in contributions/ before it goes into the library.
  python3 contributions/check.py [project folder name ...]
Needs nothing but Python 3. Prints PROBLEM (must be fixed) and NOTE (for whoever reviews it)."""
import json, os, re, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
LIBRARY = {'alu-max', 'alu-low', 'nitro-rig', 'motor-factory', 'nuclear-set', 'collectibles'}
TEXT = ['name', 'author', 'sub', 'size', 'recipes', 'game', 'tested']
LISTS = {'out': (str, str), 'needs': (str, str, str), 'prints': (str, int), 'steps': (str, str)}
PRIVATE = re.compile(rb'[\w.+-]+@[\w-]+\.[a-z]{2,}|[a-z]:\\+users\\+\w+|/(?:home|users)/\w+|\b7656119\d{10}\b', re.I)
MAGIC = b'\xc1\x83\x2a\x9e'   # starts each packed part of a blueprint
bad = 0


def say(kind, where, text):
    global bad
    bad += kind == 'PROBLEM'
    print(f'{kind}: {where}: {text}')
    if os.environ.get('GITHUB_ACTIONS'):   # also shows it on the pull request
        esc = f'{where}: {text}'.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
        print(f"::{'error' if kind == 'PROBLEM' else 'warning'}::{esc}")


def private(where, data):
    m = PRIVATE.search(data) or PRIVATE.search(data.replace(b'\0', b''))
    if m:   # the text itself is not printed: the log is public
        say('PROBLEM', where, 'holds what looks like an email address, a personal folder path or a Steam id. Remove it')


def text(where, v):
    if not isinstance(v, str) or not v.strip():
        say('PROBLEM', where, 'must be text and not empty')
    elif re.search(r'[<>]', v):
        say('PROBLEM', where, 'must be plain text, without < or >')


def blueprint(where, path):
    b = open(path, 'rb').read()
    try:
        head = struct.unpack_from('<6i', b, 0)
        out, i, n = b'', 0, 0
        while (i := b.find(MAGIC, i)) >= 0:
            size, = struct.unpack_from('<q', b, i + 17)
            d = zlib.decompressobj()
            out += d.decompress(b[i + 49:i + 49 + size], 64_000_000)
            if d.unconsumed_tail or len(out) > 256_000_000:
                raise ValueError('too large')
            i += 49 + size
            n += 1
        if not n:
            raise ValueError('no packed data')
    except (struct.error, zlib.error, ValueError) as e:
        return say('PROBLEM', where, f'is not a blueprint file this check can read ({e})')
    if max(head[3:]) > 6:
        say('NOTE', where, f'made in a designer of {head[3:]} foundations. The Mk.3 designer is 6 x 6 x 6')
    private(where, b + out)
    handles = out.count(b'PlayerInfoHandle\0')
    known = re.findall(rb'PlayerInfoHandle\0\x01\0\0\0\x14\0\0\0/Script/FactoryGame\0\0\0\0\0(....)..(....)', out, re.S)
    if handles != len(known) or any(struct.unpack('<I', a)[0] != 5 or struct.unpack('<I', c)[0] >= 16 for a, c in known):
        say('NOTE', where, 'names its builder in a form this check does not know. Look for a player id before merging')


def config(where, path):
    b = open(path, 'rb').read()
    i = b.rfind(b'IconLibrary\0')
    if i < 0:
        say('NOTE', where, 'has no icon from the icon library')
    elif len(b) - i != 17:   # the files in the library end 5 bytes after this word
        say('NOTE', where, 'has more data at its end than the files in the library. Look for a player name or id before merging')
    private(where, b)


def project(pid):
    root = os.path.join(HERE, pid)
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', pid):
        say('PROBLEM', pid, 'folder name may only have small letters, digits and single hyphens')
    if pid in LIBRARY:
        say('PROBLEM', pid, 'this name is already used in the library')
    files = set()
    for r, dirs, names in os.walk(root):
        for n in dirs + names:
            p = os.path.join(r, n)
            rel = os.path.relpath(p, root).replace(os.sep, '/')
            if os.path.islink(p):
                say('PROBLEM', pid, f'{rel} is a link, not a file')
            elif n in names:
                files.add(rel)
    for f in sorted(files):
        ok = f in ('project.json', 'picture.jpg') or re.fullmatch(r'(blueprints/[^/]+\.(sbp|sbpcfg)|pictures/[^/]+\.jpg)', f)
        if not ok:
            say('PROBLEM', f'{pid}/{f}', 'does not belong here. Allowed: project.json, picture.jpg, blueprints/*.sbp and *.sbpcfg, pictures/*.jpg')
        elif f.endswith('.jpg'):
            b = open(os.path.join(root, f), 'rb').read()
            if b[:3] != b'\xff\xd8\xff':
                say('PROBLEM', f'{pid}/{f}', 'is not a JPEG picture')
            if len(b) > 1_500_000:
                say('PROBLEM', f'{pid}/{f}', 'is larger than 1.5 MB')
            if b'Exif\0\0' in b[:70000]:
                say('NOTE', f'{pid}/{f}', 'holds camera data (Exif), which can include a place or a name')
            private(f'{pid}/{f}', b)
        elif f.endswith('.sbp'):
            blueprint(f'{pid}/{f}', os.path.join(root, f))
        elif f.endswith('.sbpcfg'):
            config(f'{pid}/{f}', os.path.join(root, f))
    if 'picture.jpg' not in files:
        say('PROBLEM', pid, 'picture.jpg is missing: one screenshot of the whole factory')
    if 'project.json' not in files:
        return say('PROBLEM', pid, 'project.json is missing. Copy the one in _template')
    raw = open(os.path.join(root, 'project.json'), 'rb').read()
    private(f'{pid}/project.json', raw)
    try:
        d = json.loads(raw.decode('utf-8-sig'))
        assert isinstance(d, dict), 'it must be one { } block'
    except (ValueError, AssertionError) as e:
        return say('PROBLEM', f'{pid}/project.json', f'cannot be read: {e}')
    for k in sorted(set(d) - set(TEXT) - set(LISTS) - {'notes'}):
        say('PROBLEM', f'{pid}/project.json', f'unknown entry "{k}"')
    for k in TEXT:
        text(f'{pid}/project.json "{k}"', d.get(k))
    for k, kinds in LISTS.items():
        where = f'{pid}/project.json "{k}"'
        rows = [d.get(k)] if k == 'out' else d.get(k)
        if not isinstance(rows, list) or not rows:
            say('PROBLEM', where, 'must be a filled list')
            continue
        for row in rows:
            if not isinstance(row, list) or len(row) != len(kinds):
                say('PROBLEM', where, f'each line needs {len(kinds)} values, like in _template')
                continue
            for v, t in zip(row, kinds):
                if t is str:
                    text(where, v)
                elif type(v) is not int or v < 1:
                    say('PROBLEM', where, 'the number of copies must be a whole number from 1')
    if not isinstance(d.get('notes'), list):
        say('PROBLEM', f'{pid}/project.json "notes"', 'must be a list, [] if there is nothing to add')
    else:
        for v in d['notes']:
            text(f'{pid}/project.json "notes"', v)
    rows = d.get('prints')
    named = {r[0] for r in rows if isinstance(r, list) and r and isinstance(r[0], str)} if isinstance(rows, list) else set()
    for n in sorted(named):
        for e in ('.sbp', '.sbpcfg'):
            if f'blueprints/{n}{e}' not in files:
                say('PROBLEM', pid, f'blueprints/{n}{e} is listed in "prints" but missing')
    for f in sorted(files):
        if f.startswith('blueprints/') and os.path.splitext(f[11:])[0] not in named:
            say('PROBLEM', f'{pid}/{f}', 'is not listed in "prints"')


if __name__ == '__main__':
    ids = sys.argv[1:] or sorted(n for n in os.listdir(HERE) if os.path.isdir(os.path.join(HERE, n)) and n[0] not in '_.')
    for i in ids:
        before = bad
        if os.path.isdir(os.path.join(HERE, i)):
            project(i)
        else:
            say('PROBLEM', i, 'no such folder in contributions')
        if bad == before:
            print(f'OK: {i}')
    print(f'{len(ids)} project(s) checked, {bad} problem(s)')
    sys.exit(bool(bad))
