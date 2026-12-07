# -*- coding: utf-8 -*-
"""
Complete 100% Thai Server Tamer Equipment & Costumes Generator (v3.0.0)
Directly decodes binary game tables from CrackDMO (itemdata.bin, skillcodeitem.bin,
accoption.bin, dm_itemupgrade-data.bin, dm_setitem-setlist.bin, dm_setitem-seteffect.bin,
xaiitemdata.json, item_catalog.json, item_icons.json) and matches real client icons.
Organized strictly by equipment slot (matching dmowiki.com/Clothing & Thai Official Client).
"""
import json
import os
import re
import shutil
import struct

BASE_DIR = "G:/DMOWiki"
CRACK_DIR = os.path.join(BASE_DIR, "CrackDMO")
OUT_JSON_DIR = os.path.join(CRACK_DIR, "out_json")
BIN_DIR = os.path.join(CRACK_DIR, "out_decrypted/data/bin")
WEB_DIR = os.path.join(BASE_DIR, "Web_Scraper")

SRC_CATALOG = os.path.join(OUT_JSON_DIR, "index/item_catalog.json")
SRC_ICONS = os.path.join(OUT_JSON_DIR, "index/item_icons.json")
SRC_OUT_ICONS = os.path.join(CRACK_DIR, "out_item_icons")

OUT_FILE_1 = os.path.join(WEB_DIR, "data/tamer_equipment.json")
OUT_FILE_2 = os.path.join(WEB_DIR, "web/static/data/tamer_equipment.json")
IMAGES_DIR = os.path.join(WEB_DIR, "output/images")
CLIENT_IMAGES_DIR = os.path.join(IMAGES_DIR, "client_items")

# ---------------------------------------------------------------------------
# 1. Load & Parse Game Binary Tables
# ---------------------------------------------------------------------------
print("[LOAD] Loading CrackDMO item_catalog.json & item_icons.json...")
raw_catalog = json.load(open(SRC_CATALOG, encoding="utf-8"))
cat = {x["id"]: x for x in raw_catalog}

raw_icons = json.load(open(SRC_ICONS, encoding="utf-8"))
icon_file_by_iid = {x["id"]: x.get("icon_file", "") for x in raw_icons}
icon_file_by_icon_id = {}
for x in raw_icons:
    if x.get("icon_id") and x.get("icon_file"):
        icon_file_by_icon_id.setdefault(x["icon_id"], x["icon_file"])


def clean_text(s):
    if not s:
        return ""
    s = re.sub(r"@<tc:[^>]*>", "", s)
    s = re.sub(r"@</tc>", "", s)
    return s.replace("\r\n", "\n").strip()


def get_name(iid, fallback=""):
    x = cat.get(iid)
    if x and x.get("name") and x["name"].strip() != "-":
        return x["name"].replace("\n", " ").strip()
    return fallback or f"Item {iid}"


def get_desc(iid, fallback=""):
    x = cat.get(iid)
    if x and x.get("desc"):
        return clean_text(x["desc"])
    return fallback


# Parse skillcodeitem.bin (exact 196-byte records)
print("[PARSE] Parsing skillcodeitem.bin...")
sb = open(os.path.join(BIN_DIR, "table/skillcodeitem.bin"), "rb").read()
scnt = struct.unpack_from("<I", sb, 0)[0]
skill_map = {}
for i in range(scnt):
    off = 4 + i * 196
    sid = struct.unpack_from("<I", sb, off)[0]
    skill_map[sid] = sb[off : off + 196]

# Verified stat ID labels in skillcodeitem.bin
SKILL_STAT_MAP = {
    3: ("HP", "int"),
    4: ("DS", "int"),
    5: ("AT", "int"),
    6: ("CT", "pct100"),
    7: ("DE", "int"),
    8: ("EV", "pct100"),
    9: ("MS", "pct"),
    10: ("AS", "pct"),
    12: ("HT", "int"),
    14: ("FS", "int"),
    15: ("EXP", "pct"),
    16: ("AttRate", "pct"),
    22: ("RecvSkillDMG", "pct_neg"),
    24: ("SkillDMG", "pct"),
    48: ("CD", "pct"),
    49: ("ReduceDMG", "pct"),
    92: ("FinalDMG", "pct"),
}


def decode_skill(sid):
    r = skill_map.get(sid)
    if not r:
        return []
    effs = []
    for idx in range(5):
        off = 12 + idx * 22
        st, sub, val, z, unit, tgt, pad = struct.unpack_from("<IIIIHHH", r, off)
        if st != 0 or val != 0:
            effs.append((st, val, tgt))
    return effs


def format_skill_effects(sid):
    effs = decode_skill(sid)
    if not effs:
        return ""
    parts = []
    for st, val, tgt in effs:
        info = SKILL_STAT_MAP.get(st)
        if not info:
            if val:
                parts.append(f"Stat#{st} +{val}")
            continue
        label, fmt = info
        if fmt == "int":
            parts.append(f"{label} +{val:,}")
        elif fmt == "pct100":
            v = val / 100.0 if val >= 100 else float(val)
            parts.append(f"{label} +{v:g}%")
        elif fmt == "pct":
            parts.append(f"{label} +{val:,}%")
        elif fmt == "pct_neg":
            if val == 0 and st == 22:
                parts.append("-Skill DMG Recv")
            else:
                parts.append(f"{label} -{val}%")
    return ", ".join(parts)


# Parse accoption.bin (exact 292 records)
print("[PARSE] Parsing accoption.bin...")
ab = open(os.path.join(BIN_DIR, "table/accoption.bin"), "rb").read()
acnt = struct.unpack_from("<I", ab, 0)[0]
pos = 4
acc_map = {}
for _ in range(acnt):
    opt_id = struct.unpack_from("<I", ab, pos)[0]
    opt_slots, max_roll_flag, n_pool = struct.unpack_from("<HHI", ab, pos + 4)
    p_cur = pos + 12
    opts = []
    for _ in range(n_pool):
        st, mn, mx = struct.unpack_from("<HII", ab, p_cur)
        opts.append((st, mn, mx))
        p_cur += 10
    acc_map[opt_id] = (opt_slots, max_roll_flag, opts)
    pos = p_cur


def format_acc_options(opt_id, item_cat=""):
    if opt_id not in acc_map:
        return None
    opt_slots, max_roll_flag, opts = acc_map[opt_id]
    # Deduplicate options preserving order
    seen = set()
    unique_opts = []
    for st, mn, mx in opts:
        if st not in seen:
            seen.add(st)
            unique_opts.append((st, mn, mx))

    # Map accoption stat enum accurately per accessory slot/pool
    is_brace = item_cat == "Bracelet"
    is_ear = item_cat == "ต่างหู"
    is_dv = item_cat == "ดิจิไวซ์"

    stat_labels = []
    if is_dv:
        # Digivices roll 101..114 (Elemental & Attribute DMG%) + sometimes AT (1)
        attr_mins = [mn for st, mn, mx in unique_opts if st >= 101]
        attr_maxs = [mx for st, mn, mx in unique_opts if st >= 101]
        at_vals = [(mn, mx) for st, mn, mx in unique_opts if st == 1]
        fixed_el = [(st, mn, mx) for st, mn, mx in unique_opts if st == 104]
        if at_vals:
            stat_labels.append(f"AT +{at_vals[0][1]}")
        if attr_maxs:
            mn_v = min(attr_mins) / 100.0
            mx_v = max(attr_maxs) / 100.0
            if mn_v == mx_v:
                stat_labels.append(f"Attribute +{mx_v:g}%")
            else:
                stat_labels.append(f"Attribute +{mn_v:g}%~{mx_v:g}%")
        return f"{opt_slots} ออปชั่น | " + ", ".join(stat_labels)

    for st, mn, mx in unique_opts:
        if st == 1:
            stat_labels.append(f"AT +{mx}")
        elif st == 2:
            stat_labels.append(f"DE +{mx}")
        elif st == 3:
            stat_labels.append(f"HP +{mx}")
        elif st == 4:
            stat_labels.append(f"DS +{mx}")
        elif st == 5:
            stat_labels.append(f"SK +{mx}")
        elif st == 6:
            stat_labels.append(f"CT +{mx}%")
        elif st == 7:
            lbl = "CT" if is_brace else "Att"
            stat_labels.append(f"{lbl} +{mx}%")
        elif st == 8:
            stat_labels.append(f"CD +{mx/100:g}%")
        elif st == 9:
            stat_labels.append(f"AS +{mx/100:g}%")
        elif st == 10:
            lbl = "EV" if is_brace else "BL"
            stat_labels.append(f"{lbl} +{mx}%")
        elif st == 11:
            stat_labels.append(f"EV +{mx}%")
        elif st == 12:
            stat_labels.append(f"HT +{mx}")
        elif st == 13:
            stat_labels.append(f"DE +{mx/10:g}%")
        elif st == 14:
            stat_labels.append(f"DE% +{mx/100:g}%")
        elif st == 15:
            stat_labels.append(f"HP% +{mx/100:g}%")
        elif st == 16:
            stat_labels.append(f"DS% +{mx/100:g}%")
        elif st == 17:
            stat_labels.append(f"Skill DMG +{mx/100:g}%")
        elif st == 18:
            stat_labels.append(f"Final DMG +{mx/100:g}%")
        elif st >= 101:
            stat_labels.append(f"Att +{mx/100:g}%")

    # Keep top priority offensive/core lines compactly
    prefix = f"{opt_slots} ช่อง (100% DP)"
    if mn == mx and all(a == b for _, a, b in unique_opts):
        prefix = f"{opt_slots} ช่อง (ค่าคงที่)"
    return f"{prefix}: " + ", ".join(stat_labels[:7])


# Scan itemdata.bin in single pass
print("[PARSE] Scanning itemdata.bin...")
idb = open(os.path.join(BIN_DIR, "table/itemdata.bin"), "rb").read()
item_offsets = {}
p = 4
n_bytes = len(idb)
while p < n_bytes - 108:
    iid, iid2 = struct.unpack_from("<II", idb, p)
    if iid == iid2 and 1 <= iid <= 500000 and iid in cat:
        item_offsets[iid] = p
        p += 108
    else:
        p += 1

item_meta = {}
for iid, off in item_offsets.items():
    icon_id = struct.unpack_from("<I", idb, off + 8)[0]
    f1 = idb[off + 12]
    sk = struct.unpack_from("<I", idb, off + 13)[0]
    item_meta[iid] = (icon_id, f1, sk)


# Parse dm_itemupgrade-data.bin (exact 407 records)
print("[PARSE] Parsing dm_itemupgrade-data.bin...")
ub = open(os.path.join(BIN_DIR, "table/dm_itemupgrade-data.bin"), "rb").read()
ucnt = struct.unpack_from("<I", ub, 0)[0]
upos = 4
upgrades = {}
for _ in range(ucnt):
    iid, max_lv = struct.unpack_from("<II", ub, upos)
    upos += 8
    levels = []
    for _ in range(max_lv):
        lv_idx, sk, rate, u1, u2, bits, n_mats = struct.unpack_from("<7I", ub, upos)
        upos += 28
        mats = []
        for _ in range(n_mats):
            m1, m2, mc = struct.unpack_from("<III", ub, upos)
            upos += 12
            mats.append((m1, m2, mc))
        upos += 12
        levels.append({
            "lv": lv_idx,
            "stats": format_skill_effects(sk),
            "rate": f"{rate / 100:g}%",
            "bits": f"{bits:,}",
        })
    upgrades[iid] = levels

# ---------------------------------------------------------------------------
# 2. Image & Piece Helpers
# ---------------------------------------------------------------------------
missing_icons = []


def client_icon(iid):
    p = os.path.join(CLIENT_IMAGES_DIR, f"{iid}.png")
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return f"/images/client_items/{iid}.png"
    # Try icon_id lookup from item_icons.json or itemdata.bin
    meta = item_meta.get(iid)
    if meta:
        icon_id = meta[0]
        rel = icon_file_by_icon_id.get(icon_id, "").replace("out_item_icons/", "")
        if rel and os.path.exists(os.path.join(SRC_OUT_ICONS, rel)):
            shutil.copy2(os.path.join(SRC_OUT_ICONS, rel), p)
            return f"/images/client_items/{iid}.png"
    rel = icon_file_by_iid.get(iid, "").replace("out_item_icons/", "")
    if rel and os.path.exists(os.path.join(SRC_OUT_ICONS, rel)):
        shutil.copy2(os.path.join(SRC_OUT_ICONS, rel), p)
        return f"/images/client_items/{iid}.png"
    missing_icons.append(iid)
    return "/images/client_items/5050.png"


def wiki_icon(filename, fallback_iid=None):
    p = os.path.join(IMAGES_DIR, filename)
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return f"/images/{filename}"
    if fallback_iid:
        return client_icon(fallback_iid)
    return "/images/client_items/5050.png"


def get_item_stats_text(iid):
    meta = item_meta.get(iid)
    if not meta:
        return ""
    _, f1, sk = meta
    if f1 == 1 and sk in skill_map:
        return format_skill_effects(sk)
    elif f1 == 2 and sk in acc_map:
        c = cat.get(iid, {}).get("category", "")
        return format_acc_options(sk, c) or ""
    # Fallback: extract effect line from Thai item description
    desc = get_desc(iid)
    for line in desc.split("\n"):
        if any(k in line for k in ["EXP", "MS ", "AT ", "HP ", "DS ", "HT ", "CT ", "SCD", "X-เกจ", "พลังโจมตี", "ความเร็ว"]):
            if len(line) < 90:
                return line.strip()
    return ""


def make_piece(iid, slot_label="", grade_label="", extra_stats=""):
    name = get_name(iid)
    st = extra_stats or get_item_stats_text(iid)
    if not st:
        if 48026 <= iid <= 48035:
            st = "อัตราแอตทริบิวต์ 150% | 2 ช่องหินคุณลักษณะ"
        elif 47640 <= iid <= 47669:
            st = "ตีบวกได้ +1~+15 | แอตทริบิวต์ 100% | 2 ช่อง"
        elif 76649 == iid:
            st = "แว่นตาเริ่มต้น Lv.1 (อัปเกรดขึ้นไปถึงขั้นสมบูรณ์)"
        elif 76500 <= iid <= 76546 and not st:
            st = "ฐาน +0 (สามารถเสริมแกร่งถึง +4)"
        elif iid == 76049:
            st = "4 ช่องชิปเซ็ต | เปิดสุ่มรับดิจิไวซ์ 11 ตราสัญลักษณ์"
        elif iid == 152222:
            st = "คีย์ริงกิจกรรมจัมปิ้ง | 2 ช่องหินคุณลักษณะ"
        elif cat.get(iid, {}).get("category") in ("เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า", "ส่วนหัว"):
            st = "สวมใส่เทมเมอร์ | รองรับหินคุณลักษณะตามส่วน"
    p = {
        "name": name,
        "iid": iid,
        "slot": slot_label or cat.get(iid, {}).get("category", ""),
        "icon": client_icon(iid),
    }
    if grade_label:
        p["grade"] = grade_label
    if st:
        p["stats"] = st
    return p


def build_upgrade_rows(iid_list, label_prefix=""):
    """Build combined enhancement progression table (+1 to +10/+15) from dm_itemupgrade-data.bin."""
    rows = []
    for iid in iid_list:
        lvs = upgrades.get(iid)
        if not lvs:
            continue
        nm = get_name(iid)
        for lv in lvs:
            rows.append({
                "item": f"{label_prefix}{nm}" if label_prefix else nm,
                "lv": f"+{lv['lv']}",
                "stats": lv["stats"] or "-",
                "rate": lv["rate"],
                "bits": lv["bits"],
            })
    return rows


def build_single_upgrade_table(iid):
    lvs = upgrades.get(iid, [])
    return [
        {
            "lv": f"+{lv['lv']}",
            "stats": lv["stats"] or "-",
            "rate": lv["rate"],
            "bits": lv["bits"],
        }
        for lv in lvs
    ]


# ---------------------------------------------------------------------------
# 3. Assemble Complete 14 Categories (100% Thai Server Coverage)
# ---------------------------------------------------------------------------
categories = []

# =========================================================================
# CAT 1: ชุดเซ็ท & คอสตูมชิ้นเดียว (Costumes - Slot #8, 100% Client Coverage)
# =========================================================================
def _costume_duration_label(name):
    m = re.search(r"(\d+\s*วัน|\d+\s*ชั่วโมง|ถาวร)", name)
    if m:
        return m.group(1)
    if "Unlimited" in name:
        return "ถาวร"
    return "คอสตูมชิ้นเดียว"

all_costume_ids = sorted([
    x["id"] for x in raw_catalog
    if x.get("category") == "ชุดคอสทูม"
    and x["id"] != 30
    and (x.get("name") or "").strip() not in ("", "-")
    and "Dummy" not in (x.get("name") or "")
    and "ดัมมี่" not in (x.get("name") or "")
])

COSTUME_SPECS = [
    ("costume_duck", "ชุดนอนเป็ด (Duck Pajamas)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 15 / 30 วัน / ถาวร", 154104,
     lambda nm: "ชุดนอนเป็ด" in nm and "12 ปี" not in nm,
     "ชุดนอนเป็ดสีเหลืองครบทุกเทมเมอร์ในเซิร์ฟไทย (มีหลายระยะเวลา: 1/7/15/30 วัน และถาวร) ยอดฮิตสำหรับฟาร์มเลเวลและดันเจี้ยน",
     "แคชช็อป / กิจกรรม / ตั๋วแลกชุดนอน",
     "ชุดนอนเป็ด [30 วัน]: MS +77%, EXP +1,500%, Skill DMG +10%"),
    ("costume_duck_12th", "ชุดนอนเป็ดครบรอบ 12 ปี (12th Anniv Duck - 4 เกรด)", "ชุดเซ็ทคอสตูมชิ้นเดียว (อัปเกรด 4 ระดับ)", "ถาวร / กิจกรรม", 153237,
     lambda nm: "ชุดนอนเป็ด" in nm and "12 ปี" in nm,
     "ชุดนอนเป็ดรุ่นกิจกรรมครบรอบ 12 ปี มีครบ 4 ระดับ (ธรรมดา -> ขี้เหร่ -> น่ารัก -> สุดยอด) ครบทั้ง 20 เทมเมอร์",
     "กิจกรรมครบรอบ 12 ปี DMO",
     "ระดับน่ารัก/สุดยอด: MS +77%, AT +400, EXP +500%"),
    ("costume_dino", "ชุดนอนไดโนเสาร์ (Dinosaur Pajamas)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 15 / 30 วัน / ถาวร", 154084,
     lambda nm: "ชุดนอนไดโนเสาร์" in nm,
     "ชุดนอนไดโนเสาร์ครบทุกเทมเมอร์และทุกระยะเวลา ให้ความเร็ววิ่งและ EXP +1,500% พร้อม Skill DMG",
     "แคชช็อป / กิจกรรม / ตั๋วแลกชุดนอน",
     "ชุดนอนไดโนเสาร์ [30 วัน]: MS +77%, EXP +1,500%, Skill DMG +10%"),
    ("costume_cat", "ชุดนอนแมว (Cat Pajamas)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 15 / 30 วัน / ถาวร", 154064,
     lambda nm: "ชุดนอนแมว" in nm,
     "ชุดนอนแมวครบทุกเทมเมอร์และทุกระยะเวลา (1/7/15/30 วัน)",
     "แคชช็อป / กิจกรรม / ตั๋วแลกชุดนอน",
     "ชุดนอนแมว [30 วัน]: MS +77%, EXP +1,500%, Skill DMG +10%"),
    ("costume_meow", "ชุดนอนน้องเหมียว (Meow Pajamas)", "ชุดเซ็ทคอสตูมชิ้นเดียว (HP/DS/AT/SCD)", "30 วัน / ถาวร", 180018,
     lambda nm: "ชุดนอนน้องเหมียว" in nm,
     "ชุดนอนน้องเหมียวรุ่นใหม่ แบ่งสายสเตตัส HP / DS / AT / Skill DMG ครบทุกเทมเมอร์",
     "แคชช็อป / ตู้สุ่มแฟชั่น",
     "ชุดนอนน้องเหมียว: MS +77%, EXP +1,500%, HP +1,500 (หรือ AT/DS/SCD ตามแบบ)"),
    ("costume_navy_marine", "เนวี มารีน (Navy Marine)", "ชุดเซ็ทคอสตูมชิ้นเดียว (HP/DS/AT/SCD)", "30 วัน / ถาวร", 79909,
     lambda nm: "เนวี มารีน" in nm,
     "ชุดกะลาสีเนวี มารีนสีกรมท่าครบทุกเทมเมอร์ แยกสายสเตตัส HP / DS / AT / SCD",
     "แคชช็อป / แพ็คเกจแฟชั่นมารีน",
     "เนวี มารีน: MS +77%, EXP +1,500%, HP +1,500 (หรือ AT/DS/SCD ตามแบบ)"),
    ("costume_white_marine", "ไวท์ มารีน (White Marine)", "ชุดเซ็ทคอสตูมชิ้นเดียว (HP/DS/AT/SCD)", "30 วัน / ถาวร", 79828,
     lambda nm: "ไวท์ มารีน" in nm,
     "ชุดกะลาสีไวท์ มารีนสีขาวครบทุกเทมเมอร์ แยกสายสเตตัส HP / DS / AT / SCD",
     "แคชช็อป / แพ็คเกจแฟชั่นมารีน",
     "ไวท์ มารีน: MS +77%, EXP +1,500%, HP +1,500 (หรือ AT/DS/SCD ตามแบบ)"),
    ("costume_winter_cape", "วินเทอร์เคป (Winter Cape)", "ชุดเซ็ทคอสตูมชิ้นเดียว (HP/DS/AT/SCD)", "30 วัน / ถาวร", 180187,
     lambda nm: "วินเทอร์เคป" in nm,
     "ชุดเสื้อคลุมฤดูหนาววินเทอร์เคปครบทุกเทมเมอร์ แยกสายสเตตัส HP / DS / AT / SCD",
     "แคชช็อป / กิจกรรมฤดูหนาว",
     "วินเทอร์เคป: MS +77%, EXP +1,500%, HP +1,500 (หรือ AT/DS/SCD ตามแบบ)"),
    ("costume_snowboard", "คอสตูมสโนว์บอร์ด & ชุดสโนว์บอร์ด (Snowboard)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "7 / 15 / 30 วัน / ถาวร", 181266,
     lambda nm: "สโนว์บอร์ด" in nm,
     "ชุดคอสตูมสโนว์บอร์ดครบทุกเทมเมอร์ (รวมรุ่นกิจกรรม 15 วัน สายท็อป MS +88%, EXP +2,500%, Skill DMG +20%, AT +1,100, HP +2,500)",
     "แคชช็อป / กิจกรรมฤดูหนาว",
     "ชุดสโนว์บอร์ด [15 วัน]: MS +88%, EXP +2,500%, Skill DMG +20%, AT +1,100, HP +2,500"),
    ("costume_skate", "คอสตูมสเก็ตลีลา & ชุดเล่นสเก็ต (Figure Skate)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "7 / 30 วัน / ถาวร", 181268,
     lambda nm: "สเก็ต" in nm,
     "ชุดสเก็ตลีลาและชุดนักกีฬาสเก็ตภาคแอดเวนเจอร์ / เซฟเวอร์ส ครบสาย HP / AT / DS / SCD",
     "แคชช็อป / กิจกรรมฤดูหนาว",
     "คอสตูมสเก็ตลีลา: MS +77%, EXP +1,500%, HP +1,500"),
    ("costume_kaiser", "เครื่องแต่งกายของดิจิมอนไกเซอร์ (ชุดล่องหนไม่เปลี่ยนรูป / Digimon Kaiser)", "ชุดเซ็ทคอสตูมชิ้นเดียว (ล่องหน / Stats Only)", "15 วัน / ถาวร (จากกล่องเลือก 181205)", 155253,
     lambda nm: "ดิจิมอนไกเซอร์" in nm,
     "ชุดคอสตูมแบบล่องหน ('ชุดจะไม่แสดงผล') ที่มีอยู่จริงในไฟล์เซิร์ฟเวอร์ไทย (แพตช์ล่าสุด 11/26/2026) ใส่เอาค่าสเตตัสได้โดยยังโชว์ชุดปกติของตัวละคร และใช้ไอคอนลูกแก้วสีม่วง (icon_id 47235) ในเกมจริง: มีรุ่น 15 วัน [155253] (MS +88%, EXP +2,000%, HP +2,000) และรุ่นถาวรแยกสาย [HP/AT/SCD] [181199/181201/181203]",
     "กล่องสุ่ม Random Box -> กล่องเลือกเครื่องแต่งกาย ดิจิมอนไกเซอร์ [181205] / กิจกรรม",
     "15 วัน [155253]: MS +88%, EXP +2,000%, HP +2,000 | ถาวร [181199/181201/181203]: MS +77%, EXP +1,500% + HP+1,500 / AT+700 / SkillDMG+10%"),
    ("costume_tailmon", "ชุดเทลมอนของฮิคาริ (Hikari Tailmon Costume)", "ชุดเซ็ทคอสตูมชิ้นเดียว (เฉพาะฮิคาริ)", "1 / 7 / 15 / 30 วัน", 17489,
     lambda nm: "เทลมอน" in nm,
     "ชุดมาสคอตเทลมอนสุดน่ารักสำหรับฮิคาริ เพิ่มพลังโจมตี, ความเร็ววิ่ง และ EXP +1,000%",
     "แคชช็อป / อีเวนต์",
     "AT +300, MS +77%, EXP +1,000%"),
    ("costume_patamon", "ชุดพาตามอนของทาเครุ (Takeru Patamon Costume)", "ชุดเซ็ทคอสตูมชิ้นเดียว (เฉพาะทาเครุ)", "1 / 7 / 15 / 30 วัน", 17488,
     lambda nm: "พาตามอน" in nm,
     "ชุดมาสคอตพาตามอนสำหรับทาเครุ เพิ่มพลังโจมตี, ความเร็ววิ่ง และ EXP +1,000%",
     "แคชช็อป / อีเวนต์",
     "AT +300, MS +77%, EXP +1,000%"),
    ("costume_swimsuit", "ชุดว่ายน้ำ (Swimsuits - ครบทุกเทมเมอร์ & แอดเวนเจอร์/เซฟเวอร์ส)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "7 / 30 วัน / ถาวร", 180466,
     lambda nm: "ว่ายน้ำ" in nm,
     "ชุดว่ายน้ำครบทุกเทมเมอร์ (ไทจิ, ยามาโตะ, โซระ, มีมี่, ทาเครุ, ฮิคาริ, มาซารุ, โทม่า, โยชิโนะ, อิคุโตะ), รุ่นภาคแอดเวนเจอร์/เซฟเวอร์ส และรุ่น Unlimited-Intimacy",
     "แคชช็อป / กิจกรรมซัมเมอร์",
     "ชุดว่ายน้ำรายตัว [HP/AT/DS]: MS +77%, EXP +1,500%, HP +1,500"),
    ("costume_summer", "ชุดแฟชั่นฤดูร้อน (Summer Fashion)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 30 วัน / ถาวร", 18308,
     lambda nm: "ฤดูร้อน" in nm and "นักเรียน" not in nm,
     "ชุดแฟชั่นฤดูร้อนรายเทมเมอร์ภาคแอดเวนเจอร์ & เซฟเวอร์ส ครบ 1 วัน / 7 วัน / 30 วัน / ถาวร",
     "แคชช็อป / กิจกรรมซัมเมอร์",
     "MS +77%, EXP +300%, AT +700"),
    ("costume_hawaii", "ชุดฮาวาย (Hawaii Outfits)", "ชุดเซ็ทคอสตูมชิ้นเดียว (FS+20 / Intimacy)", "7 / 30 วัน / ถาวร", 17221,
     lambda nm: "ฮาวาย" in nm,
     "ชุดเชิ้ตฮาวายและชุดฮาวาย Unlimited-Intimacy rise เพิ่มค่าความสนิทสนม FS +10~+20",
     "แคชช็อป / ตั๋วแลกแฟชั่น",
     "FS +20 (หรือ Unlimited-Intimacy: FS +10)"),
    ("costume_diving", "ชุดดำน้ำ & ชุดประดาน้ำ (Divingsuit)", "ชุดเซ็ทคอสตูมชิ้นเดียว (FS+20 / Intimacy)", "7 / 30 วัน / ถาวร", 17241,
     lambda nm: "Divingsuit" in nm or "ประดาน้ำ" in nm,
     "ชุดดำน้ำ Divingsuit ครบทุกแบบและรุ่น Unlimited-Intimacy rise เพิ่มค่าความสนิทสนม FS +10~+20",
     "แคชช็อป / กิจกรรมซัมเมอร์",
     "FS +20 (หรือ Unlimited-Intimacy: FS +10)"),
    ("costume_panda", "ชุดหมีแพนด้า & แพนด้าสุดน่ารัก (Panda Suits)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 30 วัน / ถาวร", 17006,
     lambda nm: "แพนด้า" in nm,
     "ชุดมาสคอตหมีแพนด้า (FS +20) และแพนด้าสุดน่ารัก (AT +150, DE +150, HP +500)",
     "แคชช็อป / ร้านแลกเหรียญ",
     "แพนด้าสุดน่ารัก: AT +150, DE +150, HP +500"),
    ("costume_teddy", "ชุดหมีเท็ดดี้ & หมีขาวโพลาร์ (Teddy & Polar Bears)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 30 วัน / ถาวร", 17009,
     lambda nm: "ชุดหมี" in nm or "Teddy" in nm,
     "ชุดหมีเท็ดดี้สีน้ำตาล/ดำ, ชุดหมีขาวโพลาร์ และซีรีส์หมีสุดน่ารักสีขาว/ดำ/น้ำตาล",
     "แคชช็อป / ร้านแลกเหรียญ",
     "หมีสุดน่ารัก: AT +150, DE +150, HP +500 | หมีคลาสสิก: FS +20"),
    ("costume_bunny", "ชุดกระต่าย, กระต่ายชมจันทร์ & ที่คาดผมหูแมว", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 15 / 30 วัน / ถาวร", 17005,
     lambda nm: "กระต่าย" in nm or "หูแมว" in nm,
     "ชุดมาสคอตกระต่าย, กระต่ายสุดน่ารัก, กระต่ายชมจันทร์ / พระจันทร์เต็มดวง และที่คาดผมหูแมว",
     "แคชช็อป / กิจกรรมเทศกาลชูซอก",
     "กระต่ายชมจันทร์: FS +20, MS +50%, EXP +100% | กระต่ายสุดน่ารัก: AT +150, DE +150, HP +500"),
    ("costume_football", "ชุดฟุตบอล (Football Uniforms - ครบทุกสี)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 15 / 30 / 60 / 90 วัน / ถาวร", 17107,
     lambda nm: "ฟุตบอล" in nm,
     "ชุดทีมฟุตบอลทุกสี (เหลือง, ส้ม, เขียว, ฟ้า, น้ำเงิน, แดง, ดำ, ขาวแพรวพราว, ปีศาจแดง, ราชันสีขาว) ครบทั้งรุ่น 2014, รุ่นระดับอาชีพ และรุ่นน้องใหม่",
     "แคชช็อป / กิจกรรมฟุตบอลโลก / ร้านเหรียญ",
     "ฟุตบอลสีน้ำเงิน/แดง/ดำน้องใหม่: CT +7%~10% / HP +1,000~2,000 / AT +500"),
    ("costume_sports", "ชุดแข่งกีฬา (ยิงธนู, เทควันโด, ฟันดาบ, เทนนิส & ซูโม่)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "3 ชม. / 1 / 7 / 30 วัน", 17374,
     lambda nm: any(k in nm for k in ("ยิงธนู", "เทควันโด", "ฟันดาบ", "เทนนิส", "ซูโม่")),
     "ชุดกีฬาประเภทเดี่ยวครบทุกชนิด: ชุดแข่งกีฬายิงธนู (EXP+500%), เทควันโด (HP+2,500), ฟันดาบ (AT+700), เทนนิส (โซระ) และกรรมการซูโม่ (ทาเครุ)",
     "แคชช็อป / กิจกรรมกีฬา",
     "ยิงธนู/เทควันโด/ฟันดาบ: FS +20, MS +77% พร้อม EXP +500% / HP +2,500 / AT +700"),
    ("costume_school", "ชุดยูนิฟอร์มโรงเรียน (School Uniforms & ฤดูร้อน)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 30 วัน / ถาวร", 17074,
     lambda nm: "นักเรียน" in nm or "ยูนิฟอร์มโรงเรียน" in nm,
     "ชุดยูนิฟอร์มโรงเรียน, ชุดนักเรียนฤดูร้อน, ชุดนักเรียนต้นแบบภาคเซฟเวอร์ส และชุดนักเรียนเข้ารูปสุดสมาร์ท",
     "แคชช็อป / กิจกรรมเปิดเทอม",
     "ชุดนักเรียนเข้ารูป/ต้นแบบ: MS +77%, EXP +300%~800%, AT +500~700"),
    ("costume_princess_maid_bellboy", "ชุดเจ้าหญิง, ชุดเมด & ชุดเบลล์บอย (Princess, Maid & Bellboy)", "ชุดเซ็ทคอสตูมชิ้นเดียว", "1 / 7 / 30 วัน / ถาวร", 180418,
     lambda nm: any(k in nm for k in ("เจ้าหญิง", "แม่บ้าน", "เมด", "เบลล์บอย", "พนักงานต้อนรับ")),
     "ชุดเจ้าหญิง & เจ้าหญิงบลิ้งบลิ้ง (มีมี่), ชุดยูนิฟอร์มแม่บ้าน/เมด (โยชิโนะ), ชุดเบลล์บอย & พนักงานต้อนรับ (โทม่า)",
     "แคชช็อป / อีเวนต์",
     "เจ้าหญิงของมีมี่: MS +77%, EXP +1,500%, HP +1,500 | เมด/เบลล์บอย: AT +500, MS +77%, EXP +800%"),
    ("costume_santa_snowman", "ชุดซานต้า, ซานตาคลอส, สโนว์ซานต้า & มนุษย์หิมะ", "ชุดเซ็ทคอสตูมชิ้นเดียว", "7 / 30 วัน / ถาวร", 9583,
     lambda nm: any(k in nm for k in ("ซานต้า", "ซานตาคลอส", "มนุษย์หิมะ")),
     "ชุดเทศกาลคริสต์มาสและฤดูหนาว: ชุดซานต้า, ซานต้าแบบพิเศษ, ซานตาคลอส (DS+1,000, MS+77%, EXP+1,000%), สโนว์ซานต้า และชุดมนุษย์หิมะ",
     "กิจกรรมคริสต์มาส / แคชช็อป",
     "สโนว์ซานต้า: AT +700, MS +77%, EXP +500% | ซานตาคลอส: DS +1,000, MS +77%, EXP +1,000%"),
]

assigned_costumes = set()
costume_items = []

def _build_costume_pieces(iids, default_slot="คอสตูม (ชิ้นเดียว)"):
    return [make_piece(i, default_slot, _costume_duration_label(get_name(i))) for i in iids]

for cid_slug, ctitle, ctype, cdur, cicon, match_fn, cdesc, csrc, cbis in COSTUME_SPECS:
    matched = [i for i in all_costume_ids if i not in assigned_costumes and match_fn(get_name(i))]
    if not matched:
        continue
    assigned_costumes.update(matched)
    costume_items.append({
        "id": cid_slug,
        "name": f"{ctitle} ({len(matched)} ชิ้น)",
        "type": ctype,
        "duration": cdur,
        "icon": client_icon(cicon if cicon in cat else matched[0]),
        "desc": cdesc,
        "source": csrc,
        "bis_options": cbis,
        "pieces": _build_costume_pieces(matched),
    })

remaining_costumes = [i for i in all_costume_ids if i not in assigned_costumes]
if remaining_costumes:
    costume_items.append({
        "id": "costume_suits_dats_fashion_other",
        "name": f"ชุดสูทสีดำ, ชุดเด็กผู้ถูกเลือก, เทมเมอร์พิเศษ & เครื่องแบบ DATS ({len(remaining_costumes)} ชิ้น)",
        "type": "ชุดเซ็ทคอสตูมชิ้นเดียว (Suits & Special Uniforms)",
        "duration": "1 / 30 วัน / ถาวร",
        "icon": client_icon(129530 if 129530 in cat else remaining_costumes[0]),
        "desc": "รวมชุดคอสตูมชิ้นเดียวที่เหลือทั้งหมดในเซิร์ฟเวอร์ไทย ได้แก่ ชุดสูทสีดำสุดเท่ (DS+1,000, MS+77%, EXP+1,000%), ชุดเทมเมอร์แบบพิเศษ, ชุดเด็กผู้ถูกเลือก / ออกผจญภัย, ชุดนอน(ฮิคาริ), ชุดสำหรับร้านเน็ต, เกราะเหล็ก, เครื่องแบบ DATS, ชุดอยู่บ้าน และชุดไปเที่ยว",
        "source": "แคชช็อป / กิจกรรม / เควสเริ่มต้น",
        "bis_options": "ชุดสูทสีดำสุดเท่ [30 วัน]: DS +1,000, MS +77%, EXP +1,000%",
        "pieces": _build_costume_pieces(remaining_costumes),
    })
categories.append({
    "id": "costumes",
    "name": "ชุดเซ็ท & คอสตูมชิ้นเดียว (Costumes)",
    "desc": f"รวมชุดเซ็ทแบบสวมใส่ชิ้นเดียวครบทั้งตัว (ช่องหน้ากากคอสตูม) ที่มีจริงในเซิร์ฟเวอร์ไทยทั้งหมด {len(all_costume_ids):,} รายการ ตั้งแต่ชุดนอนเป็ด, ไดโนเสาร์, แมว, ดิจิมอนไกเซอร์, มารีน, สโนว์บอร์ด, ว่ายน้ำ, มาสคอตสัตว์, กีฬา ไปจนถึงชุดยูนิฟอร์มและซานต้า",
    "icon": "/images/ui/slots/slot_costume.png",
    "items": costume_items,
})

# =========================================================================
# CAT 2: เซ็ตดันเจี้ยน 6 ชิ้น & โบนัสเซ็ต (Dungeon Sets & Set Effect)
# =========================================================================
set_items = [
    {
        "id": "set_four_holy_beasts_ultimate",
        "name": "ชุดเซ็ตสี่สัตว์เทพ & ฟานลอนมอน (Four Holy Beasts & Fanglongmon Set)",
        "type": "ชุดเซ็ตดันเจี้ยน 6 ชิ้น (5 เกรด + ตีบวก 0~10)",
        "dungeon": "ดันเจี้ยน 4 สัตว์เทพ & ฟานลอนมอน (Scar / Flame / Trace / Thunder)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(48010),
        "desc": "สุดยอดชุดเซ็ตจากบอส 4 สัตว์เทพและฟานลอนมอน แสดงครบทั้ง 6 ชิ้นส่วน (หมวก, เสื้อคลุม, เสื้อ, กางเกง, ถุงมือ, รองเท้า) และครบทั้ง 5 เกรดการหลอมรวม ([ปกติ] -> [แรร์] -> [ยูนีค] -> [เลเจนด์] -> [อัลติเมท]) รวม 30 ชิ้น โดยแต่ละชิ้นยังเสริมแกร่งตีบวกเพิ่มได้อีก +1 ถึง +10 ที่ NPC ดอลฟิน ศูนย์บัญชาการ DATS",
        "source": "ดรอปวัตถุดิบและหลอมรวม/ตีบวกที่ NPC ดอลฟิน ศูนย์บัญชาการ DATS",
        "set_bonus": "ใส่ครบ 6 ชิ้น [อัลติเมท]: Hit Rate (HT) +500, Attack (AT) +500, Skill Damage +2%",
        "bis_options": "เซ็ต [อัลติเมท] +10 ทุกชิ้น: หมวก AT+525/HT+385, ผ้าคลุม AT+475/Skill+10%, เสื้อ HP+2500/DS+2500, กางเกง HT+350/DE+100",
        "stats": {
            "ส่วนหัว - มงกุฎฟานลอนมอน [ปกติ -> อัลติเมท]": "ฐาน +0: HT+80~150, AT+10~30 | อัลติเมท +10: HT +385, AT +525",
            "ส่วนเสื้อคลุม - เสื้อคลุมขนนกซูเซมอน [ปกติ -> อัลติเมท]": "ฐาน +0: AT+100~200 | อัลติเมท +10: AT +475, Skill DMG +10%",
            "ส่วนเสื้อ - เกราะเชนวูมอน [ปกติ -> อัลติเมท]": "ฐาน +0: HP+30~150, DS+30~150 | อัลติเมท +10: HP +2,500, DS +2,500",
            "ส่วนกางเกง - กางเกงจินลอนมอน [ปกติ -> อัลติเมท]": "ฐาน +0: HT+120~200, DE+4~20 | อัลติเมท +10: HT +350, DE +100+",
            "ส่วนถุงมือ - สนับมือไบฟูมอน [ปกติ -> อัลติเมท]": "อัตราแอตทริบิวต์ 150%, 2 ช่องหินคุณลักษณะ (AT)",
            "ส่วนรองเท้า - รองเท้าแห่งสี่สัตว์เทพ [ปกติ -> อัลติเมท]": "อัตราแอตทริบิวต์ 150%, 2 ช่องหินคุณลักษณะ (MS/FS)",
        },
        "pieces": (
            [make_piece(i, "ส่วนหัว", g) for i, g in zip(range(48006, 48011), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(i, "เสื้อคลุม", g) for i, g in zip(range(48011, 48016), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(i, "เสื้อ", g) for i, g in zip(range(48016, 48021), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(i, "กางเกง", g) for i, g in zip(range(48021, 48026), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(i, "ถุงมือ", g) for i, g in zip(range(48026, 48031), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(i, "รองเท้า", g) for i, g in zip(range(48031, 48036), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])]
        ),
        "upgrade_table": build_upgrade_rows([48010, 48015, 48020, 48025]),
        "upgrade_label": "ตารางเสริมแกร่งเซ็ต [อัลติเมท] +1 ถึง +10 (ดอลฟิน DATS)",
    },
    {
        "id": "set_digimon_kaiser_mdg",
        "name": "ชุดเซ็ตดิจิมอนไกเซอร์ & ร่างชิน (Digimon Kaiser MDG: ไดสุเกะ / ทาเครุ / มิยาโกะ)",
        "type": "ชุดเซ็ตเอนด์เกม (6 ชิ้น x ปกติ & (ชิน) + ตีบวก 0~15)",
        "dungeon": "ห้องแล็บดิจิมอนไกเซอร์ (Kaiser's Lab / MDG)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47365),
        "desc": "ชุดเซ็ตสายความกล้าหาญ/ความหวัง/ความรัก จากดันเจี้ยนดิจิมอนไกเซอร์ (MDG) มีทั้งเวอร์ชันมาตรฐาน (47359-47388) และเวอร์ชันปลุกพลัง (ชิน) (47365-47394) ตีบวกได้สูงสุด +15 ทั้งเซ็ต",
        "source": "ดรอปและแลกเปลี่ยนจากดันเจี้ยนดิจิมอนไกเซอร์ + ตีบวกที่ NPC ดอลฟิน",
        "set_bonus": "ไดสุเกะ(ความกล้า): 4ชิ้น CT+20%/CD+20%/HT+1000 | 6ชิ้น AT+2000/CD+30%/AS+5% || ทาเครุ(ความหวัง): 4ชิ้น EXP+1000%/HP+3000/HT+1500 | 6ชิ้น EXP+2000%/AT+3000/Skill+70% || มิยาโกะ(ความรัก): 4ชิ้น Skill+40%/HP+4500/-SkillDMG | 6ชิ้น Skill+50%/HT+1000/ลดDmg 30%",
        "bis_options": "แนะนำเซ็ต (ชิน) ไดสุเกะ สำหรับสายตีปกติ/AS/CD หรือ (ชิน) ทาเครุ สำหรับสายสกิล/ฟาร์ม EXP +2000%",
        "stats": {
            "ส่วนหัว (CT & CD)": "ปกติ +0: CT+5% | (ชิน) +0: CT+10% | ตีบวก +15: CT+15%~25%, CD+10%~40%",
            "ประดับไหล่/กระเป๋า (HT & AT)": "ปกติ +0: HT+500 | (ชิน) +0: HT+1,000 | ตีบวก +15: HT+2,000, AT+1,500",
            "เสื้อ (HP & DE)": "เพิ่ม Max HP & DE มหาศาลถึง +15",
            "กางเกง (DS & Skill DMG%)": "เพิ่ม Max DS & Skill Damage %",
            "ถุงมือ/แส้ (AT & Attack Speed%)": "เพิ่ม AT และ Attack Speed %",
            "รองเท้า (MS% & Friendliness & EXP%)": "เพิ่ม MS 20~30%, FS+30, EXP +1000~2000%",
        },
        "pieces": (
            [make_piece(i, s, "ไกเซอร์-ไดสุเกะ") for i, s in zip(range(47359, 47365), ["ส่วนหัว", "ประดับ/กระเป๋า", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "(ชิน) ไดสุเกะ") for i, s in zip(range(47365, 47371), ["ส่วนหัว", "ประดับ/กระเป๋า", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "ไกเซอร์-ทาเครุ") for i, s in zip(range(47371, 47377), ["ส่วนหัว", "ประดับ/กระเป๋า", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "(ชิน) ทาเครุ") for i, s in zip(range(47377, 47383), ["ส่วนหัว", "ประดับ/กระเป๋า", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "ไกเซอร์-มิยาโกะ") for i, s in zip(range(47383, 47389), ["ส่วนหัว", "ประดับ/กระเป๋า", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "(ชิน) มิยาโกะ") for i, s in zip(range(47389, 47395), ["ส่วนหัว", "ประดับ/กระเป๋า", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])]
        ),
        "upgrade_table": build_upgrade_rows([47365, 47366, 47367, 47368, 47369, 47370]),
        "upgrade_label": "ตารางเสริมแกร่งชุด (ชิน) ไดสุเกะ +1 ถึง +15 (ข้อมูลจริงจากเกม)",
    },
    {
        "id": "set_frontier_spirits",
        "name": "ชุดเซ็ตสปิริตแห่งฟรอนเทียร์ 5 ธาตุ (Frontier Spirit Sets & Event Spirit)",
        "type": "ชุดเซ็ตเอนด์เกมท็อปเซิร์ฟ (6 ชิ้น x 5 ธาตุ + ตีบวก 0~15)",
        "dungeon": "ดันเจี้ยนฟรอนเทียร์ / หุบเขาสปิริต (Digimon Frontier)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47640),
        "desc": "ชุดเกราะแห่งสปิริตทั้ง 5 ธาตุ (ไฟ, แสง, น้ำแข็ง, ลม, สายฟ้า) ครบชุด 6 ชิ้นต่อธาตุ (หมวกเกราะ, เครื่องประดับ, เสื้อ, กางเกง, ถุงมือ, รองเท้า) สามารถตีบวกได้ +0 ถึง +15 พร้อมโบนัสเซ็ต Final Damage +25% และโบนัสธาตุเฉพาะตัว!",
        "source": "ดันเจี้ยน Digimon Frontier + อีเวนต์สปิริต / ตีบวกที่ NPC ดอลฟิน",
        "set_bonus": "4 ชิ้น (ทุกธาตุ): Final Damage +25%, HP +4,500, HT +1,000, ลดดาเมจ -30%, ลดสกิล -20% || 6 ชิ้น: ไฟ (HP+4000, DS+4000) | แสง (HT+7000, CT+30%) | น้ำแข็ง (HT+3000, CT+70%) | ลม (AT+4000, AS+5%) | สายฟ้า (EXP+4000%, AS+3%)",
        "bis_options": "ลม (Wind): AT+4000 AS+5% แรงสุดสำหรับ DPS | น้ำแข็ง/แสง: สาย HT/CT สูงสุดสำหรับดันยากมาก",
        "pieces": (
            [make_piece(i, s, "ธาตุไฟ") for i, s in zip(range(47640, 47646), ["ส่วนหัว", "ประดับ", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "ธาตุแสง") for i, s in zip(range(47646, 47652), ["ส่วนหัว", "ประดับ", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "ธาตุน้ำแข็ง") for i, s in zip(range(47652, 47658), ["ส่วนหัว", "ประดับ", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "ธาตุลม") for i, s in zip(range(47658, 47664), ["ส่วนหัว", "ประดับ", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])] +
            [make_piece(i, s, "ธาตุสายฟ้า") for i, s in zip(range(47664, 47670), ["ส่วนหัว", "ประดับ", "เสื้อ", "กางเกง", "ถุงมือ", "รองเท้า"])]
        ),
        "upgrade_table": build_upgrade_rows([47640, 47641, 47642, 47643, 47644, 47645]),
        "upgrade_label": "ตารางเสริมแกร่งชุดสปิริต +1 ถึง +15 (ทุกธาตุได้ค่าหลักเท่ากัน)",
    },
    {
        "id": "set_infinite_boundless",
        "name": "ชุดเกราะ & ประดับแห่งอนันต์ (Boundless / Infinite Set: ต่ำสุด -> สูง)",
        "type": "ชุดเซ็ตดิจิมอนอารีน่า (เสื้อ/กางเกง/ถุงมือ + แหวน/สร้อย/ต่างหู)",
        "dungeon": "ดิจิมอนอารีน่า (Digimon Arena / Infinite Battle)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(6580),
        "desc": "ชุดสวมใส่จากระบบอารีน่าการต่อสู้แห่งอนันต์ สามารถแลกและอัปเกรดระดับขึ้นเป็นขั้นๆ ตั้งแต่ ระดับต่ำสุด -> ต่ำ -> กลาง -> สูง (Advanced) ครบทั้งชุดเสื้อผ้าและเครื่องประดับ",
        "source": "แลกเปลี่ยนด้วยเหรียญ/แต้มอารีน่า ที่ NPC ดิจิทามะมอน ศูนย์บัญชาการ DATS",
        "stats": {
            "เสื้อแห่งอนันต์ (ต่ำสุด-สูง)": "เพิ่ม Tamer HP +300~800, ช่องใส่หิน 3 ช่อง (แอตทริบิวต์ 100%)",
            "กางเกงแห่งอนันต์ (ต่ำสุด-สูง)": "เพิ่ม Tamer DE, ช่องใส่หิน 2-3 ช่อง",
            "ถุงมือแห่งอนันต์ (ต่ำสุด-สูง)": "เพิ่ม Tamer AT, ช่องใส่หิน 2 ช่อง",
            "เครื่องประดับแห่งอนันต์ (ระดับสูง)": "4 ออปชั่นเต็ม (ไม่สามารถใช้หินเปลี่ยนจำนวนช่องได้)",
        },
        "pieces": (
            [make_piece(i, s, g) for g, ids in [
                ("ระดับต่ำสุด", [6571, 6572, 6573, 6559, 6560, 6561]),
                ("ระดับต่ำ", [6574, 6575, 6576, 6562, 6563, 6564]),
                ("ระดับกลาง", [6577, 6578, 6579, 6565, 6566, 6567]),
                ("ระดับสูง", [6580, 6581, 6582, 6568, 6569, 6570]),
            ] for i, s in zip(ids, ["เสื้อ", "กางเกง", "ถุงมือ", "แหวน", "สร้อยคอ", "ต่างหู"])]
        ),
    },
    {
        "id": "set_nanomon_desert",
        "name": "ชุดเซ็ตทะเลทราย & ดันเจี้ยนนาโนมอน (Nanomon & Desert Shiny Set)",
        "type": "ชุดเซ็ตเริ่มต้น-กลาง (เสื้อผ้า + ประดับนาโนมอน)",
        "dungeon": "ทวีปเซิร์ฟเวอร์ ทะเลทราย & เขาวงกตนาโนมอน",
        "duration": "60 วัน / ถาวร",
        "icon": client_icon(11022),
        "desc": "ชุดสวมใส่ระดับเริ่มต้น-กลางที่ผู้เล่นทุกคนนิยมใช้ช่วงฟาร์มทวีปเซิร์ฟเวอร์ แลกได้ด้วยเหรียญทะเลทรายส่องแสงกับพ่อมดมอน (Wizardmon) และดรอปจากเขาวงกตนาโนมอน",
        "source": "แลกเหรียญ Shiny Desert Coin ที่พ่อมดมอน / ดรอปในดันเจี้ยนนาโนมอน (Hero)",
        "pieces": [
            make_piece(11021, "ถุงมือ", "60 วัน", "AT เพิ่มขึ้น, แอตทริบิวต์ 115%"),
            make_piece(11022, "รองเท้า", "60 วัน", "MS +30%, แอตทริบิวต์ 115%"),
            make_piece(45025, "แหวน", "ทะเลทราย"),
            make_piece(45028, "แหวน", "ทะเลทราย 4 ช่อง"),
            make_piece(47065, "สร้อยคอ", "นาโนมอน 3 ช่อง"),
            make_piece(47066, "สร้อยคอ", "นาโนมอนเปล่งประกาย 4 ช่อง"),
            make_piece(47245, "ต่างหู", "นาโนมอน 3 ช่อง"),
            make_piece(47246, "ต่างหู", "นาโนมอนเปล่งประกาย 4 ช่อง"),
        ],
    },
    {
        "id": "set_dats_arena_event",
        "name": "ชุดเซ็ตสมาชิก DATS, อารีน่าคุณสมบัติ & สปิริตกิจกรรม (DATS & Arena Sets)",
        "type": "ชุดเซ็ตภารกิจ / กิจกรรม (30 วัน / ถาวร)",
        "dungeon": "ศูนย์บัญชาการ DATS / อารีน่าคุณสมบัติ",
        "duration": "30 วัน / กิจกรรม",
        "icon": client_icon(151529),
        "desc": "ชุดอุปกรณ์ว่าที่สมาชิก DATS / สมาชิก DATS เต็มรูปแบบ (151516-151534), เซ็ตอารีน่าคุณสมบัติ (152211-152216), และเซ็ตสปิริตกิจกรรม 4 ตัว (อัลบอร์มอน, ชัคมอน, ลานามอน, แฟรี่มอน)",
        "source": "ภารกิจสมาชิก DATS / อารีน่าคุณสมบัติ / กิจกรรมพิเศษ",
        "pieces": (
            [make_piece(i, s, "ว่าที่ DATS") for i, s in zip([151516, 151517, 151518, 151519, 151520, 151521], ["ส่วนหัว", "ประดับ", "เสื้อ", "กางเกง", "รองเท้า", "ถุงมือ"])] +
            [make_piece(i, s, "สมาชิก DATS") for i, s in zip([151529, 151530, 151531, 151532, 151533, 151534], ["ส่วนหัว", "ประดับ", "เสื้อ", "กางเกง", "รองเท้า", "ถุงมือ"])] +
            [make_piece(i, s, "อารีน่าคุณสมบัติ") for i, s in zip([152211, 152212, 152213, 152214, 152215, 152216], ["ส่วนหัว", "ประดับ", "เสื้อ", "กางเกง", "รองเท้า", "ถุงมือ"])] +
            [make_piece(i, "ส่วนหัว", "กิจกรรมสปิริต") for i in [160358, 160365, 160372, 160379]] +
            [make_piece(i, "ถุงมือ", "กิจกรรมสปิริต") for i in [160362, 160369, 160376, 160383]] +
            [make_piece(i, "รองเท้า", "กิจกรรมสปิริต") for i in [160363, 160370, 160377, 160384]]
        ),
    },
]
categories.append({
    "id": "set_clothing",
    "name": "เซ็ตดันเจี้ยน 6 ชิ้น & โบนัสเซ็ต (Dungeon Set Effect)",
    "desc": "ชุดเซ็ตสวมใส่ 6 ชิ้นที่มีเอฟเฟกต์เซ็ตและระบบอัปเกรดตีบวก +1 ถึง +15 ได้แก่ เซ็ต 4 สัตว์เทพ & ฟานลอนมอน, เซ็ตดิจิมอนไกเซอร์ & ร่างชิน, เซ็ตสปิริต 5 ธาตุ, เซ็ตหอคอยอนันต์, เซ็ตทะเลทราย, และเซ็ต DATS/อารีน่า",
    "icon": "/images/ui/ui_equipment.png",
    "items": set_items,
})

# =========================================================================
# CAT 2: ส่วนหัว (Headgear)
# =========================================================================
head_items = [
    {
        "id": "head_sovereign_all",
        "name": "มงกุฎฟานลอนมอน 5 เกรด & เครื่องประดับศีรษะ 4 สัตว์เทพ",
        "type": "ส่วนหัว (Head)",
        "duration": "ถาวร / 30 วัน",
        "icon": client_icon(48010),
        "desc": "รวมหมวกและเครื่องประดับหัวระดับบอส: มงกุฎฟานลอนมอน [ปกติ -> อัลติเมท] (48006-48010) และผ้าโพกหัว/เครื่องประดับ 4 สัตว์เทพจากดันเจี้ยน ระดับ Hard Mode (เชนวู/ซูเซ/ไบฟู/จินลอน)",
        "source": "บอสเรด 4 สัตว์เทพ Hard Mode / ดอลฟิน DATS",
        "pieces": (
            [make_piece(i, "ส่วนหัว", g) for i, g in zip(range(48006, 48011), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [
                make_piece(75633, "ส่วนหัว", "เชนวูมอน 30D"),
                make_piece(75666, "ส่วนหัว", "ซูเซมอน 30D (EXP+200%)"),
                make_piece(75694, "ส่วนหัว", "ไบฟูมอน 30D"),
                make_piece(76112, "ส่วนหัว", "จินลอนมอน 30D"),
            ]
        ),
        "upgrade_table": build_single_upgrade_table(48010),
        "upgrade_label": "ตารางตีบวกมงกุฎฟานลอนมอน [อัลติเมท] +1 ถึง +10",
    },
    {
        "id": "head_headphones_upgrade",
        "name": "เซ็ตชุดหูฟัง & หูฟังแฟชั่น (Headphones Collection +0 ~ +4 & Hazard)",
        "type": "ส่วนหัว / แฟชั่น (Head)",
        "duration": "30 วัน / ถาวร",
        "icon": client_icon(76551),
        "desc": "ครบทุกตระกูลหูฟังในเซิร์ฟไทย: ชุดหูฟังเก่า (+0 ถึง +4), ชุดหูฟัง (+0 ถึง +4), หูฟัง(ปลุกพลัง) (+0 ถึง +4), หูฟังดิจิตอล (+0 ถึง +4), หูฟังดิจิตอลฮาซาร์ด และหูฟังแฟชั่น 4 แบบ",
        "source": "ดันเจี้ยน / กิจกรรม / แคชช็อป / ร้านค้าโยโกฮาม่า",
        "pieces": (
            [make_piece(i, "ส่วนหัว", "หูฟังเก่า") for i in range(76531, 76536)] +
            [make_piece(i, "ส่วนหัว", "หูฟัง") for i in range(76536, 76541)] +
            [make_piece(i, "ส่วนหัว", "ปลุกพลัง") for i in range(76541, 76546)] +
            [make_piece(i, "ส่วนหัว", "ดิจิตอล") for i in range(76546, 76552)] +
            [make_piece(i, "ส่วนหัว", g) for i, g in [(1001, "สีดำ"), (1002, "สีแดง"), (1103, "สีฟ้า"), (1004, "โน้ตดนตรี"), (11010, "โน้ตถาวร")]]
        ),
    },
    {
        "id": "head_hats_masks_fashion",
        "name": "หมวกโซลมอน, หมวกฮาโลวีน, หูแมว, หน้ากากพัมพ์มอน & หมวกกิจกรรม",
        "type": "ส่วนหัว / แฟชั่น (Fashion Headwear)",
        "duration": "1 วัน / 7 วัน / 15 วัน / 30 วัน / ถาวร",
        "icon": client_icon(11016),
        "desc": "หมวกแฟชั่นเพิ่ม EXP และค่าความนิยม เช่น หมวกโซลมอน (1/7/30D), หมวกฮาโลวีนถาวร, หน้ากากสยองขวัญพัมพ์มอน (1/7/30D), ที่คาดผมหูแมว/กระต่าย/ดาว/ปีศาจ, หมวกหมี 4 สี และหมวกซานต้า",
        "source": "กิจกรรมฮาโลวีน / คริสต์มาส / แคชช็อป / สุ่มไอเทม",
        "pieces": [
            make_piece(1601, "ส่วนหัว", "1 วัน"),
            make_piece(1701, "ส่วนหัว", "7 วัน"),
            make_piece(1901, "ส่วนหัว", "30 วัน"),
            make_piece(11016, "ส่วนหัว", "ถาวร"),
            make_piece(129729, "ส่วนหัว", "1 วัน"),
            make_piece(128619, "ส่วนหัว", "7 วัน"),
            make_piece(129749, "ส่วนหัว", "30 วัน"),
            make_piece(9412, "ส่วนหัว", "หูแมว 15D"),
            make_piece(9446, "ส่วนหัว", "ดาว 15D"),
            make_piece(11009, "ส่วนหัว", "กระต่ายถาวร"),
            make_piece(71576, "ส่วนหัว", "เขาปีศาจ 15D"),
            make_piece(11011, "ส่วนหัว", "หมีน้ำตาล"),
            make_piece(11014, "ส่วนหัว", "แพนด้า"),
            make_piece(129173, "ส่วนหัว", "ซานต้า 15D"),
            make_piece(10200, "ส่วนหัว", "ทูโทน 30D"),
            make_piece(10213, "ส่วนหัว", "อัครสาวก 30D"),
        ],
    },
]
categories.append({
    "id": "head",
    "name": "ส่วนหัว (Headgear)",
    "desc": "หมวก มงกุฎ หูฟัง และเครื่องประดับศีรษะทั้งหมดในเซิร์ฟเวอร์ไทย รวมถึงหูฟังตีบวกทุกขั้น +0 ถึง +4 และหูฟังดิจิตอลฮาซาร์ด",
    "icon": "/images/ui/slots/slot_head.png",
    "items": head_items,
})

# =========================================================================
# CAT 3: แว่นตา (Goggles & Eyewear)
# =========================================================================
# Collect Adventure Goggles dual-stat variants dynamically from item_catalog!
adv_std_ids = list(range(10539, 10555))
adv_dual_items = sorted(
    [x for x in raw_catalog if x.get("category") == "Hat accessory" and "แว่นนิรภัยแอดเวนเจอร์" in (x.get("name") or "") and "[" in (x.get("name") or "")],
    key=lambda x: x["id"],
)

# Summarize each dual stat family cleanly and expose representatives + all levels for core ones
kaiser_goggles_ids = list(range(47541, 47551)) + list(range(47560, 47570)) + list(range(47579, 47589)) + list(range(47598, 47608)) + list(range(47617, 47627))

goggles_items = [
    {
        "id": "goggles_tamer_all_levels",
        "name": "แว่นตาของเทมเมอร์ (Tamer's Goggles - ครบทุกเลเวล Lv.1 ~ 15 & ที่สมบูรณ์)",
        "type": "แว่นตาอัปเกรด (Lv.1 - Complete)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(76664),
        "desc": "แว่นตาหลักของเทมเมอร์ในเซิร์ฟไทย แสดงครบทั้ง 16 เลเวล (Lv.1 ถึง Lv.15 และ ขั้นสมบูรณ์ [76664]) พร้อมสเตตัสจริงทุกขั้นจากไฟล์ไคลเอนต์",
        "source": "เควสหลัก & อัปเกรดด้วย Data of Goggle ที่ NPC ดิจิทามะมอน/นากาจิมะ",
        "pieces": [make_piece(i, "แว่นตา", f"Lv.{idx}" if idx <= 15 else "ขั้นสมบูรณ์") for idx, i in enumerate(range(76649, 76665), 1)],
    },
    {
        "id": "goggles_kaiser_all_levels",
        "name": "แว่นตาของดิจิมอนไกเซอร์ (Kaiser's Goggles - ครบ 5 สาย x 10 เลเวล = 50 ชิ้น)",
        "type": "แว่นตาเอนด์เกม (HT / EV / CT / HP / AT)",
        "dungeon": "ห้องแล็บดิจิมอนไกเซอร์ (Kaiser's Lab)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47550),
        "desc": "แว่นตาของดิจิมอนไกเซอร์ครบทั้ง 5 สายสเตตัส (HT, EV, CT, HP, AT) แต่ละสายแสดงครบ Lv.1 ถึง Lv.10 รวมทั้งหมด 50 ชิ้น บวกทั้ง Skill Damage % และสเตตัสเฉพาะสาย!",
        "source": "ดรอปวัตถุดิบและอัปเกรดจากดันเจี้ยนห้องแล็บดิจิมอนไกเซอร์",
        "bis_options": "สาย [HT] Lv.10 (Skill DMG +20%, HT +3,000) และ สาย [AT] Lv.10 (Skill DMG +20%, AT +4,000)",
        "pieces": [make_piece(i, "แว่นไกเซอร์", re.search(r"\[(HT|EV|CT|HP|AT)\]", get_name(i)).group(1) if re.search(r"\[(HT|EV|CT|HP|AT)\]", get_name(i)) else "") for i in kaiser_goggles_ids],
    },
    {
        "id": "goggles_adventure_std_dual",
        "name": "แว่นนิรภัยแอดเวนเจอร์ (Adventure Goggles รุ่นปกติ & รุ่น 2 สเตตัสคู่ [HT/AT, CT/HP ฯลฯ])",
        "type": "แว่นตาอัปเกรด 2 สเตตัส (Lv.0 - Complete)",
        "dungeon": "ดันเจี้ยน 4 สัตว์เทพ / ฟานลอนมอน / Adventure",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(15117),
        "desc": f"ครบทั้งรุ่นปกติ 16 ขั้น (10539-10554) และรุ่นสเตตัสคู่ที่ถอดจากไฟล์เกมเซิร์ฟไทยทั้งหมด {len(adv_dual_items)} รายการ (รวมสาย [HT/AT], [HT/CT], [HT/HP], [CT/AT], [HP/AT], [AT/AT] ตั้งแต่ Lv.1 ถึง ขั้นสมบูรณ์!)",
        "source": "ระบบคราฟต์และอัปเกรด Adventure Goggles (แสดงตัวอย่างรุ่น Lv.1 / Lv.10 / ขั้นสมบูรณ์ ของทุกสายหลัก)",
        "bis_options": "ขั้นสมบูรณ์ [HT/AT]: Skill DMG +10%, HT +750, AT +1,000 | [AT/AT] หรือ [CT/AT] สำหรับสายทำดาเมจสูงสุด",
        "pieces": (
            [make_piece(i, "แอดเวนเจอร์ปกติ", f"Lv.{idx}" if idx <= 15 else "สมบูรณ์") for idx, i in enumerate(adv_std_ids, 1)] +
            [make_piece(x["id"], "แอดเวนเจอร์ 2 สาย", "สายคู่") for x in adv_dual_items if any(k in get_name(x["id"]) for k in ["Lv 1 ", "Lv 5 ", "Lv 10 ", "Lv 15 ", "สมบูรณ์"])]
        ),
    },
    {
        "id": "goggles_safety_digital_hazard",
        "name": "แว่นตานิรภัยเก่า / ปลุกพลัง / ดิจิตอล / ดิจิตอลฮาซาร์ด (+0 ~ +4)",
        "type": "แว่นตาพิเศษ (30 วัน)",
        "duration": "30 วัน",
        "icon": client_icon(76520),
        "desc": "แว่นตานิรภัยยุคคลาสสิกและซีรีส์ดิจิตอลครบทุกขั้นตีบวก +0 ถึง +4 ทั้ง 4 ระดับ จนถึง แว่นตาดิจิตอลฮาซาร์ด [76520] (AT +250, EXP +30%)",
        "source": "กิจกรรม / แคชช็อป / ดันเจี้ยน",
        "pieces": [make_piece(i, "แว่นตานิรภัย", "ฮาซาร์ด" if i == 76520 else "") for i in range(76500, 76521)],
    },
    {
        "id": "goggles_fashion_sunglasses",
        "name": "แว่นตาแฟชั่น & แว่นกันแดดสีดำสุดเท่ (Fashion Eyewear)",
        "type": "แว่นตา / แฟชั่น (Fashion)",
        "duration": "7 วัน / ถาวร",
        "icon": client_icon(18352),
        "desc": "แว่นตากันแดดสีดำสุดเท่ (18352: Tamer AT +200, EXP +100%), แว่นเด็กเนิร์ด, แว่นกันแดด และแว่นภูมิฐาน",
        "source": "กิจกรรม / แคชช็อป",
        "pieces": [make_piece(i, "แฟชั่น") for i in [18352, 11001, 11002, 11015]],
    },
]
categories.append({
    "id": "goggles",
    "name": "แว่นตา (Goggles & Eyewear)",
    "desc": "แว่นตาเทมเมอร์ Lv.1-สมบูรณ์, แว่นไกเซอร์ 5 สาย Lv.1-10 (50 ชิ้น), แว่นนิรภัยแอดเวนเจอร์สายคู่, แว่นตานิรภัย/ดิจิตอลฮาซาร์ด +0~+4 และแว่นแฟชั่น",
    "icon": "/images/ui/slots/slot_glasses.png",
    "items": goggles_items,
})

# =========================================================================
# CAT 4: เสื้อ (Tops)
# =========================================================================
top_items = [
    {
        "id": "top_endgame_sovereign_arena",
        "name": "เสื้อเกราะเชนวูมอน 5 เกรด, เสื้อฮู้ด 4 สัตว์เทพ, เสื้อขั้นสูงอารีน่า & เสื้ออนันต์",
        "type": "เสื้อ (Top)",
        "duration": "ถาวร / 30 วัน",
        "icon": client_icon(48020),
        "desc": "รวมเสื้อท็อปสาย HP/DS/Attribute: เกราะเชนวูมอน 5 เกรด (48016-48020), เสื้อยืดขั้นสูงไร้ขีดจำกัด [30D], เสื้อฮู้ด 4 สัตว์เทพ (30D), เสื้ออนันต์ 4 ระดับ และเสื้ออารีน่า/DATS",
        "source": "ดันเจี้ยน 4 สัตว์เทพ / ดิจิมอนอารีน่า / ดอลฟิน DATS",
        "pieces": (
            [make_piece(i, "เสื้อเกราะ", g) for i, g in zip(range(48016, 48021), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(i, "เสื้อฮู้ด 4 เทพ") for i in [75635, 75668, 75696, 76114]] +
            [make_piece(i, "เสื้ออนันต์") for i in [6571, 6574, 6577, 6580]] +
            [make_piece(i, "อารีน่า / DATS") for i in [10215, 151518, 151531, 152213]]
        ),
        "upgrade_table": build_single_upgrade_table(48020),
        "upgrade_label": "ตารางตีบวกเกราะเชนวูมอน [อัลติเมท] +1 ถึง +10",
    },
    {
        "id": "top_standard_fashion",
        "name": "เสื้อยืดฝึกหัด & เสื้อแฟชั่นทั้งหมด (Standard T-Shirts & Hoodies)",
        "type": "เสื้อ (Top)",
        "duration": "1-30 วัน / กิจกรรม",
        "icon": client_icon(2004),
        "desc": "เสื้อยืดลายทหาร, สกรีนลาย, เสื้อฟุตบอล, เสื้อยืดฝึกหัด และเสื้อฮู้ดสีดำ/แดง/ชมพู",
        "source": "NPC คุณแม่ของโซระ โยโกฮาม่า / แคชช็อป",
        "pieces": [make_piece(i, "เสื้อ") for i in [2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 10096]],
    },
]
categories.append({
    "id": "top",
    "name": "เสื้อ (Tops)",
    "desc": "เสื้อเกราะ 4 สัตว์เทพ 5 เกรด, เสื้อฮู้ด 4 สัตว์เทพ, เสื้ออนันต์, เสื้ออารีน่า/DATS และเสื้อแฟชั่น",
    "icon": "/images/ui/slots/slot_top.png",
    "items": top_items,
})

# =========================================================================
# CAT 5: กางเกง (Bottoms)
# =========================================================================
bottom_items = [
    {
        "id": "bottom_sovereign_and_beasts",
        "name": "กางเกงจินลอนมอน 5 เกรด, กางเกง 4 สัตว์เทพ, กางเกงอนันต์ & กางเกงแฟชั่น",
        "type": "กางเกง (Bottom)",
        "duration": "ถาวร / 30 วัน",
        "icon": client_icon(48025),
        "desc": "กางเกงสายป้องกัน (DE) และความแม่นยำ (HT) ครบทุกตระกูล: กางเกงจินลอนมอน 5 เกรด (48021-48025), กางเกง 4 สัตว์เทพ 30D, กางเกงอนันต์ 4 ระดับ, กางเกงอารีน่า/DATS, กางเกงอากูมอน และยีนส์/ขาสั้น",
        "source": "ดันเจี้ยน 4 สัตว์เทพ / อารีน่า / NPC ร้านค้า / แคชช็อป",
        "pieces": (
            [make_piece(i, "กางเกง", g) for i, g in zip(range(48021, 48026), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(i, "กางเกง 4 เทพ") for i in [75636, 75669, 75697, 76115]] +
            [make_piece(i, "กางเกงอนันต์") for i in [6572, 6575, 6578, 6581]] +
            [make_piece(i, "อารีน่า/DATS/แฟชั่น") for i in [151519, 151532, 152214, 10097, 3001, 3002, 3003, 3004]]
        ),
        "upgrade_table": build_single_upgrade_table(48025),
        "upgrade_label": "ตารางตีบวกกางเกงจินลอนมอน [อัลติเมท] +1 ถึง +10",
    },
]
categories.append({
    "id": "bottom",
    "name": "กางเกง (Bottoms)",
    "desc": "กางเกงสาย DE/HT ครบทั้ง 4 สัตว์เทพ 5 เกรด, กางเกงอนันต์ 4 ระดับ, อารีน่า/DATS และยีนส์แฟชั่น",
    "icon": "/images/ui/slots/slot_bottom.png",
    "items": bottom_items,
})

# =========================================================================
# CAT 6: ถุงมือ (Gloves)
# =========================================================================
gloves_items = [
    {
        "id": "gloves_endgame_all",
        "name": "สนับมือไบฟูมอน 5 เกรด, ถุงมือ 4 สัตว์เทพ, ถุงมืออนันต์ & ช่อดอกไม้อันเจิดจรัส",
        "type": "ถุงมือ (Gloves)",
        "duration": "ถาวร / 30 วัน",
        "icon": client_icon(48030),
        "desc": "อุปกรณ์เพิ่มพลังโจมตีเทมเมอร์ (Tamer AT): สนับมือไบฟูมอน 5 เกรด (48026-48030), ถุงมือ 4 สัตว์เทพปกติ/ชั้นดี (รอยแผล/เปลวไฟ/เหล็กดำ/สายฟ้า), ช่อดอกไม้อันเจิดจรัส [AT +700 / HP +1500 / SCD +10% & EXP +1000%], ถุงมืออนันต์ 4 ระดับ และถุงมือทะเลทราย 60 วัน",
        "source": "บอสเรด 4 สัตว์เทพ / อารีน่า / กิจกรรมวันครบรอบ",
        "pieces": (
            [make_piece(i, "ถุงมือ", g) for i, g in zip(range(48026, 48031), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(i, "ช่อดอกไม้อันเจิดจรัส", g) for i, g in [(153088, "AT+700"), (153089, "HP+1500"), (153090, "SCD+10%")]] +
            [make_piece(i, "4 เทพบอสเรด") for i in [75309, 75310, 75360, 75361, 75389, 75390, 75422, 75423]] +
            [make_piece(i, "4 เทพ 30D") for i in [75637, 75670, 75698, 76116]] +
            [make_piece(i, "ถุงมืออนันต์") for i in [6573, 6576, 6579, 6582]] +
            [make_piece(11021, "ทะเลทราย 60D")]
        ),
    },
    {
        "id": "gloves_digisoul_fashion",
        "name": "ถุงมือดิจิโซล 6 สี, ถุงมืออากูมอน, วารุมอนซาเอมอน & DATS/อารีน่า",
        "type": "ถุงมือ (Gloves)",
        "duration": "1-30 วัน / กิจกรรม",
        "icon": client_icon(64401),
        "desc": "ถุงมือดิจิโซลครบ 6 สี (แดง, ฟ้า, เขียว, เหลือง, ดำ, ขาว), ถุงมืออากูมอน, ถุงมือวารุมอนซาเอมอน (ฮาโลวีน), ถุงมือครบรอบ 7 ปี และถุงมือ DATS/อารีน่า",
        "source": "แคชช็อป / กิจกรรม / ดอลฟิน",
        "pieces": [make_piece(i, "ถุงมือ") for i in [64401, 64402, 64403, 64404, 64405, 64406, 10098, 129750, 129221, 151521, 151534, 152216, 160311]],
    },
]
categories.append({
    "id": "gloves",
    "name": "ถุงมือ (Gloves)",
    "desc": "สนับมือไบฟูมอน 5 เกรด, ถุงมือ 4 สัตว์เทพ, ช่อดอกไม้อันเจิดจรัส, ถุงมืออนันต์, ถุงมือดิจิโซล 6 สี และถุงมือแฟชั่น",
    "icon": "/images/ui/slots/slot_gloves.png",
    "items": gloves_items,
})

# =========================================================================
# CAT 7: รองเท้า (Shoes)
# =========================================================================
shoes_items = [
    {
        "id": "shoes_all_collection",
        "name": "รองเท้าแห่งสี่สัตว์เทพ 5 เกรด, รองเท้าทะเลทราย 60D, รองเท้าลมกรด & รองเท้าผ้าใบ/แฟชั่น",
        "type": "รองเท้า (Shoes)",
        "duration": "ถาวร / 60 วัน / 30 วัน",
        "icon": client_icon(48035),
        "desc": "รองเท้าเพิ่มความเร็วในการเคลื่อนที่ (MS +30%) และช่องหินคุณลักษณะรองเท้า ครบทั้ง รองเท้าแห่งสี่สัตว์เทพ 5 เกรด (48031-48035), รองเท้าทะเลทรายเปล่งประกาย 60 วัน (11022), รองเท้าลมกรด (15004), แองเจมอนวิง (15100), รองเท้าอารีน่า/DATS และรองเท้าผ้าใบ/แตะ/วิซาร์มอน",
        "source": "บอสเรด / พ่อมดมอนทะเลทราย / ดอลฟิน DATS / ร้านค้า / แคชช็อป",
        "pieces": (
            [make_piece(i, "รองเท้า 4 เทพ", g) for i, g in zip(range(48031, 48036), ["ปกติ", "แรร์", "ยูนีค", "เลเจนด์", "อัลติเมท"])] +
            [make_piece(11022, "ทะเลทราย 60D")] +
            [make_piece(i, "DATS / อารีน่า") for i in [151520, 151533, 152215]] +
            [make_piece(i, "รองเท้าพิเศษ/ผ้าใบ/แตะ") for i in [15004, 15100, 4801, 4802, 4805, 4806, 15001, 10099, 129753, 10131, 10191, 10217, 160312]]
        ),
    },
]
categories.append({
    "id": "shoes",
    "name": "รองเท้า (Shoes)",
    "desc": "รองเท้าสี่สัตว์เทพ 5 เกรด [48031-48035], รองเท้าทะเลทรายส่องแสง 60D, รองเท้าลมกรด, แองเจมอนวิง และรองเท้าแฟชั่นทุกคู่",
    "icon": "/images/ui/slots/slot_shoes.png",
    "items": shoes_items,
})

# =========================================================================
# CAT 8: แหวน (Rings)
# =========================================================================
rings_items = [
    {
        "id": "ring_miracle_all_levels",
        "name": "แหวนแห่งปาฏิหาริย์ (Miracle Ring - Lv.1 ~ Lv.10 & ระดับพิเศษ)",
        "type": "แหวนอัปเกรด (Lv.1 - Special)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47020),
        "desc": "แหวนปาฏิหาริย์ของแมกนามอน แสดงครบทุกเลเวลตั้งแต่ Lv.1 ถึง Lv.10 และระดับพิเศษ (5 ออปชั่น) สเตตัสจาก accoption.bin (100% Digitary Power; 200% คูณสอง!)",
        "source": "แลกตั๋วปาฏิหาริย์ที่ NPC แมกนามอน (ศูนย์บัญชาการ DATS)",
        "bis_options": "AT / AT / Basic Att / Basic Att (หรือ AT / AT / HP / CT / Skill)",
        "max_values": "200% Digitary Power (ระดับพิเศษ): AT +600, SK +800, HP +1,600, DS +1,600, DE +50, CT +10%, Att +10%",
        "pieces": [make_piece(i, "แหวน", f"Lv.{idx}" if idx <= 10 else "พิเศษ (5 ช่อง)") for idx, i in enumerate(range(47010, 47021), 1)] + [make_piece(47043, "แหวน", "พิเศษ 5 ออฟชั่น")],
    },
    {
        "id": "ring_fanglongmon_all_levels",
        "name": "แหวนศักดิ์สิทธิ์ของฟานลองมอน (Fanglongmon Ancient/Sacred Ring - Lv.1 ~ Lv.10)",
        "type": "แหวนเอนด์เกม (Lv.1 - Lv.10)",
        "dungeon": "ดันเจี้ยนฟานลอนมอน (Fanglongmon Dungeon)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(75524),
        "desc": "แหวนศักดิ์สิทธิ์ของฟานลอนมอน แสดงครบทุกเลเวล Lv.1 ถึง Lv.10 สามารถอัปเกรดเพิ่มเพดานสเตตัสได้เรื่อยๆ ที่ NPC ดิจิทามะมอน",
        "source": "ดรอปจากบอสฟานลอนมอน & คราฟต์อัปเกรดที่ NPC ดิจิทามะมอน",
        "bis_options": "AT / AT / Basic Att / Basic Att (หรือ HP/CT)",
        "max_values": "Lv.10 @ 200% DP: HP +1,920, DS +1,920, AT +720, SK +960, DE +60, CT +12%, Att +12%",
        "pieces": [make_piece(i, "แหวน", f"Lv.{idx}") for idx, i in enumerate(range(75515, 75525), 1)],
    },
    {
        "id": "ring_four_beasts_all_levels",
        "name": "แหวนของสี่สัตว์เทพ & เปล่งประกาย (Four Holy Beasts Ring Lv.1~5 & Radiant Lv.1~5)",
        "type": "แหวนเอนด์เกม (Lv.1 - 5 & Radiant)",
        "dungeon": "ดันเจี้ยน 4 สัตว์เทพ ระดับยาก (Hard Mode)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(76086),
        "desc": "แหวนสี่สัตว์เทพแบบปกติ Lv.1 ถึง Lv.5 และแบบเปล่งประกาย Lv.1 ถึง Lv.5 รวม 10 เลเวล หนึ่งในแหวนที่สเตตัสสูงสุดในเกม",
        "source": "คราฟต์ที่ NPC ดิจิทามะมอน จากวัตถุดิบดัน 4 สัตว์เทพ Hard Mode",
        "max_values": "Radiant Lv.5 @ 200% DP: HP +2,080, DS +2,080, AT +780, SK +1,040, CT +14%, Att +14%",
        "pieces": (
            [make_piece(i, "แหวน 4 เทพ", f"Lv.{idx}") for idx, i in enumerate(range(75615, 75620), 1)] +
            [make_piece(i, "แหวนเปล่งประกาย", f"Radiant Lv.{idx}") for idx, i in enumerate(range(76082, 76087), 1)]
        ),
    },
    {
        "id": "ring_endgame_specials",
        "name": "แหวนซีโร่ยูนิต, อารีน่าเปล่งประกาย, แหวนแห่งความหวัง, ฮาซาร์ด, ปริศนา & อนันต์",
        "type": "แหวนพิเศษ / อีเวนต์ / จัมปิ้ง",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(45055),
        "desc": "รวมแหวนพิเศษทั้งหมดในเซิร์ฟไทย: แหวนซีโร่ยูนิต (5 ช่องคงที่), แหวนอารีน่าที่เปล่งประกาย (5 ช่อง), แหวนแห่งความหวังอันเปล่งประกาย, แหวนดิจิตอลฮาซาร์ด, แหวนปริศนา Lv.1-Max, แหวนจิตวิญญาณซูเซ/พลังงานฟานลอนมอน, แหวน 4 สัตว์เทพเก่า, แหวนควอดคอร์/ทะเลทราย และแหวนอนันต์ 4 ระดับ",
        "source": "อารีน่า / กิจกรรมจัมปิ้ง / บอสเรด 4 สัตว์เทพ / ดาต้าซัมมอน",
        "pieces": (
            [make_piece(i, "แหวนเอนด์เกม", g) for i, g in [
                (45055, "ซีโร่ยูนิต 5 ช่อง"), (47328, "อารีน่าเปล่งประกาย"), (47540, "ความหวังเปล่งประกาย"),
                (45043, "ดิจิตอลฮาซาร์ด 5 ช่อง"), (70229, "จัมปิ้ง"), (151750, "ซูเซ จัมปิ้ง"), (151754, "ฟานลอนมอน จัมปิ้ง")
            ]] +
            [make_piece(i, "แหวนปริศนา", f"Lv.{idx}" if idx <= 5 else "Lv.Max") for idx, i in enumerate(range(151454, 151460), 1)] +
            [make_piece(i, "แหวน 4 เทพเก่า") for i in [47068, 47069, 47088, 47089, 47094, 47095, 47100, 47101]] +
            [make_piece(i, "แหวนคอร์/ทะเลทราย") for i in [45004, 45008, 45012, 45015, 45025, 45028]] +
            [make_piece(i, "แหวนอนันต์") for i in [6559, 6562, 6565, 6568]]
        ),
    },
]
categories.append({
    "id": "rings",
    "name": "แหวน (Rings)",
    "desc": "แหวนทุกซีรีส์ในเซิร์ฟไทยครบทุกเลเวล: แหวนปาฏิหาริย์ Lv.1-พิเศษ, ฟานลองมอน Lv.1-10, 4 สัตว์เทพ Lv.1-5 & เปล่งประกาย, ซีโร่ยูนิต, อารีน่า, แหวนความหวัง, แหวนปริศนา, อนันต์ และควอดคอร์",
    "icon": "/images/ui/slots/slot_ring.png",
    "items": rings_items,
})

# =========================================================================
# CAT 9: สร้อยคอ (Necklaces)
# =========================================================================
necklaces_items = [
    {
        "id": "neck_miracle_all_levels",
        "name": "สร้อยแห่งปาฏิหาริย์ & สร้อยคอปาฏิหาริย์ที่เปล่งประกาย (Miracle Necklace Lv.1~10, Special & Radiant)",
        "type": "สร้อยคออัปเกรด (Lv.1 - Special - Radiant)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47452),
        "desc": "สร้อยคอแห่งปาฏิหาริย์ครบทุกขั้น Lv.1 ถึง Lv.10 + ระดับพิเศษ (47032-47044) และสร้อยคอปาฏิหาริย์ที่เปล่งประกาย [47452] เพิ่มได้ถึง HP%, DE%, AS 30%, CD 60%+",
        "source": "NPC แมกนามอน DATS / กิจกรรม Dark Web",
        "bis_options": "AS (ความเร็วโจมตี) / CD (ความแรงคริ) / AT / Att (หรือ HP / Basic Att)",
        "pieces": (
            [make_piece(i, "สร้อยคอ", f"Lv.{idx}" if idx <= 10 else "พิเศษ") for idx, i in enumerate(range(47032, 47043), 1)] +
            [make_piece(47044, "สร้อยคอ", "พิเศษ 5 ออฟ"), make_piece(47452, "สร้อยคอ", "ปาฏิหาริย์เปล่งประกาย")]
        ),
    },
    {
        "id": "neck_fanglongmon_all_levels",
        "name": "สร้อยศักดิ์สิทธิ์ของฟานลองมอน (Fanglongmon Sacred Necklace Lv.1 ~ Lv.10)",
        "type": "สร้อยคอเอนด์เกม (Lv.1 - Lv.10)",
        "dungeon": "ดันเจี้ยนฟานลอนมอน",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(75534),
        "desc": "สร้อยคอศักดิ์สิทธิ์ของฟานลอนมอนครบทุกขั้น Lv.1 ถึง Lv.10 ให้ AS +30% และ CD +48% ที่ 200% DP",
        "source": "ดรอปบอสฟานลอนมอน & ดิจิทามะมอน",
        "pieces": [make_piece(i, "สร้อยคอ", f"Lv.{idx}") for idx, i in enumerate(range(75525, 75535), 1)],
    },
    {
        "id": "neck_four_beasts_all_levels",
        "name": "สร้อยคอของสี่สัตว์เทพ & เปล่งประกาย (Four Holy Beasts Lv.1~5 & Radiant Lv.1~5)",
        "type": "สร้อยคอเอนด์เกม (Lv.1 - 5 & Radiant)",
        "dungeon": "ดันเจี้ยน 4 สัตว์เทพ Hard Mode",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(76091),
        "desc": "สร้อยคอ 4 สัตว์เทพ Lv.1-5 (75653-75657) และแบบเปล่งประกาย Lv.1-5 (76087-76091) รวม 10 เลเวล ให้ AS +30% และ CD สูงสุด +52% ที่ 200% DP",
        "source": "ดิจิทามะมอน DATS (วัตถุดิบดัน 4 สัตว์เทพ Hard Mode)",
        "pieces": (
            [make_piece(i, "สร้อย 4 เทพ", f"Lv.{idx}") for idx, i in enumerate(range(75653, 75658), 1)] +
            [make_piece(i, "สร้อยเปล่งประกาย", f"Radiant Lv.{idx}") for idx, i in enumerate(range(76087, 76092), 1)]
        ),
    },
    {
        "id": "neck_other_series",
        "name": "สร้อยซีโร่ยูนิต, นาโนมอน, 4 เทพเก่า, ดิจิตอลฮาซาร์ด, ปริศนา, อนันต์ & ควอดคอร์",
        "type": "สร้อยคอพิเศษ / จัมปิ้ง / ดันเจี้ยน",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(45053),
        "desc": "รวมสร้อยคอที่เหลือทั้งหมดในเกมไทย: ซีโร่ยูนิต, ฮาซาร์ด, นาโนมอน, ปริศนา Lv.1-Max, ไบฟู/ฟานลอนมอน จัมปิ้ง, 4 เทพเก่า, ควอดคอร์ และอนันต์ 4 ระดับ",
        "source": "บอสเรด / จัมปิ้ง / เขาวงกตนาโนมอน / อารีน่า",
        "pieces": (
            [make_piece(i, "สร้อยคอ", g) for i, g in [
                (45053, "ซีโร่ยูนิต"), (45044, "ฮาซาร์ด"), (47065, "นาโนมอน 3 ช่อง"), (47066, "นาโนมอนเปล่ง 4 ช่อง"),
                (70230, "จัมปิ้ง"), (151751, "ไบฟู จัมปิ้ง"), (151755, "ฟานลอน จัมปิ้ง")
            ]] +
            [make_piece(i, "สร้อยปริศนา", f"Lv.{idx}" if idx <= 5 else "Lv.Max") for idx, i in enumerate(range(151460, 151466), 1)] +
            [make_piece(i, "สร้อย 4 เทพเก่า") for i in [47070, 47071, 47090, 47091, 47096, 47097, 47102, 47103]] +
            [make_piece(i, "สร้อยคอร์/อนันต์") for i in [47053, 47057, 47061, 47064, 6560, 6563, 6566, 6569]]
        ),
    },
]
categories.append({
    "id": "necklaces",
    "name": "สร้อยคอ (Necklaces)",
    "desc": "สร้อยคอทุกซีรีส์พร้อมสเตตัสจริง: ปาฏิหาริย์ Lv.1-พิเศษ/เปล่งประกาย, ฟานลองมอน Lv.1-10, 4 สัตว์เทพ & เปล่งประกาย, ซีโร่ยูนิต, นาโนมอน, ปริศนา, ควอดคอร์ และอนันต์",
    "icon": "/images/ui/slots/slot_necklace.png",
    "items": necklaces_items,
})

# =========================================================================
# CAT 10: ต่างหู (Earrings)
# =========================================================================
earrings_items = [
    {
        "id": "ear_miracle_all_levels",
        "name": "ต่างหูแห่งปาฏิหาริย์ & ต่างหูแห่งความเมตตาที่เปล่งประกาย (Miracle Lv.1~10/Special & Kindness)",
        "type": "ต่างหูอัปเกรด (Lv.1 - Special - Brilliant)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47451),
        "desc": "ต่างหูแห่งปาฏิหาริย์ครบ Lv.1 ถึง Lv.10 + ระดับพิเศษ (46984-46994) และต่างหูแห่งความเมตตาที่เปล่งประกาย [47451] (Kaiser Base - เพิ่ม HP%, DE%, Skill DMG%, CD, HT)",
        "source": "NPC แมกนามอน DATS / ดันเจี้ยน Kaiser Base",
        "bis_options": "CD / CD / HT / HT / Skill DMG% (หรือ HP% / Attribute)",
        "pieces": (
            [make_piece(i, "ต่างหู", f"Lv.{idx}" if idx <= 10 else "พิเศษ") for idx, i in enumerate(range(46984, 46995), 1)] +
            [make_piece(47451, "ต่างหู", "เมตตาเปล่งประกาย 5 ช่อง")]
        ),
    },
    {
        "id": "ear_fanglongmon_all_levels",
        "name": "ต่างหูศักดิ์สิทธิ์ของฟานลองมอน (Fanglongmon Sacred Earring Lv.1 ~ Lv.10)",
        "type": "ต่างหูเอนด์เกม (Lv.1 - Lv.10)",
        "dungeon": "ดันเจี้ยนฟานลอนมอน",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(75544),
        "desc": "ต่างหูศักดิ์สิทธิ์ของฟานลอนมอนครบทุกเลเวล Lv.1 ถึง Lv.10 (สเตตัสสูงสุดในกลุ่ม 4 สัตว์: CD +48%, HT +1,200 ที่ 200% DP)",
        "source": "บอสฟานลอนมอน & NPC ดิจิทามะมอน",
        "pieces": [make_piece(i, "ต่างหู", f"Lv.{idx}") for idx, i in enumerate(range(75535, 75545), 1)],
    },
    {
        "id": "ear_four_beasts_all_levels",
        "name": "ต่างหูของสี่สัตว์เทพ & เปล่งประกาย (Four Holy Beasts Lv.1~5 & Radiant Lv.1~5)",
        "type": "ต่างหูเอนด์เกม (Lv.1 - 5 & Radiant)",
        "dungeon": "ดันเจี้ยน 4 สัตว์เทพ Hard Mode",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(76096),
        "desc": "ต่างหู 4 สัตว์เทพ Lv.1-5 (75684-75688) และแบบเปล่งประกาย Lv.1-5 (76092-76096) รวม 10 เลเวล ให้ CD สูงสุด +52%, HT +1,300 ที่ 200% DP",
        "source": "ดิจิทามะมอน DATS (วัตถุดิบ Trace of Black Steel / Descending Thunder God Hard)",
        "pieces": (
            [make_piece(i, "ต่างหู 4 เทพ", f"Lv.{idx}") for idx, i in enumerate(range(75684, 75689), 1)] +
            [make_piece(i, "ต่างหูเปล่งประกาย", f"Radiant Lv.{idx}") for idx, i in enumerate(range(76092, 76097), 1)]
        ),
    },
    {
        "id": "ear_other_series",
        "name": "ต่างหูซีโร่ยูนิต, นาโนมอน, 4 เทพเก่า, ดิจิตอลฮาซาร์ด, ปริศนา, ควอดคอร์ & อนันต์",
        "type": "ต่างหูพิเศษ / จัมปิ้ง / ดันเจี้ยน",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(45051),
        "desc": "รวมต่างหูซีโร่ยูนิต, ฮาซาร์ด, นาโนมอน, ปริศนา Lv.1-Max, จินลอน/ฟานลอนมอน จัมปิ้ง, 4 เทพเก่า, ควอดคอร์ และต่างหูอนันต์ 4 ระดับ",
        "source": "บอสเรด / เขาวงกตนาโนมอน / อารีน่า / จัมปิ้ง",
        "pieces": (
            [make_piece(i, "ต่างหู", g) for i, g in [
                (45051, "ซีโร่ยูนิต"), (45048, "ฮาซาร์ด"), (47245, "นาโนมอน 3 ช่อง"), (47246, "นาโนมอนเปล่ง 4 ช่อง"),
                (70231, "จัมปิ้ง"), (151752, "จินลอน จัมปิ้ง"), (151756, "ฟานลอน จัมปิ้ง")
            ]] +
            [make_piece(i, "ต่างหูปริศนา", f"Lv.{idx}" if idx <= 5 else "Lv.Max") for idx, i in enumerate(range(151466, 151472), 1)] +
            [make_piece(i, "ต่างหู 4 เทพเก่า") for i in [47092, 47093, 47098, 47099, 47104, 47105]] +
            [make_piece(i, "ต่างหูคอร์/อนันต์") for i in [47083, 47084, 47085, 47086, 6561, 6564, 6567, 6570]]
        ),
    },
]
categories.append({
    "id": "earrings",
    "name": "ต่างหู (Earrings)",
    "desc": "ต่างหูทุกซีรีส์ในเซิร์ฟไทย: ปาฏิหาริย์ Lv.1-พิเศษ, ความเมตตาเปล่งประกาย, ฟานลองมอน Lv.1-10, 4 สัตว์เทพ Lv.1-5 & เปล่งประกาย, ซีโร่ยูนิต, นาโนมอน และอนันต์",
    "icon": "/images/ui/slots/slot_earrings.png",
    "items": earrings_items,
})

# =========================================================================
# CAT 11: กำไล (Bracelets)
# =========================================================================
bracelets_items = [
    {
        "id": "brace_miracle_all_levels",
        "name": "กำไลแห่งปาฏิหาริย์ (Miracle Bracelet - Lv.1 ~ Lv.10 & ระดับพิเศษ)",
        "type": "กำไลอัปเกรด (Lv.1 - Special)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47231),
        "desc": "กำไลแห่งปาฏิหาริย์ของแมกนามอน ครบทุกเลเวล Lv.1 ถึง Lv.10 และระดับพิเศษ (5 ออปชั่น) สเตตัสระดับพิเศษ @ 200% DP: CD +60%, AT +1,200, HT +1,500, HP +2,400, CT +20%!",
        "source": "แลกตั๋วปาฏิหาริย์ที่ NPC แมกนามอน DATS (ระดับพิเศษใช้ Miracle Lv.10 + Royal:X-Knight)",
        "bis_options": "CD / CD / AT / HT / CT (หรือ HT / HT)",
        "pieces": [make_piece(i, "กำไล", f"Lv.{idx}" if idx <= 10 else "พิเศษ (5 ช่อง)") for idx, i in enumerate(range(47221, 47232), 1)],
    },
    {
        "id": "brace_royal_base_all_tiers",
        "name": "กำไลรอยัลเบสทั้ง 7 ขั้น (Royal Base Bracelets: สนิมเก่าๆ -> Royal:X-Knight)",
        "type": "กำไลเอนด์เกม (7 ขั้นการคราฟต์)",
        "dungeon": "รอยัลเบส (Royal Base / Dexmon)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47216),
        "desc": "สายอัปเกรดกำไลแห่ง Royal Base ครบทั้ง 7 ขั้น: สนิมเก่าๆ -> มีสนิม -> อัศวิน -> อัศวินเปล่งประกาย -> รอยัล:ไนท์ -> รอยัล:ไนท์เปล่งประกาย -> รอยัล:X-ไนท์ (5 ออปชั่น! @200% DP: AT+960, CD+48%, HT+1200, HP+1920)",
        "source": "ทำเควส & คราฟต์ที่ NPC ดิจิทามะมอน (วัตถุดิบจากรอยัลเบส/Dexmon)",
        "bis_options": "CD / CD / AT / HT / HT (หรือ CT)",
        "pieces": [make_piece(i, "กำไลรอยัลเบส", f"ขั้นที่ {idx}") for idx, i in enumerate(range(47210, 47217), 1)],
    },
    {
        "id": "brace_vital_breath_zero_mystery",
        "name": "ไวทัล เบรธ ดิจิไวซ์ -v-, กำไลซีโร่ยูนิต, กำไลปริศนา & จัมปิ้ง",
        "type": "กำไลพิเศษ / Marketplace / จัมปิ้ง",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47420),
        "desc": "รวมกำไลที่ใส่ในช่อง Bracelet รุ่นพิเศษ: ไวทัล เบรธ ดิจิไวซ์ -v- [47420] (5 ออปชั่น มี Final DMG +5%, Skill DMG +7%, DE%/HP%/DS%, CD+40%, AT+1500!), กำไลซีโร่ยูนิต [45057], กำไลปริศนา Lv.1-Max และกำไลจิตวิญญาณเชนวู/ฟานลอนมอน จัมปิ้ง",
        "source": "Marketplace / Event / Data Summon / Jumping",
        "bis_options": "Vital Breath: Final DMG% / Skill DMG% / CD / CD / AT (หรือ HT)",
        "pieces": (
            [make_piece(47420, "กำไลท็อป", "Vital Breath -v-"), make_piece(45057, "กำไล", "ซีโร่ยูนิต"), make_piece(151749, "กำไล", "เชนวู จัมปิ้ง"), make_piece(151753, "กำไล", "ฟานลอน จัมปิ้ง")] +
            [make_piece(i, "กำไลปริศนา", f"Lv.{idx}" if idx <= 5 else "Lv.Max") for idx, i in enumerate(range(151448, 151454), 1)]
        ),
    },
]
categories.append({
    "id": "bracelets",
    "name": "กำไล (Bracelets)",
    "desc": "กำไลทุกสายในเซิร์ฟไทย: กำไลปาฏิหาริย์ Lv.1-พิเศษ, กำไลรอยัลเบส 7 ขั้น, ไวทัล เบรธ ดิจิไวซ์ -v-, กำไลซีโร่ยูนิต และกำไลปริศนา",
    "icon": "/images/ui/slots/slot_bracelet.png",
    "items": bracelets_items,
})

# =========================================================================
# CAT 12: ดิจิไวซ์ (Digivices)
# =========================================================================
digivices_items = [
    {
        "id": "dv_first_digivice_all_levels",
        "name": "เฟิร์สท์ ดิจิไวซ์ (First Digivice - Lv.1 ~ Lv.10 & ขั้นสมบูรณ์)",
        "type": "ดิจิไวซ์อัปเกรด (Lv.1 - Complete)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47522),
        "desc": "เฟิร์สท์ ดิจิไวซ์ ครบทุกขั้นตั้งแต่ Lv.1 ถึง Lv.10 และขั้นสมบูรณ์ (47512-47522) เปิดใช้งานเซ็ต Last Evolution คู่กับดิจิออร่าแห่งความกล้าหาญและมิตรภาพ ได้โบนัส AT+1000, HP+2000, CT+10%, Final DMG+1%!",
        "source": "ภารกิจและอัปเกรดในแผนที่ Neverland / เวิลด์ใหม่",
        "set_bonus": "คู่กับ ดิจิออร่าแห่งความกล้าหาญและมิตรภาพ (47535): HP +2,000, DE +1,000, CT +10%, Final DMG +1%",
        "pieces": [make_piece(i, "ดิจิไวซ์", f"Lv.{idx}" if idx <= 10 else "ขั้นสมบูรณ์") for idx, i in enumerate(range(47512, 47523), 1)],
    },
    {
        "id": "dv_true_and_crests",
        "name": "ดิจิไวซ์ที่แท้จริง & 11 ตราสัญลักษณ์ (True Digivice & 11 Crests + แห่ง...)",
        "type": "ดิจิไวซ์ออร่า 4 ชิป (11 ตราสัญลักษณ์)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(76049),
        "desc": "ดิจิไวซ์ที่แท้จริง (True Digivice) 4 ช่องชิปเซ็ต + 2 ออปชั่นธาตุสุ่ม (Attribute 1000~2000% = +10%~20%) พร้อมออร่าตราสัญลักษณ์ครบทั้ง 11 ตรา (47453-47463 และ 76050-76060)",
        "source": "คราฟต์ที่ NPC นาโนมอน + เควสหลักโอไดบะ",
        "pieces": (
            [make_piece(76049, "ดิจิไวซ์", "กล่อง/ดิจิไวซ์แท้")] +
            [make_piece(i, "True Digivice", "4 ชิป + 2 ออฟ") for i in range(47453, 47464)] +
            [make_piece(i, "ดิจิไวซ์แห่งตรา") for i in range(76050, 76061)]
        ),
    },
    {
        "id": "dv_darkness_xros_fusion",
        "name": "ดาร์กเนส โหลดเดอร์, ครอสโหลดเดอร์ & ฟิวชั่นโหลดเดอร์ (Lv.0 ~ Lv.10 & Special)",
        "type": "ดิจิไวซ์ Xros / Darkness (Lv.0 - 10 & Special)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47487),
        "desc": "ดิจิไวซ์สายโหลดเดอร์ครบทั้ง 3 ตระกูลในเซิร์ฟไทย แสดงครบ Lv.0 ถึง Lv.10 และรุ่นพิเศษ (ซากุระ / ดิซีดวซ / ดาร์กเนส โหลดเดอร์) พร้อมค่าออปชั่นธาตุจริงจาก accoption.bin!",
        "source": "เควส/ดันเจี้ยน/กิจกรรมสาย Xros Wars & Darkness",
        "pieces": (
            [make_piece(i, "Darkness Loader", f"Lv.{idx}" if idx <= 10 else "Final") for idx, i in enumerate(range(47476, 47488))] +
            [make_piece(i, "Xros Loader", f"Lv.{idx}" if idx <= 10 else "ซากุระ") for idx, i in enumerate(range(47262, 47274))] +
            [make_piece(i, "Fusion Loader", f"Lv.{idx}" if idx <= 10 else "ดิซีดวซ") for idx, i in enumerate(range(47274, 47286))]
        ),
    },
    {
        "id": "dv_dark_complete_limited",
        "name": "D-อาร์ค (Prototype Lv.1-3, Complete Lv.1-3, 5 จตุรเทพ & ที่แท้จริง)",
        "type": "ดิจิไวซ์ D-Ark (D-Ark Collection)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47464),
        "desc": "ครบทุกขั้นของ D-อาร์ค ในเซิร์ฟไทย: D-Ark รุ่นต้นแบบ Lv.1-3, D-Ark แบบสมบูรณ์ Lv.1-3, D-Ark 5 จตุรเทพ (ฮาซาร์ด, เซนท์, ซากุยา, จัสติส, เดสทินี) และเวอร์ชัน 'ที่แท้จริง'",
        "source": "รางวัลสมาชิก DATS (PawnChessmon B) / เควสหลัก",
        "pieces": (
            [make_piece(i, "D-Ark ที่แท้จริง") for i in range(47464, 47469)] +
            [make_piece(i, "D-Ark 5 จตุรเทพ") for i in range(76707, 76712)] +
            [make_piece(i, "D-Ark Proto/Complete") for i in range(76700, 76706)]
        ),
    },
    {
        "id": "dv_beginning_adventure_mystery_old",
        "name": "ดิจิไวซ์ต้นแบบ Lv.0-2, แอดเวนเจอร์ Lv.0-2, ปริศนา Lv.1-Max & 101-103",
        "type": "ดิจิไวซ์พื้นฐาน - ปริศนา",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(151447),
        "desc": "รวมดิจิไวซ์ต้นแบบ Lv.0-2, ดิจิไวซ์แอดเวนเจอร์ Lv.0-2, ดิจิไวซ์ปริศนา [สำหรับจัมปิ้ง] ครบ Lv.1-Max (151440-151447) และรุ่นคลาสสิก 100 / 101 / 102 / 103 & 103-OT",
        "source": "เควสหลักมินาโตะ / นาโนมอน / กิจกรรมจัมปิ้ง / ยูชิมะ",
        "pieces": (
            [make_piece(i, "ดิจิไวซ์ปริศนา", f"Lv.{idx}" if idx <= 7 else "Lv.Max") for idx, i in enumerate(range(151440, 151448), 1)] +
            [make_piece(i, "ต้นแบบ/แอดเวนเจอร์") for i in range(76043, 76049)] +
            [make_piece(i, "100-103 OT") for i in [40001, 40002, 40010, 40011, 40070, 49008, 49002, 49003, 49004, 49011]]
        ),
    },
]
categories.append({
    "id": "digivices",
    "name": "ดิจิไวซ์ (Digivices)",
    "desc": "ดิจิไวซ์ครบทุกรุ่นและทุกเลเวลในเซิร์ฟไทย: First Digivice, True Digivice 11 ตรา, Darkness/Xros/Fusion Loader Lv.0-10, D-Ark ทุกรุ่น, ต้นแบบ/แอดเวนเจอร์ และดิจิไวซ์ปริศนา",
    "icon": "/images/ui/slots/slot_digivice.png",
    "items": digivices_items,
})

# =========================================================================
# CAT 13: คีย์ริง (Key Rings)
# =========================================================================
spiral_family_ids = []
for base_id in [144001, 144101, 144201, 144301, 144401, 144501, 144601, 144701, 144801, 144901, 145001]:
    for offset in range(8):
        iid = base_id + offset
        if iid in cat:
            spiral_family_ids.append(iid)

keyrings_items = [
    {
        "id": "keyring_ghost_11_upgrade",
        "name": "โกสท์ คีย์ริง (Ghost Game Key Rings - ครบทั้ง 11 ตระกูล + ตีบวก 0~15)",
        "type": "คีย์ริงเอนด์เกม (ตีบวก +0 ถึง +15)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(47425),
        "desc": "สุดยอดคีย์ริงจากสาย Ghost Game ครบทั้ง 11 ตระกูล (DA, DR, DS, JT, ME, Nso, Nsp, VB, WG, TBD, UK) สามารถอัปเกรดตีบวก +1 ถึง +15 ได้ ที่ +15 เพิ่ม HT +1,000, HP +5,000, Skill DMG +50%!",
        "source": "คราฟต์และตีบวกที่ NPC รูริ / ตารางอัปเกรดดอลฟิน",
        "bis_options": "ตีบวก +15 (HT +1,000, HP +5,000, Skill DMG +50%) + หินคุณลักษณะ HT/AT 2 ช่อง",
        "pieces": [make_piece(i, "โกสท์ คีย์ริง") for i in range(47425, 47436)],
        "upgrade_table": build_single_upgrade_table(47427),
        "upgrade_label": "ตารางเสริมแกร่ง โกสท์ คีย์ริง +1 ถึง +15 (ทุกตระกูลได้สเตตัสเท่ากัน)",
    },
    {
        "id": "keyring_digi_11",
        "name": "DIGI-คีย์ริง ครบ 11 ตระกูล (DIGI-Key Rings: DA, DR, DS, JT, ME, Nso, Nsp, VB, WG, TBD, UK)",
        "type": "คีย์ริงสายตระกูล (สเตตัสเทียบเท่า Lv.Max)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(79706),
        "desc": "DIGI-คีย์ริงระดับท็อปของทุกตระกูล เพิ่มสเตตัสเฉพาะดิจิมอนในสังกัดที่เลือก: HP +1,940, AT +278, Skill DMG +10% ทันทีโดยไม่ต้องตีบวกซ้ำ",
        "source": "กิจกรรม / แพ็คเกจ / แลกเปลี่ยนพิเศษ",
        "pieces": [make_piece(i, "DIGI-คีย์ริง") for i in range(79706, 79717)],
    },
    {
        "id": "keyring_spiral_standard",
        "name": "สไปรอลคีย์ริงทั่วไป (Spiral Key Ring Standard - Lv.1 ~ Lv.Max)",
        "type": "คีย์ริงเพิ่มพลังเทมเมอร์ (Lv.1 - Lv.Max)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(141407),
        "desc": "สไปรอลคีย์ริงพื้นฐาน เพิ่มค่าสถานะของเทมเมอร์โดยตรง (HP สูงสุด 1,550, AT สูงสุด 222, DE สูงสุด 156) ครบทั้ง 8 เลเวล",
        "source": "คราฟต์ที่ NPC นาโนมอน จาก Forest of the Beginning",
        "pieces": [make_piece(i, "สไปรอลทั่วไป", f"Lv.{idx}" if idx < 8 else "Lv.Max") for idx, i in enumerate(range(141400, 141408), 1)],
    },
    {
        "id": "keyring_spiral_families",
        "name": "สไปรอลคีย์ริงแยกตระกูล 11 สาย (Spiral Key Rings - ครบทุกเลเวล Lv.1 ~ Lv.Max)",
        "type": "คีย์ริงเพิ่มพลังดิจิมอน (ทุกตระกูล x 8 เลเวล)",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(144008),
        "desc": f"สไปรอลคีย์ริงแยกตามตระกูลดิจิมอน (WG, DS, JT, ME, TBD, DR, Nsp, VB, UK, DA, NSo) แสดงครบทุกเลเวล Lv.1 ถึง Lv.Max รวมทั้งหมด {len(spiral_family_ids)} ชิ้น พร้อมสเตตัสจริงทุกขั้น!",
        "source": "คราฟต์ที่ NPC นาโนมอน (วัตถุดิบจาก Spiral Mountain / Forest of Marionette / Metal Empire)",
        "pieces": [make_piece(i, "สไปรอลตระกูล") for i in spiral_family_ids],
    },
    {
        "id": "keyring_mystery_jumping",
        "name": "คีย์ริงปริศนา [สำหรับจัมปิ้ง] (Lv.1 ~ Lv.Max) & จัมปิ้งคีย์ริง",
        "type": "คีย์ริงกิจกรรมจัมปิ้ง",
        "duration": "ถาวร (Permanent)",
        "icon": client_icon(151477),
        "desc": "คีย์ริงสำหรับผู้เล่นกิจกรรมจัมปิ้ง ครบทุกขั้น Lv.1 ถึง Lv.Max (HP +1,800, AT +200) และจัมปิ้งคีย์ริง [152222]",
        "source": "กิจกรรม Jumping Tamer",
        "pieces": [make_piece(i, "คีย์ริงปริศนา", f"Lv.{idx}" if idx <= 5 else "Lv.Max") for idx, i in enumerate(range(151472, 151478), 1)] + [make_piece(152222, "คีย์ริงจัมปิ้ง")],
    },
]
categories.append({
    "id": "keyrings",
    "name": "คีย์ริง (Key Rings)",
    "desc": "คีย์ริงครบทุกตระกูลและทุกเลเวล: โกสท์ คีย์ริง 11 สาย + ตีบวก 0~15, DIGI-คีย์ริง 11 สาย, สไปรอลคีย์ริงทั่วไป & แยก 11 ตระกูลครบ Lv.1-Max และคีย์ริงปริศนา",
    "icon": "/images/ui/slots/slot_keyring.png",
    "items": keyrings_items,
})

# =========================================================================
# CAT 15: XAI, ดิจิออร่า & บัตรชื่อแม่เหล็ก (XAI, DigiAura & ID Cards)
# =========================================================================
xai_ids = sorted([x["id"] for x in raw_catalog if x.get("category") == "XAI system"])

xai_aura_items = [
    {
        "id": "xai_system_all_versions",
        "name": "ระบบ XAI ทุกรุ่น & ดิจิตอล มอนสเตอร์ X (XAI System - ครบทั้ง 32 ชิ้นในไฟล์เกม)",
        "type": "ระบบ X-Antibody (XAI)",
        "duration": "1/3/7/15/30/60 วัน / ถาวร",
        "icon": client_icon(47688),
        "desc": f"ครบทุกรุ่นของ XAI ในเซิร์ฟเวอร์ไทยทั้งหมด {len(xai_ids)} รายการ ตั้งแต่ Ver I ถึง Ver VI, Ver ซากุระ, สายฟ้า 1 & 2, X-Mas 1 & 2, Spring, Anniversary (ถาวร), และรุ่นท็อป ดิจิตอล มอนสเตอร์ X / คอมพลีท ดิจิตอล มอนสเตอร์ X (XG +10,000 ไม่ลดในหมู่บ้าน!)",
        "source": "ดิจิทามะมอน DATS / แคชช็อป / กิจกรรม X-Antibody",
        "bis_options": "คอมพลีท ดิจิตอล มอนสเตอร์ X [47688]: X-เกจ +10,000 | XAI Ver. Anniversary [40127]: ถาวร +6,000 +7 คริสตัล",
        "pieces": [make_piece(i, "XAI System") for i in xai_ids],
    },
    {
        "id": "digiaura_all_versions",
        "name": "ดิจิออร่า & แกนพลังงานทุกแบบ (DigiAura, Energy Core, Courage & Friendship)",
        "type": "ช่องออร่า (Aura / Free DS)",
        "duration": "3 ชม. / 1 / 7 / 15 / 30 / 60 วัน / ถาวร",
        "icon": client_icon(47535),
        "desc": "ไอเทมสวมใส่ช่องออร่าที่ช่วยรักษาร่างวิวัฒนาการโดยไม่เสีย DS และเพิ่มสเตตัสให้เทมเมอร์และดิจิมอน ครบทั้ง ดิจิออร่าปกติ/ถาวร, ดิจิออร่าแห่งความกล้าหาญและมิตรภาพ (47535: AT+1500, HP+2000, SCD+10%), Ver. X / Y / Z, ฮาโลวีนสยองขวัญ, พระจันทร์เต็มดวง และแกนพลังงานป้องกันความเหนื่อยล้า Variant",
        "source": "เควส Neverland / แคชช็อป / กิจกรรมล็อกอิน / อารีน่า",
        "pieces": [
            make_piece(i, "ออร่า") for i in [
                47535, 5107, 5104, 5103, 5106, 5105, 5136,
                5783, 5785, 181220, 128630, 129353, 5766, 5768, 5126, 5790, 151567
            ] if i in cat
        ],
    },
    {
        "id": "magnetic_id_cards_all",
        "name": "บัตรชื่อแม่เหล็ก & ป้ายชื่อดูดของ (Magnetic ID Cards: Time Ruler, Heaven Wings, Digimon King +0~15, Blue/Yellow Wings & Fancy)",
        "type": "บัตรชื่อแม่เหล็กดูดของอัตโนมัติ (Auto-Loot + Stats)",
        "duration": "ถาวร (+0~+15) / 1 วัน / 30 วัน",
        "icon": client_icon(180626),
        "desc": "รวมบัตรชื่อแม่เหล็กดูดไอเทมอัตโนมัติครบทุกตระกูลในเซิร์ฟไทย: รุ่นอัปเกรดถาวร +0 ถึง +15 (Time Ruler, Heaven Wings, Digimon King ให้ AT/HT/CT/HP +1,500, Skill +12% หรือ EXP +5,000%, Final DMG +3%!), บลูวิงส์ & เยลโล่วิงส์ และรุ่นคลาสสิก 1 วัน / 30 วัน (FLEX, Dark Shadow, Frozen Step, President ฯลฯ)",
        "source": "แคชช็อป / กิจกรรม / อารีน่า Hard Coin / ตีบวกดอลฟิน",
        "pieces": [
            make_piece(i, "Magnetic ID") for i in [
                180503, 180507, 180626, 180669, 180723, 180766, 180813, 180994, 181056, 181173,
                47334, 47336, 47340, 39290, 39311, 39051, 39052, 39056, 39060, 39061, 39062, 39063
            ] if i in cat
        ],
        "upgrade_table": build_upgrade_rows([180626, 180723, 181056]),
        "upgrade_label": "ตารางตีบวก Magnetic ID ถาวร +1 ถึง +15 (Heaven Wings / Time Ruler / Digimon King)",
    },
]
categories.append({
    "id": "xai_aura_aux",
    "name": "XAI, ดิจิออร่า & ป้ายชื่อแม่เหล็ก",
    "desc": "ระบบ XAI ทุกรุ่น (32 ชิ้น), ดิจิออร่า & แกนพลังงาน และบัตรชื่อแม่เหล็กดูดของอัตโนมัติ (รวมรุ่นตีบวก +1 ถึง +15)",
    "icon": "/images/ui/slots/slot_xai.png",
    "items": xai_aura_items,
})

# ---------------------------------------------------------------------------
# 4. Write Final JSON & Validate Stats
# ---------------------------------------------------------------------------
total_items = sum(len(c["items"]) for c in categories)
total_pieces = sum(len(it.get("pieces", [])) for c in categories for it in c["items"])
total_upgrade_rows = sum(len(it.get("upgrade_table", [])) for c in categories for it in c["items"])

output_data = {
    "version": "3.0.0",
    "updated_at": "2026-12-08",
    "server": "Thai Official Server",
    "summary": {
        "categories": len(categories),
        "main_series": total_items,
        "total_pieces_and_levels": total_pieces,
        "total_upgrade_rows": total_upgrade_rows,
    },
    "categories": categories,
}

os.makedirs(os.path.dirname(OUT_FILE_1), exist_ok=True)
os.makedirs(os.path.dirname(OUT_FILE_2), exist_ok=True)

with open(OUT_FILE_1, "w", encoding="utf-8") as f:
    json.dump(output_data, f, ensure_ascii=False, indent=2)
with open(OUT_FILE_2, "w", encoding="utf-8") as f:
    json.dump(output_data, f, ensure_ascii=False, indent=2)

print(f"[DONE] Generated v3.0.0: {len(categories)} categories, {total_items} main series, {total_pieces} pieces/levels, {total_upgrade_rows} upgrade rows.")
print(f"[DONE] Missing icons count: {len(set(missing_icons))}")
if missing_icons:
    print("Missing IIDs sample:", sorted(set(missing_icons))[:20])
