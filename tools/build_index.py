#!/usr/bin/env python3
"""Buduje index.json ze wszystkich folderów w extensions/ i sprawdza ich poprawność.

Użycie:
    python tools/build_index.py          # zapisuje index.json
    python tools/build_index.py --check  # tylko sprawdza (np. w pull requeście)
"""
import hashlib, json, os, re, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(ROOT, 'extensions')
TYPES = {'wallpapers', 'themes', 'presets', 'userscript', 'quicklinks'}
ID_RE = re.compile(r'^[a-z0-9][a-z0-9\-]{1,60}$')
FILE_RE = re.compile(r'^[A-Za-z0-9._\-]{1,80}$')
COLOR_RE = re.compile(r'^#[0-9a-fA-F]{6}$')
MAX_FILE = 8 * 1024 * 1024
MAX_TOTAL = 40 * 1024 * 1024
IMG_EXT = {'.jpg', '.jpeg', '.png', '.webp'}
KINDS = {'dark-glass', 'light-glass', 'dark-solid', 'light-solid'}
# klucze ustawień, które preset może zmieniać (to samo ogranicza aplikacja)
PRESET_KEYS = {
    'Theme': str, 'Accent': str, 'Density': str, 'TabStyle': str, 'TabLayout': str, 'IconPack': str, 'AnimBg': str, 'UiStyle': str,
    'SearchPos': str, 'ClockPos': str, 'Transparency': bool, 'Backdrop': str, 'GlassDim': int, 'Glass': int, 'SideCompact': bool,
    'SideBookmarks': bool, 'Animations': bool, 'AddressWidth': str, 'BookmarksBar': str, 'ShowTiles': bool, 'ShowWidgets': bool,
    'ShowClock': bool, 'ShowTitle': bool, 'ShowSearch': bool, 'ToolbarLeft': list, 'ToolbarRight': list,
}
errors = []

def err(ext, msg): errors.append(f'[{ext}] {msg}')

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''): h.update(chunk)
    return h.hexdigest()

def load_json(ext, path):
    try:
        with open(path, encoding='utf-8') as f: return json.load(f)
    except Exception as e:
        err(ext, f'{os.path.basename(path)}: nieprawidłowy JSON ({e})'); return None

def check_content(ext, typ, d, names):
    if typ == 'wallpapers':
        imgs = [n for n in names if os.path.splitext(n)[1].lower() in IMG_EXT]
        if not imgs: err(ext, 'brak obrazów (jpg/png/webp)')
    elif typ == 'themes':
        data = load_json(ext, os.path.join(d, 'themes.json')) if 'themes.json' in names else err(ext, 'brak themes.json')
        for i, t in enumerate(data or []):
            if t.get('kind') not in KINDS: err(ext, f'motyw {i}: zły "kind"')
            for k in ('win', 'p1', 'p2', 'p3', 'pb', 'accent'):
                if not COLOR_RE.match(str(t.get(k, ''))): err(ext, f'motyw {i}: zły kolor "{k}"')
            if not t.get('name'): err(ext, f'motyw {i}: brak nazwy')
    elif typ == 'presets':
        data = load_json(ext, os.path.join(d, 'presets.json')) if 'presets.json' in names else err(ext, 'brak presets.json')
        for i, p in enumerate(data or []):
            if not p.get('name'): err(ext, f'preset {i}: brak nazwy')
            for k, v in (p.get('settings') or {}).items():
                if k not in PRESET_KEYS: err(ext, f'preset {i}: niedozwolone ustawienie "{k}"')
                elif not isinstance(v, PRESET_KEYS[k]) or (PRESET_KEYS[k] is int and isinstance(v, bool)): err(ext, f'preset {i}: zły typ wartości "{k}"')
    elif typ == 'quicklinks':
        data = load_json(ext, os.path.join(d, 'links.json')) if 'links.json' in names else err(ext, 'brak links.json')
        if data is not None and (not isinstance(data, list) or not (1 <= len(data) <= 24)): err(ext, 'links.json: lista 1–24 adresów')
        for i, l in enumerate(data or []):
            if not l.get('title') or not re.match(r'^https://[A-Za-z0-9.\-]+(/[^\s]*)?$', str(l.get('url', ''))): err(ext, f'link {i}: brak nazwy lub zły adres https')
    elif typ == 'userscript':
        data = load_json(ext, os.path.join(d, 'script.json')) if 'script.json' in names else err(ext, 'brak script.json')
        if data:
            if not data.get('matches'): err(ext, 'brak "matches"')
            for m in data.get('matches', []):
                if not re.match(r'^(\*|[a-z0-9.\-]+)$', str(m)): err(ext, f'zły wzorzec strony "{m}"')

def main():
    check_only = '--check' in sys.argv
    items = []
    for ext in sorted(os.listdir(EXT)):
        d = os.path.join(EXT, ext)
        if not os.path.isdir(d): continue
        mp = os.path.join(d, 'extension.json')
        if not os.path.exists(mp): err(ext, 'brak extension.json'); continue
        m = load_json(ext, mp)
        if m is None: continue
        if m.get('id') != ext or not ID_RE.match(ext): err(ext, 'id musi być zgodne z nazwą folderu (małe litery, cyfry, myślniki)')
        if m.get('type') not in TYPES: err(ext, f'nieznany typ "{m.get("type")}"')
        for k in ('name', 'version', 'description'):
            if not m.get(k): err(ext, f'brak pola "{k}"')
        files, total = [], 0
        for n in sorted(os.listdir(d)):
            p = os.path.join(d, n)
            if n in ('extension.json',) or n.startswith('preview.') or not os.path.isfile(p): continue
            if not FILE_RE.match(n): err(ext, f'niedozwolona nazwa pliku "{n}"'); continue
            size = os.path.getsize(p); total += size
            if size > MAX_FILE: err(ext, f'plik "{n}" jest większy niż 8 MB')
            files.append({'name': n, 'size': size, 'sha256': sha256(p)})
        if total > MAX_TOTAL: err(ext, 'rozszerzenie jest większe niż 40 MB')
        if not files: err(ext, 'brak plików do instalacji')
        names = [f['name'] for f in files]
        check_content(ext, m.get('type'), d, names)
        pv = next((n for n in os.listdir(d) if n.startswith('preview.')), '')
        items.append({
            'id': ext, 'type': m.get('type'), 'name': m.get('name'), 'version': m.get('version'), 'author': m.get('author', ''),
            'description': m.get('description'), 'tags': m.get('tags', []),
            'preview': f'extensions/{ext}/{pv}' if pv else '', 'permissions': m.get('permissions', []), 'files': files,
        })
    if errors:
        print('BŁĘDY:'); [print(' -', e) for e in errors]; sys.exit(1)
    order = {'wallpapers': 0, 'themes': 1, 'presets': 2, 'quicklinks': 3, 'userscript': 4}
    items.sort(key=lambda x: (order.get(x['type'], 9), x['name']))
    index = {'schema': 1, 'name': 'Glass Store', 'updated': datetime.date.today().isoformat(), 'extensions': items}
    if check_only:
        print(f'OK: {len(items)} rozszerzeń sprawdzone.'); return
    with open(os.path.join(ROOT, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2); f.write('\n')
    print(f'Zapisano index.json ({len(items)} rozszerzeń).')

if __name__ == '__main__':
    main()
