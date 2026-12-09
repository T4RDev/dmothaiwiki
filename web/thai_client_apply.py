"""Evolution unlock items straight from the Thai game client (web/thai_evo_unlock.json, made by thai_client_evo.py).

The client is the authority: it replaces dmowiki's (often outdated, e.g. "Evoluter x 6") unlock item with the
real Thai-server item, its official Thai name, amount and icon. Digimon the client unlocks by level only lose
the dmowiki item.
"""
import json
import re
from pathlib import Path

from thai_client_match import ClientMatcher

HERE = Path(__file__).resolve().parent


def clean_item_name(s):
    s = re.sub(r"\s*\[?กิจกรรม\]", "", (s or "").replace("ดิจิมอนใหม่", ""))
    s = re.sub(r"\s+", " ", s).strip()
    if s.count("(") > s.count(")"):  # the client has typos like "อิมพีเรียม วิชเชส(B"
        s += ")"
    return re.sub(r"\s+:", " :", s)


SLUG_CLIENT_ALIAS = {"OuRyumon": 61048}

ATTR_MAP = {
    1: ("None", "ไม่มี", "/images/None.png"),
    2: ("Data", "ดาต้า", "/images/Data.png"),
    3: ("Vaccine", "วัคซีน", "/images/Vaccine.png"),
    4: ("Virus", "ไวรัส", "/images/Virus.png"),
    5: ("Unknown", "อันโนว์น", "/images/Unknown_Attribute.png"),
}


class ClientEvo:
    def __init__(self, dex):
        p = HERE / "thai_evo_unlock.json"
        self.records = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        m = ClientMatcher(dex)
        self.by_slug, self.by_cid, self.unmatched = {}, {}, []
        for cid, r in self.records.items():
            rec = {**r, "client_id": int(cid)}
            self.by_cid[int(cid)] = rec
            d = m.find(cid, r["name_th"])
            if not d:
                self.unmatched.append((cid, r["name_th"]))
                continue
            prev = self.by_slug.get(d["slug"])
            # several client slots can point at one wiki page (other evolution trees): keep the one with an item
            if prev is None or (not prev.get("item") and r.get("item")):
                self.by_slug[d["slug"]] = rec

    _pics = None
    _folder_pics = None

    @classmethod
    def _index_pics(cls):
        if cls._pics is not None:
            return
        import thai_client_evo as E
        cls._pics = {}
        cls._folder_pics = {}
        root = E.CRACK / "out_images" / "data" / "digimon"
        if root.exists():
            # Rank: *l.png (large) > *s.png (small) > *_evo.png
            cand = {}
            for f in root.glob("*/*.png"):
                m = re.match(r"0*(\d{4,7})_(.+?)\.png$", f.name, re.I)
                if m:
                    cid = int(m.group(1))
                    tail = m.group(2).lower()
                    prio = 3 if tail.endswith("l") else (2 if tail.endswith("s") else (1 if tail.endswith("_evo") else 0))
                    if prio > cand.get(cid, (-1, None))[0]:
                        cand[cid] = (prio, f)
                fd = f.parent.name.lower()
                tail = f.stem.lower()
                fprio = 3 if tail.endswith("l") else (2 if tail.endswith("s") else (1 if tail.endswith("_evo") else 0))
                if fprio > cls._folder_pics.get(fd, (-1, None))[0]:
                    cls._folder_pics[fd] = (fprio, f)
            cls._pics = {k: v[1] for k, v in cand.items()}
            cls._folder_pics = {k: v[1] for k, v in cls._folder_pics.items()}

    @classmethod
    def client_picture(cls, cid, folder=""):
        """/images/client_digimon/<id>.png from the client's own Digimon picture."""
        cls._index_pics()
        src = cls._pics.get(int(cid)) if cid else None
        key = str(int(cid)) if cid else ""
        if not src and folder:
            src = cls._folder_pics.get(folder.lower())
            key = re.sub(r"[^a-z0-9_-]", "_", folder.lower())
        if not src or not key:
            return ""
        out = HERE.parent / "output" / "images" / "client_digimon"
        out.mkdir(parents=True, exist_ok=True)
        dest = out / f"{key}.png"
        if not dest.exists():
            import shutil
            shutil.copyfile(src, dest)
        return f"/images/client_digimon/{key}.png"

    def apply(self, p):
        r = self.by_slug.get(p["slug"])
        if not r and p["slug"] in SLUG_CLIENT_ALIAS:
            r = self.by_cid.get(SLUG_CLIENT_ALIAS[p["slug"]])
        if not r:
            return
        p["client_id"] = r["client_id"]
        if not p.get("icon") or not p.get("image"):  # dmowiki has no picture (e.g. Omegamon): use the client's
            pic = self.client_picture(r["client_id"])
            old = HERE.parent / "output" / "images" / f"{p['title']}(delete).png"
            if not p.get("image"):
                p["image"] = f"/images/{p['title']}(delete).png" if old.exists() else pic
            if not p.get("icon"):
                p["icon"] = pic or p.get("image", "")
        if r.get("unlock_level"):
            p["unlock_level"] = str(r["unlock_level"])
        multi = [x for x in (r.get("items") or []) if x.get("item")]
        if len(multi) > 1:  # Jogress: one item from each partner's line
            out = []
            for x in multi:
                name = clean_item_name(x["item"]["name_th"])
                amt = x.get("amount") or 1
                out.append({"name": f"ฝั่ง{clean_item_name(x.get('parent_th', ''))}" if x.get("parent_th") else "",
                            "th": f"{name} × {amt}" if amt > 1 else name, "icon": x["item"].get("icon", ""),
                            "qty": amt, "client_item_id": x["item"].get("id"), "source": "thai_client"})
            p["unlock_items"] = out
            return
        it = r.get("item")
        if it:
            name = clean_item_name(it["name_th"])
            amt = r.get("amount") or 1
            label = f"{name} × {amt}" if amt > 1 else name
            wiki = (p.get("unlock_items") or [{}])[0].get("name", "") if p.get("unlock_items") else ""
            same_as_wiki = bool(wiki) and "อีโวลูเตอร์" in name and wiki.lower().startswith("evoluter")
            p["unlock_items"] = [{"name": wiki if same_as_wiki else "", "th": label, "icon": it.get("icon", ""),
                                  "qty": amt, "client_item_id": it.get("id"), "source": "thai_client"}]
        else:
            p["unlock_items"] = []


def _fmt_float(val, suffix=""):
    s = f"{val:.3f}".rstrip("0").rstrip(".")
    return f"{s}{suffix}" if s and s != "0" else "-"


def _fmt_pct(val):
    s = f"{val:.2f}".rstrip("0").rstrip(".")
    return f"{s}%"


class ClientStats:
    """Authoritative Lv.1 Base Stats, AS, CT, HT, EV, client_id and portrait fallback from digimonlistdata.bin."""

    def __init__(self, dex):
        import struct
        import thai_client_evo as E
        self.bin_stats = {}
        bin_path = E.CRACK / "out_decrypted" / "data" / "bin" / "table" / "digimonlistdata.bin"
        if not bin_path.exists():
            self.by_slug = {}
            return
        b = bin_path.read_bytes()
        names = E.digimon_names()
        for cid in names:
            pat = struct.pack("<I", cid)
            pos = 4
            while True:
                idx = b.find(pat, pos)
                if idx < 0 or idx + 28 > len(b):
                    break
                if struct.unpack_from("<I", b, idx + 24)[0] == cid:
                    s = struct.unpack_from("<10H", b, idx + 4)
                    if 100 <= s[7] <= 10000:
                        attr = b[idx + 51] if idx + 52 <= len(b) else 0
                        self.bin_stats[cid] = {
                            "HP": s[0], "DS": s[1], "DE": s[2],
                            "EV": round(s[3] / 100.0, 2),
                            "CT": round(s[5] / 100.0, 2),
                            "AT": s[6],
                            "AS": round(s[7] / 1000.0, 3),
                            "HT": s[9],
                            "attr": attr,
                        }
                        break
                pos = idx + 1

        matcher = ClientMatcher(dex)
        cands_by_slug = {}
        for cid in sorted(self.bin_stats):
            if 76000 <= cid < 77000:
                continue
            d = matcher.find(cid, names.get(cid, ""))
            if d:
                cands_by_slug.setdefault(d["slug"], []).append(cid)

        self.by_slug = {}
        for slug, cids in cands_by_slug.items():
            # Prefer playable IDs (30000+ or starter In-Training 21133..21137), lowest first
            play = [c for c in cids if c >= 30000 or 21130 <= c < 21200]
            pick = play[0] if play else cids[0]
            self.by_slug[slug] = pick

    @staticmethod
    def _num(v):
        try:
            s = str(v or "").replace("%", "").replace(",", "").strip()
            if not s or s == "-":
                return None
            return float(s)
        except Exception:
            return None

    def apply(self, p):
        if not p.get("icon") and p.get("image"):
            p["icon"] = p["image"]
        cid = p.get("client_id") or SLUG_CLIENT_ALIAS.get(p["slug"]) or self.by_slug.get(p["slug"])
        if cid and not p.get("client_id"):
            p["client_id"] = cid
        if not p.get("icon") or not p.get("image"):
            pic = ClientEvo.client_picture(cid, p.get("thai_model", ""))
            if pic:
                if not p.get("image"):
                    p["image"] = pic
                if not p.get("icon"):
                    p["icon"] = pic
        bs = self.bin_stats.get(cid)
        if not bs:
            return
        attr_info = ATTR_MAP.get(bs.get("attr"))
        if attr_info and p.get("attribute") != attr_info[0]:
            p["attribute"], p["attribute_th"], p["attribute_icon"] = attr_info
        stats = p.setdefault("stats", {})

        # 1. Scaling stats: HP, DS, AT, DE
        for k in ("HP", "DS", "AT", "DE"):
            val = bs[k]
            if val <= 0:
                continue
            st = stats.setdefault(k, {"max": "-", "base": "-"})
            ob = self._num(st.get("base"))
            om = self._num(st.get("max"))
            if ob is None or ob <= 0:
                st["base"] = str(val)
                st["base_th_server"] = True
            elif not st.get("base_th_server") and int(round(ob)) != val:
                if om is not None and om > 0:
                    st["max"] = str(round(om * val / ob))
                st["base"] = str(val)
                st["base_th_server"] = True

        # 2. Fixed combat stats: AS, HT (identical at Lv.1 and Lv.Max)
        as_str = _fmt_float(bs["AS"])
        if as_str != "-":
            st_as = stats.setdefault("AS", {"max": "-", "base": "-"})
            cur_as = self._num(st_as.get("max"))
            if cur_as is None or cur_as <= 0 or cur_as > 10 or abs(cur_as - bs["AS"]) > 0.05:
                st_as["base"] = as_str
                st_as["max"] = as_str

        if bs["HT"] > 0:
            st_ht = stats.setdefault("HT", {"max": "-", "base": "-"})
            cur_ht = self._num(st_ht.get("max"))
            if cur_ht is None or cur_ht <= 0 or int(round(cur_ht)) != bs["HT"]:
                st_ht["base"] = str(bs["HT"])
                st_ht["max"] = str(bs["HT"])

        # 3. EV (identical at Lv.1 and Lv.Max) & CT (base from client; keep valid wiki CT.max)
        if bs["EV"] > 0:
            st_ev = stats.setdefault("EV", {"max": "-", "base": "-"})
            ev_str = _fmt_pct(bs["EV"])
            cb = self._num(st_ev.get("base"))
            cm = self._num(st_ev.get("max"))
            if cb is None or cb <= 0 or cb > 200 or abs(cb - bs["EV"]) > 0.05:
                st_ev["base"] = ev_str
            if cm is None or cm <= 0 or cm > 200 or abs(cm - bs["EV"]) > 0.05:
                st_ev["max"] = ev_str

        if bs["CT"] > 0:
            st_ct = stats.setdefault("CT", {"max": "-", "base": "-"})
            ct_str = _fmt_pct(bs["CT"])
            cb = self._num(st_ct.get("base"))
            if cb is None or cb <= 0 or cb > 200 or abs(cb - bs["CT"]) > 0.05:
                st_ct["base"] = ct_str
            cm = self._num(st_ct.get("max"))
            if cm is not None and cm > 200:
                st_ct["max"] = "-"


class ClientRide:
    """Authoritative Thai-server Riding Mode items from digimonride.bin (web/thai_ride.json)."""

    def __init__(self, dex):
        p = HERE / "thai_ride.json"
        self.records = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        m = ClientMatcher(dex)
        self.by_slug = {}
        for cid, r in self.records.items():
            d = m.find(cid, r.get("name_th", ""))
            if d and d["slug"] not in self.by_slug:
                self.by_slug[d["slug"]] = {**r, "client_id": int(cid)}

    def apply(self, p):
        if not self.records:
            return
        cid = p.get("client_id") or SLUG_CLIENT_ALIAS.get(p["slug"]) or (self.by_slug.get(p["slug"]) or {}).get("client_id")
        rec = (self.records.get(str(cid)) if cid else None) or self.by_slug.get(p["slug"])
        if rec:
            if not p.get("client_id"):
                p["client_id"] = int(rec.get("client_id") or rec.get("type"))
            p["can_ride"] = "Yes"
            out = []
            for it in rec.get("items") or []:
                name = clean_item_name(it.get("name_th", ""))
                amt = it.get("amount") or 1
                out.append({
                    "name": "",
                    "th": f"{name} × {amt}" if amt > 1 else name,
                    "icon": it.get("icon", ""),
                    "qty": amt,
                    "client_item_id": it.get("id"),
                    "source": "thai_client",
                })
            p["ride_items"] = out
            p["ride_source"] = "ไฟล์เกมเซิร์ฟไทย"
        elif cid:
            p["can_ride"] = "No"
            p["ride_items"] = []
            p["ride_source"] = ""


_STAGE_NAME = {
    "In-Training": "อินเทรนนิ่ง", "Baby": "ทารก", "Rookie": "รุคกี้", "Rookie X": "รุคกี้ X",
    "Champion": "แชมเปี้ยน", "Champion X": "แชมเปี้ยน X", "Ultimate": "อัลติเมท", "Ultimate X": "อัลติเมท X",
    "Mega": "เมก้า", "Mega X": "เมก้า X", "Side Mega": "เมก้า (สายรอง)",
    "Burst Mode": "เบิร์สโหมด", "Burst Mode X": "เบิร์สโหมด X", "Jogress": "โจเกรส", "Jogress X": "โจเกรส X",
    "Armor": "อาร์เมอร์", "Variant": "วาเรียนท์", "H-Hybrid": "ไฮบริด (H)", "B-Hybrid": "ไฮบริด (B)",
    "A-Hybrid": "ไฮบริด (A)", "Z-Hybrid": "ไฮบริด (Z)",
}


def apply_client_names(digimon_list):
    """Set thai_name strictly from the Thai client's digimonname_str.json whenever a playable match exists."""
    from collections import Counter
    import thai_client_evo as E
    try:
        dn = E.digimon_names()
    except Exception:
        return
    raw = {}
    for p in digimon_list:
        cid = p.get("client_id")
        if cid and cid in dn:
            cn = re.sub(r"\s*ดิจิมอนใหม่\s*", "", dn[cid]).strip()
            if cn and not cn.startswith("กำจัด"):
                raw[p["slug"]] = cn
    pass1 = {}
    for p in digimon_list:
        s = p["slug"]
        cn = raw.get(s)
        if not cn:
            continue
        t = p.get("title", "")
        if ("Awaken" in t or str(p.get("client_id", "")).startswith("67")) and "อะเวคเค่น" not in cn and "ชิน" not in cn:
            cn = f"{cn} (อะเวคเค่น)"
        elif "Jogress" in t and "โจเกรส" not in cn:
            cn = f"{cn} (โจเกรส)"
        elif "Fusion" in t and "ฟิวชั่น" not in cn:
            cn = f"{cn} (ฟิวชั่น)"
        elif "Original" in t and "ออริจินัล" not in cn:
            cn = f"{cn} (ออริจินัล)"
        elif "King Ver." in t:
            cn = f"{cn} (คิง)"
        pass1[s] = cn
    counts = Counter(pass1.values())
    for p in digimon_list:
        s = p["slug"]
        cn = pass1.get(s)
        if not cn:
            continue
        if counts[cn] > 1 and s not in ("OuRyumon", "OuRyuumon") and not any(w in cn for w in ("แชมเปี้ยน", "อัลติเมท", "เมก้า", "รุคกี้", "ร่าง")):
            st = _STAGE_NAME.get(p.get("form", ""), "")
            if st:
                cn = f"{cn} ({st})"
        p["thai_name"] = cn
        p["thai_name_unofficial"] = False
