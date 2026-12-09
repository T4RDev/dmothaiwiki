# -*- coding: utf-8 -*-
"""Build complete Thai DMO NPC & Craft/Exchange/Shop Catalog from client binary tables.

Sources (G:\\DMOWiki\\CrackDMO):
  - itemcreation.bin + language/thailand/itemcreation_str.bin  (NPC crafting tabs, sub-groups, recipes)
  - itemexchangedata.bin                                       (Map/dungeon barter NPCs)
  - extraevolution.bin                                         (Spirit & Special Evolution NPCs)
  - npcinfo.bin + itemdata.bin + questitemdata.bin             (DATS/Field/Maze active shops & Digicore shop)
  - mapnpc.bin + mapname_str.json                              (Active live map presence check)
  - npc_str.json + item_str.json + digimonname_str.json        (Thai localization & icons)

Outputs:
  - web/npc_exchanges_cache.json, web/static/data/npc_exchanges.json, data/npc_exchanges.json
  - web/npc_directory_cache.json, web/static/data/npc_directory.json, data/npc_directory.json
"""
from __future__ import annotations

import json
import re
import shutil
import struct
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
STATIC_DATA = WEB / "static" / "data"
DATA_DIR = ROOT / "data"
CRACK = Path(r"G:\DMOWiki\CrackDMO")
T = CRACK / "out_decrypted" / "data" / "bin" / "table"
L_BIN = CRACK / "out_decrypted" / "data" / "bin" / "language" / "thailand"
L = CRACK / "out_json" / "language"

if str(WEB) not in sys.path:
    sys.path.insert(0, str(WEB))

import thai_client_evo as E  # noqa: E402
from thai_client_apply import ClientEvo  # noqa: E402


# Curated active on-map shop NPCs (excluding generic bread/disk vending machines)
CURATED_SHOP_NIDS = (
    94076,  # <ร้านดิจิคอร์> คาเมมอน @ DATS
    92110,  # <ร้านขายชิปเช็ท> ด็อกเตอร์ คุราตะ @ DATS
    90069,  # <เครื่องประดับ> คิงเชสมอน @ DATS
    92102,  # <โจเกรส> คูลูมอน @ DATS
    96815,  # <คูปองแลกสกิน> เดลูมอน @ DATS
    90127,  # <ร้านขายเสื้อผ้า> เมกุมิ @ DATS
    93550,  # <ผอ.หน่วย DATS> ลุงยูชิมะ @ หมู่บ้านแห่งการเริ่มต้น
    90256,  # <เควส โจเกรส> จิจิมอน @ เขาวงกตดิจิมอน F1
    90257,  # <เควส โจเกรส> จิจิมอน @ เขาวงกตดิจิมอน F2
    90258,  # <เควส โจเกรส> จิจิมอน @ เขาวงกตดิจิมอน F3
    90259,  # <เควส โจเกรส> จิจิมอน @ เขาวงกตดิจิมอน F4
)

# Exact duplicate NPC spawns (same trade table on another map/corner -> keep primary ID)
DUPLICATE_HIDE_NIDS = {
    93560,  # identical to 90062 (<ร้านแลกคริสตัลคุณลักษณะ> แองเจวูมอน)
    93923,  # identical corner spawn to 93920 (<พ่อค้าตลาดมืด> แฟนโทมอน)
    93527,  # identical to 94076 (<ร้านดิจิคอร์> คาเมมอน)
    90921,  # subset of 93550 (ลุงยูชิมะ)
}

# Patch-limited, seasonal, jumping, EP, or legacy/dummy NPCs (NOT permanent -> exclude from /npcs directory)
PATCH_OR_LEGACY_NIDS = {
    96803,  # <ซีซั่นพาส> ยูคิดารุมอน @ DATS (Season Pass)
    96553,  # <แลก EP> บันโจเลโอมอน @ DATS (Patch Event EP)
    90463,  # <ผู้ปกป้องโลกดิจิตอล> บาบามอน @ DATS (Rotating event outfits/items)
    96802,  # <รับแลกเปลี่ยน> เกโคมอน @ DATS (Patch event)
    98010,  # <ผลิตไอเทม> ดิจิทามะมอน @ เทอร์มินัลแห่งเปลวเพลิง (Frontier jumping event)
    98011,  # <ผลิตไอเทม> ปิโยมอน @ เทอร์มินัลแห่งเปลวเพลิง (Frontier jumping event)
    98003,  # <ร้านค้าคาเมมอน> คาเมมอน @ เทอร์มินัลแห่งเปลวเพลิง (Frontier jumping shop)
    97720,  # <ผู้ต้อนรับสู่ดันเจี้ยน> อากูมอน @ เนเวอร์แลนด์ (SSS+ Jumping Coin)
    90498,  # <ดันเจี้ยนมาสเตอร์2> ทาเครุ (old DM2 tokens)
    91208,  # ตู้ขายของอัตโนมัติ (single quest water bottle)
    93051,  # <กิจกรรมจัมปิ้งท่องเที่ยวโอไดบะ> โคจิโร่ (old jumping event)
    94015,  # <กิจกรรม> ยูคิดารุมอน (old crest event)
    91199,  # <ผลิตไอเทม> ดิจิทามะมอน @ หมู่บ้านโยโกฮาม่า (old tutorial box)
    90996,  # ดิจิทามะมอน (compensation coin exchange)
}


def _clean(s: str | None) -> str:
    if not s:
        return ""
    s = re.sub(r"@<[^>]+>", "", str(s))
    s = re.sub(r"@</[^>]+>", "", s)
    s = re.sub(r"([ัิีึืุู])\1+", r"\1", s)
    s = re.sub(r"\s+", " ", s.replace("\r", " ").replace("\n", " "))
    return s.strip()


def _base_name(s: str) -> str:
    s = re.sub(r"\s*Lv\.?\s*\d+.*", "", s, flags=re.I)
    s = re.sub(r"\s*\[[^\]]+\]", "", s)
    return s.strip()


class Reader:
    def __init__(self, data: bytes) -> None:
        self.d = data
        self.o = 0

    def u32(self) -> int:
        v, = struct.unpack_from("<I", self.d, self.o)
        self.o += 4
        return v

    def i32(self) -> int:
        v, = struct.unpack_from("<i", self.d, self.o)
        self.o += 4
        return v


def classify_npc(nid: int, name: str, title: str, map_name: str, trades: list[dict], source: str) -> str:
    if source == "shop":
        return "shops_core"
    if source == "extraevo" or nid in (90005, 90193, 90506):
        return "dats_arena"
    blob = f"{title} {name} {map_name}".lower()
    sample_names = " ".join(t["item"]["name"] for t in trades[:20]).lower()

    if nid in (96698, 96699, 90219, 97005, 97710, 97718, 97719, 97720, 90124, 91054, 90289, 94086, 98010, 98011):
        return "endgame_craft"
    if nid in (92451, 90414, 96747, 92107, 96682, 96802, 90463):
        return "dats_arena"
    if nid in (96803, 96553):
        return "event_ep"
    if any(k in title for k in ("แลกซีล", "แลกเปลี่ยนซีล", "X-แอนติบอดี้", "เซโวลูชั่น", "ดิจิเมนทอล", "ดิจิมอนแห่งความมืด")):
        return "seals_digimon"
    if any(k in title for k in ("ร้านแลก", "ตลาดมืด", "พ่อค้าลึกลับ", "การตอบแทนแห่งวงกต", "ดันเจี้ยนสี่สัตว์เทพ")) or source == "exchange":
        if nid in (94015, 93051, 90218, 90987, 90985, 90996):
            return "event_ep"
        return "field_exchange"
    if any(k in title for k in ("กิจกรรม", "คริสต์มาส", "ฮาโลวีน", "Fullmoon", "ซีซั่นพาส", "แลกEP", "แลก EP", "ผู้จัดการ EP", "ตอบแทน", "เริ่มเทอม", "เปิดเทอม", "ครบรอบ", "หนีร้อน", "พักร้อน", "ใจร้อน", "จมูกแดง", "วันเกิด", "คุกกี้", "ตำนาน")):
        return "event_ep"
    if any(k in name for k in ("ซานต้า", "รูดอล์ฟ", "เค้ก", "คูลูมอน")):
        return "event_ep"
    if any(k in title for k in ("อารีน่า", "กันคูมอน", "สมาชิก DATS", "ผู้ดูแล", "ผู้ปกป้อง", "สปิริต", "วิวัฒนาการแบบพิเศษ")):
        return "dats_arena"
    if any(k in blob for k in ("ผลิต", "ดับเบิลชิปเซ็ท", "ตั๋วแลกเครื่องประดับ", "ผู้ต้อนรับสู่ดันเจี้ยน")):
        return "endgame_craft"
    if "ซีล" in sample_names and len(trades) > 10:
        return "seals_digimon"
    return "event_ep"


def _load_itemcreation_strings() -> dict[int, dict[int, tuple[str, dict[int, str]]]]:
    path = L_BIN / "itemcreation_str.bin"
    if not path.exists():
        return {}
    d = path.read_bytes()
    r = Reader(d)
    cnt = r.u32()
    out: dict[int, dict[int, tuple[str, dict[int, str]]]] = {}
    for _ in range(cnt):
        nid = r.u32()
        ntabs = r.u32()
        tabs: dict[int, tuple[str, dict[int, str]]] = {}
        for _t in range(ntabs):
            tid = r.u32()
            clen = r.u32()
            tname = _clean(d[r.o:r.o + clen * 2].decode("utf-16le"))
            r.o += clen * 2
            ng = r.u32()
            grps: dict[int, str] = {}
            for _g in range(ng):
                gid = r.u32()
                gclen = r.u32()
                gname = _clean(d[r.o:r.o + gclen * 2].decode("utf-16le"))
                r.o += gclen * 2
                grps[gid] = gname
            tabs[tid] = (tname, grps)
        out[nid] = tabs
    return out


def _index_item_prices() -> tuple[dict[int, tuple[int, int]], dict[int, int]]:
    """Return (item_id -> (digicore_price, bit_price), questitem_id -> bit_price)."""
    prices: dict[int, tuple[int, int]] = {}
    ib = (T / "itemdata.bin").read_bytes()
    for m in re.finditer(rb"(?s)(?=(.{4})\1)", ib):
        pos = m.start()
        iid = struct.unpack_from("<i", ib, pos)[0]
        if iid <= 0 or iid in prices or pos + 67 > len(ib):
            continue
        dc = struct.unpack_from("<H", ib, pos + 61)[0]
        bp = struct.unpack_from("<I", ib, pos + 63)[0]
        prices[iid] = (dc, bp)

    q_prices: dict[int, int] = {}
    qpath = T / "questitemdata.bin"
    if qpath.exists():
        qb = qpath.read_bytes()
        for m in re.finditer(rb"(?s)(?=(.{4})\1)", qb):
            pos = m.start()
            qid = struct.unpack_from("<i", qb, pos)[0]
            if qid <= 0 or qid in q_prices or pos + 67 > len(qb):
                continue
            q_prices[qid] = struct.unpack_from("<I", qb, pos + 63)[0]
    return prices, q_prices


def main() -> None:
    npcstr = {x["id"]: x.get("fields", [x.get("text", "")]) for x in json.loads((L / "npc_str.json").read_text(encoding="utf-8"))}
    mapname = {x["id"]: _clean(x.get("text", "")) for x in json.loads((L / "mapname_str.json").read_text(encoding="utf-8"))}
    item_names = {x["id"]: _clean((x.get("fields") or [""])[0]) for x in json.loads((L / "item_str.json").read_text(encoding="utf-8"))}
    digi_names_raw = E.digimon_names()
    its = E.items()
    ic_str = _load_itemcreation_strings()
    item_prices, qitem_prices = _index_item_prices()

    item_cache: dict[tuple[int, int], dict] = {}
    digi_pics: dict[int, str] = {}

    def digi_pic(model: int) -> str:
        if model and model not in digi_pics:
            digi_pics[model] = ClientEvo.client_picture(model)
        return digi_pics.get(model, "")

    def item_obj(iid: int, count: int = 1) -> dict:
        key = (iid, count)
        if key in item_cache:
            return item_cache[key]
        it = its.get(iid)
        ok = E.save_icon(iid, it.get("icon_id") if it else None)
        obj = {
            "id": iid,
            "name": item_names.get(iid) or f"ไอเทม #{iid}",
            "count": count,
            "icon": f"/images/client_items/{iid}.png" if ok else "",
        }
        item_cache[key] = obj
        return obj

    def _loose(s: str) -> str:
        s = re.sub(r"\s+|ดิจิมอนใหม่", "", s or "")
        return re.sub(r"[่้๊๋์]", "", s).replace("ร", "ล")

    digi_by_name: dict[str, int] = {}
    for cid, dname in digi_names_raw.items():
        digi_by_name.setdefault(_loose(dname), cid)
        base_d = re.sub(r"[\[(].*", "", dname)
        if base_d:
            digi_by_name.setdefault(_loose(base_d), cid)

    def digi_obj(did: int, count: int = 1, suffix: str = "") -> dict:
        nm = _clean(digi_names_raw.get(did, "")) or item_names.get(did) or f"ดิจิมอน #{did}"
        ic_url = digi_pic(did)
        if not ic_url:
            base_nm = re.sub(r"[\[(].*", "", nm).strip()
            alt_cid = digi_by_name.get(_loose(nm)) or digi_by_name.get(_loose(base_nm))
            if alt_cid:
                ic_url = digi_pic(alt_cid)
        return {
            "id": did,
            "name": f"{nm}{suffix}",
            "count": count,
            "icon": ic_url,
        }

    # 1. NPC locations from mapnpc.bin
    r = Reader((T / "mapnpc.bin").read_bytes())
    npc_map: dict[int, tuple[int, int, int]] = {}
    for _ in range(r.i32()):
        mp, n = r.i32(), r.i32()
        for _ in range(n):
            nid, x, y = r.i32(), r.i32(), r.i32()
            r.o += 4
            npc_map.setdefault(nid, (mp, x, y))

    # 2. NPC icons from npcinfo.bin + out_images/data/npc + client Digimon models
    nb = (T / "npcinfo.bin").read_bytes()
    npc_pics: dict[int, Path] = {}
    npc_img_root = CRACK / "out_images" / "data" / "npc"
    if npc_img_root.exists():
        for f in sorted(npc_img_root.glob("*/*.png")):
            m = re.match(r"0(\d{6})_.*l\.png$", f.name, re.I)
            if m:
                npc_pics.setdefault(int(m.group(1)), f)

    pic_out = E.ICON_OUT.parent / "client_npc"
    pic_static_out = WEB / "static" / "images" / "client_npc"
    pic_out.mkdir(parents=True, exist_ok=True)
    pic_static_out.mkdir(parents=True, exist_ok=True)

    def npc_icon(nid: int, name: str = "") -> str:
        model = 0
        idx = nb.find(struct.pack("<ii", nid, nid))
        if idx >= 0 and idx + 23 <= len(nb):
            model = struct.unpack_from("<i", nb, idx + 19)[0]
        src = npc_pics.get(model) if model and model != nid else None
        if not src and model and model != nid:
            u = digi_pic(model)
            if u:
                return u
        src = src or npc_pics.get(nid)
        if src and src.is_file():
            for dst_dir in (pic_out, pic_static_out):
                dest = dst_dir / f"{nid}.png"
                if not dest.exists() or dest.stat().st_size != src.stat().st_size:
                    shutil.copyfile(src, dest)
            return f"/images/client_npc/{nid}.png"
        cid = digi_by_name.get(_loose(name))
        if not cid and "เคลเบโรมอน" in name:
            cid = digi_by_name.get(_loose("เคอร์เบโรมอน"))
        if cid:
            u = digi_pic(cid)
            if u:
                return u
        return ""

    # 3. Parse itemcreation.bin WITH exact in-game Tab & Group strings
    ic_data = (T / "itemcreation.bin").read_bytes()
    r = Reader(ic_data)
    ic_npcs: dict[int, list[dict]] = {}
    for _ in range(r.i32()):
        nid = r.i32()
        r.i32()
        nt_str = ic_str.get(nid, {})
        recs = []
        for _t in range(r.i32()):
            t1, _t2 = r.i32(), r.i32()
            tinfo = nt_str.get(t1)
            tname = tinfo[0] if tinfo and tinfo[0] else f"แท็บ {t1}"
            if nid in (97718, 97719, 97720) and tname == "ครบรอบ13ปี":
                tname = "แลกเปลี่ยนเนเวอร์แลนด์ / ดาร์คเว็บ"
            grps_str = tinfo[1] if tinfo else {}
            for _g in range(r.i32()):
                g1, _g2 = r.i32(), r.i32()
                gname = grps_str.get(g1, "")
                for _row in range(r.i32()):
                    _rid, it_id, cnt, rate, cost, nm = (r.i32() for _ in range(6))
                    mats = [(r.i32(), r.i32()) for _ in range(nm)]
                    r.o += 12
                    recs.append({
                        "item": item_obj(it_id, cnt),
                        "rate": rate / 100.0,
                        "cost": cost,
                        "mats": [item_obj(m, q) for m, q in mats],
                        "tab": tname,
                        "group": gname,
                    })
        ic_npcs[nid] = recs

    # 4. Parse itemexchangedata.bin (exact: header + N * (nid, n, n * 36B))
    ex_b = (T / "itemexchangedata.bin").read_bytes()
    ex_cnt, = struct.unpack_from("<I", ex_b, 0)
    off = 4
    ex_npcs: dict[int, list[dict]] = {}
    for _ in range(ex_cnt):
        nid, nitems = struct.unpack_from("<II", ex_b, off)
        off += 8
        f = npcstr.get(nid) or [""]
        default_tab = _clean(f[0]).strip("<>") or "แลกเปลี่ยนไอเทม"
        recs = []
        for _ in range(nitems):
            rec = ex_b[off:off + 36]
            off += 36
            out_id, m0, m1, m2, m3, q0, q1, q2, q3, _t = struct.unpack_from("<5I5H", rec, 6)
            mats_raw = [(m0, q0), (m1, q1), (m2, q2), (m3, q3)]
            mats = [item_obj(m, q) for m, q in mats_raw if m > 0 and q > 0]
            recs.append({
                "item": item_obj(out_id, 1),
                "rate": 100.0,
                "cost": 0,
                "mats": mats,
                "tab": default_tab,
                "group": "",
            })
        ex_npcs[nid] = recs
    assert off == len(ex_b), f"Unexpected trailing bytes in itemexchangedata.bin: {len(ex_b) - off}"

    # 5. Parse extraevolution.bin (Spirit & Special Evolution NPCs)
    eb = (T / "extraevolution.bin").read_bytes()
    off = 4
    ecnt, = struct.unpack_from("<I", eb, 0)
    ee_npcs: dict[int, list[dict]] = {}
    for _ in range(ecnt):
        nid, ntabs = struct.unpack_from("<II", eb, off)
        off += 8
        recs = []
        for _t in range(ntabs):
            tab_kind, n = struct.unpack_from("<HI", eb, off)
            off += 6
            tname = "อัญเชิญสปิริต / รวมร่างพิเศษ" if tab_kind == 1 else "สกัดดิจิมอนเป็นไอเทม"
            for _i in range(n):
                out_id, _way, _u16a, cost, _u16b, n1 = struct.unpack_from("<IIHIHI", eb, off)
                off += 20
                m1 = [struct.unpack_from("<II", eb, off + 8 * k) for k in range(n1)]
                off += 8 * n1
                n2, = struct.unpack_from("<I", eb, off)
                off += 4
                m2 = [struct.unpack_from("<II", eb, off + 8 * k) for k in range(n2)]
                off += 8 * n2
                out_node = digi_obj(out_id, 1) if tab_kind == 1 else item_obj(out_id, 1)
                mats_nodes = []
                for mid, mq in m1 + m2:
                    if not mid:
                        continue
                    if mid in item_names:
                        mats_nodes.append(item_obj(mid, mq or 1))
                    elif mid in digi_names_raw:
                        mats_nodes.append(digi_obj(mid, mq or 1, " (Lv.99)" if tab_kind == 2 else ""))
                    else:
                        mats_nodes.append(item_obj(mid, mq or 1))
                recs.append({
                    "item": out_node,
                    "rate": 100.0,
                    "cost": cost,
                    "mats": mats_nodes,
                    "tab": tname,
                    "group": "",
                })
        # Skip broken dummy NPC 96676 with empty name/invalid items
        if nid != 96676:
            ee_npcs[nid] = recs
    assert off == len(eb), f"Unexpected trailing bytes in extraevolution.bin: {len(eb) - off}"

    # 6. Parse curated active in-game shops from npcinfo.bin (Bit & Digicore shops)
    shop_npcs: dict[int, list[dict]] = {}
    digicore_item = item_obj(5000, 1)
    for pid in CURATED_SHOP_NIDS:
        idx = nb.find(struct.pack("<ii", pid, pid))
        if idx < 0:
            continue
        ntype = nb[idx + 12]
        cnt = struct.unpack_from("<i", nb, idx + 23)[0]
        if cnt <= 0 or cnt > 200 or idx + 27 + 4 * cnt > len(nb):
            continue
        items_raw = [x for x in struct.unpack_from(f"<{cnt}I", nb, idx + 27) if x > 0]
        recs = []
        for x in items_raw:
            dc_price, bit_price = item_prices.get(x, (0, 0))
            if not bit_price and x in qitem_prices:
                bit_price = qitem_prices[x]
            if ntype == 9 and dc_price > 0:
                mats = [{**digicore_item, "count": dc_price}]
                cost = 0
                tname = "ดิจิโคลน" if "โคลน" in item_names.get(x, "") else "ไข่สุ่มดิจิทามะ"
            else:
                mats = []
                cost = bit_price
                tname = "ร้านค้าไอเทม / เงิน B"
            recs.append({
                "item": item_obj(x, 1),
                "rate": 100.0,
                "cost": cost,
                "mats": mats,
                "tab": tname,
                "group": "",
            })
        if recs:
            shop_npcs[pid] = recs

    # 7. Merge all NPCs cleanly
    all_nids = sorted(set(ic_npcs) | set(ex_npcs) | set(ee_npcs) | set(shop_npcs))
    exchanges_out: dict[str, list[dict]] = {}
    directory_list: list[dict] = []

    cat_priority = {
        "endgame_craft": 0,
        "dats_arena": 1,
        "seals_digimon": 2,
        "field_exchange": 3,
        "shops_core": 4,
        "event_ep": 5,
    }

    for nid in all_nids:
        if nid in DUPLICATE_HIDE_NIDS:
            continue
        ic_list = ic_npcs.get(nid, [])
        ex_list = ex_npcs.get(nid, [])
        ee_list = ee_npcs.get(nid, [])
        sh_list = shop_npcs.get(nid, [])
        merged = ic_list + ex_list + ee_list + sh_list
        if not merged:
            continue

        if sh_list and not (ic_list or ex_list or ee_list):
            source = "shop"
        elif ee_list and not (ic_list or ex_list):
            source = "extraevo"
        elif ic_list and ex_list:
            source = "both"
        elif ic_list:
            source = "craft"
        else:
            source = "exchange"

        f = npcstr.get(nid) or ["", f"NPC #{nid}"]
        title = _clean(f[0]).strip("<>") if len(f) > 0 else ""
        name = _clean(f[1]) if len(f) > 1 and f[1] else title or f"NPC #{nid}"
        dialog = _clean(f[2]) if len(f) > 2 else ""
        if re.search(r"[가-힣]", dialog):
            dialog = ""

        mp = npc_map.get(nid)
        is_permanent = bool(mp) and (nid not in PATCH_OR_LEGACY_NIDS)
        map_id = mp[0] if mp else 0
        mname = mapname.get(map_id, f"Map #{map_id}") if map_id else ""
        # Show multi-location hints for deduplicated NPCs
        if nid == 90062:
            mname = "ศูนย์บัญชาการ DATS / หมู่บ้านแห่งการเริ่มต้น"
        elif nid == 94076:
            mname = "ศูนย์บัญชาการ DATS / หมู่บ้านแห่งการเริ่มต้น"
        elif nid == 93550:
            mname = "หมู่บ้านแห่งการเริ่มต้น / หมู่บ้านโยโกฮาม่า"

        coords = {"x": mp[1], "y": mp[2]} if mp else None
        icon = npc_icon(nid, name)
        cat = classify_npc(nid, name, title, mname, merged, source)

        # Always store full exchange recipes for direct lookups & dungeon guide links
        exchanges_out[str(nid)] = merged

        # Keep /npcs directory strictly to permanent in-game NPCs
        if not is_permanent:
            continue

        # Count ALL unique groups AND collect top 3 previews + exact in-game tab breakdown
        previews = []
        seen_bases = set()
        tab_counts: OrderedDict[str, int] = OrderedDict()
        for t in merged:
            b = _base_name(t["item"]["name"])
            if b not in seen_bases:
                seen_bases.add(b)
                if len(previews) < 3:
                    previews.append(t)
            tname = t.get("tab") or "รายการทั้งหมด"
            tab_counts[tname] = tab_counts.get(tname, 0) + 1

        tabs_summary = [{"name": k, "count": v} for k, v in tab_counts.items()]

        kw_tokens: list[str] = [str(nid), name, title, mname]
        seen_kw = set(t.lower() for t in kw_tokens if t)
        for t in merged:
            for candidate in [t["item"]["name"], t.get("tab", ""), t.get("group", ""), *[m["name"] for m in t["mats"]]]:
                low = candidate.lower()
                if low and low not in seen_kw:
                    seen_kw.add(low)
                    kw_tokens.append(candidate)

        directory_list.append({
            "id": nid,
            "name": name,
            "title": title,
            "dialog": dialog,
            "map_id": map_id,
            "map": mname,
            "on_map": True,
            "coords": coords,
            "icon": icon,
            "source": source,
            "category": cat,
            "total": len(merged),
            "groups": len(seen_bases),
            "tabs": tabs_summary,
            "preview": previews,
            "search_text": " | ".join(kw_tokens),
        })

    # Sort permanent NPCs by category priority, then descending trade count
    directory_list.sort(key=lambda x: (cat_priority.get(x["category"], 9), -x["total"], x["id"]))

    dir_payload = {
        "total_npcs": len(directory_list),
        "on_map_npcs": len(directory_list),
        "total_trades": sum(x["total"] for x in directory_list),
        "categories": [
            {"id": "all", "label": "ทั้งหมด"},
            {"id": "endgame_craft", "label": "คราฟต์อุปกรณ์ & ดิจิไวซ์"},
            {"id": "dats_arena", "label": "DATS / อารีน่า / สปิริต"},
            {"id": "seals_digimon", "label": "ซีลมาสเตอร์ & แฟคเตอร์ X"},
            {"id": "field_exchange", "label": "ร้านแลกตามแมพ & 4 สัตว์เทพ"},
            {"id": "shops_core", "label": "ร้านดิจิคอร์ & ร้านค้า DATS"},
        ],
        "npcs": directory_list,
    }

    for path in (WEB / "npc_exchanges_cache.json", STATIC_DATA / "npc_exchanges.json", DATA_DIR / "npc_exchanges.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(exchanges_out, ensure_ascii=False), encoding="utf-8")

    for path in (WEB / "npc_directory_cache.json", STATIC_DATA / "npc_directory.json", DATA_DIR / "npc_directory.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(dir_payload, ensure_ascii=False), encoding="utf-8")

    print(f"Done: {len(directory_list)} permanent on-map NPCs ({sum(x['total'] for x in directory_list)} trades), "
          f"{len(exchanges_out)} total exchange tables saved.")


if __name__ == "__main__":
    main()
