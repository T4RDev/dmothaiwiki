import struct, json, os
from PIL import Image

BASE = 'G:/DMOWiki/CrackDMO'
ICON_DIR = os.path.join(BASE, 'out_images/data/interface/icon')
OUT1 = 'G:/DMOWiki/Web_Scraper/output/images/client_items'
OUT2 = 'G:/DMOWiki/Web_Scraper/web/static/images/client_items'
CELL = 32

atlases = {}
for f in os.listdir(ICON_DIR):
    if f.startswith('icon') and f.endswith('.png') and f[4:6].isdigit():
        num = int(f[4:6])
        atlases[num] = os.path.join(ICON_DIR, f)

print(f"Loaded {len(atlases)} atlases: {sorted(atlases.keys())}")

_cache = {}
def get_atlas(n):
    if n not in _cache:
        if n in atlases:
            _cache[n] = Image.open(atlases[n]).convert('RGBA')
        else:
            _cache[n] = None
    return _cache[n]

def slice_icon(iconid):
    n = iconid // 1000
    atl = get_atlas(n)
    if atl is None:
        return None
    idx = iconid % 1000
    cols = atl.width // CELL
    r, c = divmod(idx, cols)
    if (r + 1) * CELL > atl.height or (c + 1) * CELL > atl.width:
        return None
    return atl.crop((c * CELL, r * CELL, c * CELL + CELL, r * CELL + CELL))

# Load item catalog to get all valid item IDs
catalog = json.load(open(os.path.join(BASE, 'out_json/index/item_catalog.json'), encoding='utf-8'))
valid_items = {it['id']: it for it in catalog}

# Load itemdata.bin
d = open(os.path.join(BASE, 'out_decrypted/data/bin/table/itemdata.bin'), 'rb').read()

mapping = {}
# Step 1: scan for [ItemID, ItemID, IconID]
# Scan with 1-byte increments to find unaligned records
for o in range(0, len(d) - 12):
    f0, f1, f2 = struct.unpack_from('<III', d, o)
    if f0 in valid_items and f1 == f0:
        n = f2 // 1000
        if n in atlases and 0 <= (f2 % 1000) < 1000:
            if f0 not in mapping:
                mapping[f0] = f2

print(f"Total mapped items after byte-level scan: {len(mapping)}")

# Also scan questitemdata.bin
qd = open(os.path.join(BASE, 'out_decrypted/data/bin/table/questitemdata.bin'), 'rb').read()
for o in range(0, len(qd) - 12):
    f0, f1, f2 = struct.unpack_from('<III', qd, o)
    if f0 in valid_items and f1 == f0:
        n = f2 // 1000
        if n in atlases and 0 <= (f2 % 1000) < 1000:
            if f0 not in mapping:
                mapping[f0] = f2

print(f"Total mapped items including quest items: {len(mapping)}")

# Slice and save all missing icons!
os.makedirs(OUT1, exist_ok=True)
os.makedirs(OUT2, exist_ok=True)

saved = 0
for iid, iconid in mapping.items():
    fn = f"{iid}.png"
    p1 = os.path.join(OUT1, fn)
    p2 = os.path.join(OUT2, fn)
    if not os.path.exists(p1) or not os.path.exists(p2):
        im = slice_icon(iconid)
        if im is not None:
            if not os.path.exists(p1):
                im.save(p1)
            if not os.path.exists(p2):
                im.save(p2)
            saved += 1

print(f"Newly sliced and saved icons: {saved}")
