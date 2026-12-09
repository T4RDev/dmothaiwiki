# -*- coding: utf-8 -*-
"""Build complete Thai DMO NPC & Craft/Exchange Catalog from client binary tables.

Sources (G:\\DMOWiki\\CrackDMO):
  - itemcreation.bin      (72 craft/exchange NPCs, ~5,553 recipes)
  - itemexchangedata.bin  (18 barter/exchange NPCs, ~164 trades)
  - mapnpc.bin + mapname_str.json (NPC world coordinates & map name)
  - npcinfo.bin + npc_str.json    (NPC model icon & Thai title/name/dialog)
  - item_catalog.json / item_str.json (Thai item names & client icons)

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
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
STATIC_DATA = WEB / "static" / "data"
DATA_DIR = ROOT / "data"
CRACK = Path(r"G:\DMOWiki\CrackDMO")
T = CRACK / "out_decrypted" / "data" / "bin" / "table"
L = CRACK / "out_json" / "language"

if str(WEB) not in sys.path:
    sys.path.insert(0, str(WEB))

import thai_client_evo as E  # noqa: E402
from thai_client_apply import ClientEvo  # noqa: E402


def _clean(s: str | None) -> str:
    if not s:
        return ""
    s = re.sub(r"@<[^>]+>", "", str(s))
    s = re.sub(r"@</[^>]+>", "", s)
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

    def i32(self) -> int:
        v, = struct.unpack_from("<i", self.d, self.o)
        self.o += 4
        return v


def classify_npc(nid: int, name: str, title: str, map_name: str, trades: list[dict], source: str) -> str:
    blob = f"{title} {name} {map_name}".lower()
    sample_names = " ".join(t["item"]["name"] for t in trades[:20]).lower()

    if nid in (96698, 96699, 90219):
        return "endgame_craft"
    if nid in (92451, 90414, 96747, 92107, 96682, 90996):
        return "dats_arena"
    if any(k in title for k in ("แลกซีล", "แลกเปลี่ยนซีล", "X-แอนติบอดี้", "เซโวลูชั่น", "ดิจิเมนทอล", "ดิจิมอนแห่งความมืด")):
        return "seals_digimon"
    if any(k in title for k in ("กิจกรรม", "คริสต์มาส", "ฮาโลวีน", "Fullmoon", "ซีซั่นพาส", "แลกEP", "แลก EP", "ผู้จัดการ EP", "ตอบแทน", "เริ่มเทอม", "เปิดเทอม", "ครบรอบ", "หนีร้อน", "พักร้อน", "ใจร้อน", "จมูกแดง", "วันเกิด", "คุกกี้", "ตำนาน")):
        return "event_ep"
    if any(k in name for k in ("ซานต้า", "รูดอล์ฟ", "เค้ก", "คูลูมอน")):
        return "event_ep"
    if any(k in title for k in ("อารีน่า", "กันคูมอน", "สมาชิก DATS", "ดันเจี้ยนมาสเตอร์", "ผู้ดูแล", "ผู้ปกป้อง")):
        return "dats_arena"
    if any(k in title for k in ("ร้านแลก", "ตลาดมืด", "พ่อค้าลึกลับ", "การตอบแทนแห่งวงกต", "ดันเจี้ยนสี่สัตว์เทพ")) or source == "exchange":
        if nid in (94015, 93051, 90218, 90987, 90985):
            return "event_ep"
        return "field_exchange"
    if any(k in blob for k in ("ผลิต", "ดับเบิลชิปเซ็ท", "แลกเปลี่ยนดันเจี้ยน", "ตั๋วแลกเครื่องประดับ", "ผู้ต้อนรับสู่ดันเจี้ยน")):
        return "endgame_craft"
    if "ซีล" in sample_names and len(trades) > 10:
        return "seals_digimon"
    return "event_ep"


def main() -> None:
    npcstr = {x["id"]: x.get("fields", [x.get("text", "")]) for x in json.loads((L / "npc_str.json").read_text(encoding="utf-8"))}
    mapname = {x["id"]: _clean(x.get("text", "")) for x in json.loads((L / "mapname_str.json").read_text(encoding="utf-8"))}
    item_names = {x["id"]: _clean((x.get("fields") or [""])[0]) for x in json.loads((L / "item_str.json").read_text(encoding="utf-8"))}
    its = E.items()

    item_cache: dict[tuple[int, int], dict] = {}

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
    digi_pics: dict[int, str] = {}

    def digi_pic(model: int) -> str:
        if model and model not in digi_pics:
            digi_pics[model] = ClientEvo.client_picture(model)
        return digi_pics.get(model, "")

    def _loose(s: str) -> str:
        s = re.sub(r"\s+|ดิจิมอนใหม่", "", s or "")
        return re.sub(r"[่้๊๋์]", "", s).replace("ร", "ล")

    digi_by_name: dict[str, int] = {}
    for cid, dname in E.digimon_names().items():
        digi_by_name.setdefault(_loose(dname), cid)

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
        # Fallback: match Digimon name for Digimon NPCs (e.g., เคลเบโรมอน, ลีลีมอน, สตาร์มอน)
        cid = digi_by_name.get(_loose(name))
        if cid:
            u = digi_pic(cid)
            if u:
                return u
        return ""

    # 3. Parse ALL 72 NPCs in itemcreation.bin
    ic_data = (T / "itemcreation.bin").read_bytes()
    r = Reader(ic_data)
    ic_npcs: dict[int, list[dict]] = {}
    for _ in range(r.i32()):
        nid = r.i32()
        r.i32()
        recs = []
        for _ in range(r.i32()):
            r.i32(), r.i32()
            for _ in range(r.i32()):
                r.i32(), r.i32()
                for _ in range(r.i32()):
                    _rid, it_id, cnt, rate, cost, nm = (r.i32() for _ in range(6))
                    mats = [(r.i32(), r.i32()) for _ in range(nm)]
                    r.o += 12
                    recs.append({
                        "item": item_obj(it_id, cnt),
                        "rate": rate / 100.0,
                        "cost": cost,
                        "mats": [item_obj(m, q) for m, q in mats],
                    })
        ic_npcs[nid] = recs

    # 4. Parse ALL 18 NPCs in itemexchangedata.bin (exact: header + N * (nid, n, n * 36B))
    ex_b = (T / "itemexchangedata.bin").read_bytes()
    ex_cnt, = struct.unpack_from("<I", ex_b, 0)
    off = 4
    ex_npcs: dict[int, list[dict]] = {}
    for _ in range(ex_cnt):
        nid, nitems = struct.unpack_from("<II", ex_b, off)
        off += 8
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
            })
        ex_npcs[nid] = recs

    assert off == len(ex_b), f"Unexpected trailing bytes in itemexchangedata.bin: {len(ex_b) - off}"

    # 5. Merge all NPCs cleanly
    all_nids = sorted(set(ic_npcs) | set(ex_npcs))
    exchanges_out: dict[str, list[dict]] = {}
    directory_list: list[dict] = []

    cat_priority = {"endgame_craft": 0, "dats_arena": 1, "seals_digimon": 2, "field_exchange": 3, "event_ep": 4}

    for nid in all_nids:
        ic_list = ic_npcs.get(nid, [])
        ex_list = ex_npcs.get(nid, [])
        merged = ic_list + ex_list
        if not merged:
            continue
        source = "both" if (ic_list and ex_list) else ("craft" if ic_list else "exchange")
        f = npcstr.get(nid) or ["", f"NPC #{nid}"]
        title = _clean(f[0]).strip("<>") if len(f) > 0 else ""
        name = _clean(f[1]) if len(f) > 1 and f[1] else title or f"NPC #{nid}"
        dialog = _clean(f[2]) if len(f) > 2 else ""
        if re.search(r"[가-힣]", dialog):
            dialog = ""

        mp = npc_map.get(nid)
        map_id = mp[0] if mp else 0
        mname = mapname.get(map_id, f"Map #{map_id}") if map_id else ""
        coords = {"x": mp[1], "y": mp[2]} if mp else None
        icon = npc_icon(nid, name)
        cat = classify_npc(nid, name, title, mname, merged, source)

        # Unique preview groups (avoid repeating Lv 1/Lv 2/Lv 3 of the same item)
        previews = []
        seen_bases = set()
        for t in merged:
            b = _base_name(t["item"]["name"])
            if b not in seen_bases:
                seen_bases.add(b)
                previews.append(t)
                if len(previews) >= 3:
                    break

        # Compact searchable text covering NPC, map, all outputs, and all materials
        kw_tokens: list[str] = [str(nid), name, title, mname]
        seen_kw = set(t.lower() for t in kw_tokens if t)
        for t in merged:
            for candidate in [t["item"]["name"], *[m["name"] for m in t["mats"]]]:
                low = candidate.lower()
                if low and low not in seen_kw:
                    seen_kw.add(low)
                    kw_tokens.append(candidate)

        exchanges_out[str(nid)] = merged
        directory_list.append({
            "id": nid,
            "name": name,
            "title": title,
            "dialog": dialog,
            "map_id": map_id,
            "map": mname or "กิจกรรม / ไม่ได้วางประจำบนแมพ",
            "on_map": bool(map_id),
            "coords": coords,
            "icon": icon,
            "source": source,
            "category": cat,
            "total": len(merged),
            "groups": len(seen_bases),
            "preview": previews,
            "search_text": " | ".join(kw_tokens),
        })

    # Sort: on-map NPCs first, by category priority, then descending trade count
    directory_list.sort(key=lambda x: (0 if x["on_map"] else 1, cat_priority.get(x["category"], 9), -x["total"], x["id"]))

    dir_payload = {
        "total_npcs": len(directory_list),
        "on_map_npcs": sum(1 for x in directory_list if x["on_map"]),
        "total_trades": sum(x["total"] for x in directory_list),
        "categories": [
            {"id": "all", "label": "ทั้งหมด", "count": len(directory_list)},
            {"id": "endgame_craft", "label": "คราฟต์อุปกรณ์ & ดิจิไวซ์", "count": sum(1 for x in directory_list if x["category"] == "endgame_craft")},
            {"id": "dats_arena", "label": "DATS / อารีน่า / กันคูมอน", "count": sum(1 for x in directory_list if x["category"] == "dats_arena")},
            {"id": "seals_digimon", "label": "ซีลมาสเตอร์ & แฟคเตอร์ X", "count": sum(1 for x in directory_list if x["category"] == "seals_digimon")},
            {"id": "field_exchange", "label": "ร้านแลกตามแมพ & ตลาดมืด", "count": sum(1 for x in directory_list if x["category"] == "field_exchange")},
            {"id": "event_ep", "label": "กิจกรรม / ซีซั่นพาส / แลก EP", "count": sum(1 for x in directory_list if x["category"] == "event_ep")},
        ],
        "npcs": directory_list,
    }

    for path in (WEB / "npc_exchanges_cache.json", STATIC_DATA / "npc_exchanges.json", DATA_DIR / "npc_exchanges.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(exchanges_out, ensure_ascii=False), encoding="utf-8")

    for path in (WEB / "npc_directory_cache.json", STATIC_DATA / "npc_directory.json", DATA_DIR / "npc_directory.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(dir_payload, ensure_ascii=False), encoding="utf-8")

    print(f"Built NPC Exchange Catalog: {dir_payload['total_npcs']} NPCs ({dir_payload['on_map_npcs']} on-map), {dir_payload['total_trades']} total recipes/trades")


if __name__ == "__main__":
    main()
