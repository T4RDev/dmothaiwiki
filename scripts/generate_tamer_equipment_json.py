# -*- coding: utf-8 -*-
# Complete 100% Thai Server Tamer Equipment & All Upgrade Levels Generator
# Structured strictly according to https://dmowiki.com/Clothing & Thai Client Data
import json, os, re

BASE_DIR = 'G:/DMOWiki'
SRC_ITEMS = os.path.join(BASE_DIR, 'CrackDMO/out_json/language/item_str.json')
OUT_FILE_1 = os.path.join(BASE_DIR, 'Web_Scraper/data/tamer_equipment.json')
OUT_FILE_2 = os.path.join(BASE_DIR, 'Web_Scraper/web/static/data/tamer_equipment.json')
IMAGES_DIR = os.path.join(BASE_DIR, 'Web_Scraper/output/images')
CLIENT_IMAGES_DIR = os.path.join(IMAGES_DIR, 'client_items')

raw_items = json.load(open(SRC_ITEMS, encoding='utf-8'))
item_map = {it['id']: it['fields'] for it in raw_items}

def clean_desc(desc):
    if not desc:
        return ''
    cleaned = re.sub(r'@<tc:[^>]*>', '', desc)
    cleaned = re.sub(r'@</tc>', '', cleaned)
    cleaned = cleaned.replace('\r\n', '\n').strip()
    return cleaned

def get_name(iid, default_name=''):
    if iid in item_map:
        return item_map[iid][0].replace('\n', ' ').strip()
    return default_name

def get_desc(iid, default_desc=''):
    if iid in item_map and len(item_map[iid]) > 2:
        return clean_desc(item_map[iid][2])
    return default_desc

def client_icon(iid):
    p = os.path.join(CLIENT_IMAGES_DIR, f"{iid}.png")
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return f"/images/client_items/{iid}.png"
    return "/images/client_items/5050.png"

def wiki_icon(filename, fallback_iid=None):
    p = os.path.join(IMAGES_DIR, filename)
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return f"/images/{filename}"
    if fallback_iid:
        return client_icon(fallback_iid)
    return "/images/client_items/5050.png"

def make_piece(iid, slot_label, grade_label=None):
    name = get_name(iid)
    p = {
        'name': name,
        'iid': iid,
        'slot': slot_label,
        'icon': client_icon(iid)
    }
    if grade_label:
        p['grade'] = grade_label
    return p

categories = []

# =========================================================================
# 1. ส่วนหัว (Headgear)
# =========================================================================
head_items = [
    {
        'id': 'head_four_beasts_ornaments',
        'name': 'เครื่องประดับศีรษะของ 4 สัตว์เทพ (Four Holy Beasts Ornaments)',
        'type': 'ส่วนหัว (Head)',
        'duration': 'ถาวร (Permanent)',
        'icon': wiki_icon('Xuanwumon\'s_Aquatic_Ornament.png', 48010),
        'desc': 'เครื่องประดับส่วนหัวที่เปี่ยมด้วยพลังของ 4 สัตว์เทพ ได้แก่ เชนวูมอน, ซูเซมอน, ไบฟูมอน และจินลอนมอน ดรอปจากเรดบอสดันเจี้ยนระดับยาก',
        'source': 'ดรอปจากบอสเรดในดันเจี้ยน 4 สัตว์เทพ ระดับยาก (Hard Mode)',
        'stats': {
            'เชนวูมอน (Xuanwumon\'s Aquatic Ornament)': 'Tamer AT +50, EXP +50%, แอตทริบิวต์ 120% (2 ช่อง)',
            'ซูเซมอน (Zhuqiaomon\'s Infernal Ornament)': 'Tamer AT +100, EXP +200%, แอตทริบิวต์ 120% (2 ช่อง)',
            'ไบฟูมอน (Baihumon\'s Flawless Ornament)': 'Tamer AT +50, EXP +50%, แอตทริบิวต์ 120% (2 ช่อง)',
            'จินลอนมอน (Qinglongmon\'s Thunder Ornament)': 'Tamer AT +50, EXP +50%, แอตทริบิวต์ 120% (2 ช่อง)'
        },
        'pieces': [
            {'name': 'เครื่องประดับแห่งวารีของเชนวูมอน', 'slot': 'ส่วนหัว', 'grade': 'เชนวูมอน', 'icon': wiki_icon('Xuanwumon\'s_Aquatic_Ornament.png')},
            {'name': 'เครื่องประดับแห่งเพลิงนรกของซูเซมอน', 'slot': 'ส่วนหัว', 'grade': 'ซูเซมอน', 'icon': wiki_icon('Zhuqiaomon\'s_Infernal_Ornament.png')},
            {'name': 'เครื่องประดับอันไร้ที่ติของไบฟูมอน', 'slot': 'ส่วนหัว', 'grade': 'ไบฟูมอน', 'icon': wiki_icon('Baihumon\'s_Flawless_Ornament.png')},
            {'name': 'เครื่องประดับสายฟ้าของจินลอนมอน', 'slot': 'ส่วนหัว', 'grade': 'จินลอนมอน', 'icon': wiki_icon('Qinglongmon\'s_Thunder_Hair_Accessory.png')}
        ]
    },
    {
        'id': 'head_soulmon_hat',
        'name': 'หมวกโซลมอน / ฮาโลวีน (Soulmon / Halloween Hat)',
        'type': 'ส่วนหัว (Head)',
        'duration': '30 วัน / ถาวร',
        'icon': wiki_icon('Spooky_Soulmon\'s_Robe_(30_days).png', 1001),
        'desc': 'หมวกแม่มดโซลมอนจากกิจกรรมฮาโลวีน เพิ่มค่าประสบการณ์ EXP ให้แก่เทมเมอร์อย่างมาก',
        'source': 'กิจกรรมฮาโลวีน / แคชช็อป / กิจกรรมล็อกอิน',
        'stats': {
            'ค่า EXP เทมเมอร์': '+100%',
            'อัตราการสวมใส่แอตทริบิวต์': '115%',
            'ช่องใส่หินคุณลักษณะ': '1 ช่อง'
        }
    },
    {
        'id': 'head_fashion_headphones',
        'name': 'หูฟังแฟชั่น (Headphones Collection)',
        'type': 'ส่วนหัว / แฟชั่น (Head/Fashion)',
        'duration': '30 วัน / ถาวร',
        'icon': client_icon(1001),
        'desc': get_desc(1001, 'หูฟังที่ช่วยให้เทมเมอร์เพลิดเพลินไปกับเสียงดนตรีขณะผจญภัย มีทั้งแบบธรรมดาและแบบแฟชั่นสีต่างๆ'),
        'source': 'ซื้อจาก NPC ร้านค้าในหมู่บ้านโยโกฮาม่า / แคชช็อป',
        'stats': {
            'หูฟังแบบธรรมดา': 'อัตราแอตทริบิวต์ 70%, 1 ช่องหินคุณลักษณะ',
            'หูฟังแบบแฟชั่น (แดง/ฟ้า)': 'อัตราแอตทริบิวต์ 100%, 2 ช่องหินคุณลักษณะ',
            'หูฟังแบบมีโน้ตดนตรี': 'อัตราแอตทริบิวต์ 120%, 2 ช่องหินคุณลักษณะ, EXP +50%'
        },
        'pieces': [
            make_piece(1001, 'ส่วนหัว', 'สีดำ'),
            make_piece(1002, 'ส่วนหัว', 'สีแดง'),
            make_piece(1103, 'ส่วนหัว', 'สีฟ้า'),
            make_piece(1004, 'ส่วนหัว', 'โน้ตดนตรี')
        ]
    },
    {
        'id': 'head_cat_ears_sunglasses',
        'name': 'ที่คาดผมหูแมว & แว่นกันแดด & หน้ากากแฟนซี (Fashion Headwear)',
        'type': 'ส่วนหัว / แฟชั่น (Fashion)',
        'duration': '30 วัน / ถาวร',
        'icon': wiki_icon('Cat_Ears.png', 1001),
        'desc': 'อุปกรณ์แฟชั่นส่วนหัวยอดนิยม ช่วยเพิ่มความน่ารักและความเท่ให้แก่ตัวละครเทมเมอร์ พร้อมช่องใส่หินคุณลักษณะ',
        'source': 'กิจกรรมพิเศษ / แคชช็อป / แลกเปลี่ยนเหรียญอีเวนต์',
        'stats': {
            'ที่คาดผมหูแมว': 'อัตราแอตทริบิวต์ 100%, 2 ช่องหินคุณลักษณะ, EXP +30%',
            'แว่นตากันแดด (Sunglasses)': 'อัตราแอตทริบิวต์ 100%, 2 ช่องหินคุณลักษณะ',
            'หน้ากากพัมพ์กินมอน [30 วัน]': 'EXP +100%, 1 ช่องหินคุณลักษณะ'
        }
    }
]
categories.append({
    'id': 'head',
    'name': 'ส่วนหัว (Headgear)',
    'desc': 'อุปกรณ์สวมใส่ส่วนศีรษะและแฟชั่นหมวก หูฟัง แว่นตา เพิ่ม EXP เทมเมอร์ พลังโจมตี และมีช่องใส่หินคุณลักษณะหมวก',
    'icon': client_icon(48010),
    'items': head_items
})

# =========================================================================
# 2. เสื้อ (Tops / Upper)
# =========================================================================
top_items = [
    {
        'id': 'top_unlimited_advanced',
        'name': 'เสื้อยืดขั้นสูงแบบไร้ขีดจำกัด (Unlimited Advanced T-Shirt [30 days])',
        'type': 'เสื้อ (Top)',
        'duration': '30 วัน',
        'icon': wiki_icon('Unlimited_Advanced_T_-shirt_[30_days].png', 10215),
        'desc': 'เสื้อยืดระดับสูงที่มอบพลังชีวิตให้แก่เทมเมอร์อย่างมหาศาล พร้อมช่องใส่หินคุณลักษณะเสื้อถึง 3 ช่อง',
        'source': 'ของรางวัลจากดันเจี้ยน ดิจิมอนอารีน่า (Digimon Arena Mary)',
        'stats': {
            'พลังชีวิตเทมเมอร์ (Tamer HP)': '+800',
            'อัตราการสวมใส่แอตทริบิวต์': '100%',
            'ช่องใส่หินคุณลักษณะ': '3 ช่อง'
        }
    },
    {
        'id': 'top_four_beasts_tops',
        'name': 'เสื้อและเสื้อฮู้ดของ 4 สัตว์เทพ (Four Holy Beasts Tops & Hoodies)',
        'type': 'เสื้อ (Top)',
        'duration': 'ถาวร / 30 วัน',
        'icon': wiki_icon('Xuanwumon_Hooded_Shirt.png', 48020),
        'desc': 'เสื้อและเสื้อฮู้ดที่เปี่ยมไปด้วยพลังธาตุของ 4 สัตว์เทพ ดรอปจากเรดบอสดันเจี้ยน 4 สัตว์เทพ',
        'source': 'ดรอปจากบอสเรดในดันเจี้ยน 4 สัตว์เทพ ระดับยาก (Hard Mode)',
        'stats': {
            'เสื้อฮู้ดแห่งวารีของเชนวูมอน': 'Tamer HP +1,100, แอตทริบิวต์ 120% (3 ช่อง)',
            'เสื้อเพลิงนรกของซูเซมอน': 'Tamer HP +1,100, แอตทริบิวต์ 120% (3 ช่อง)',
            'เสื้อฮู้ดอันไร้ที่ติของไบฟูมอน': 'Tamer HP +1,100, แอตทริบิวต์ 120% (3 ช่อง)',
            'เสื้อฮู้ดสายฟ้าของจินลอนมอน': 'Tamer HP +1,100, แอตทริบิวต์ 120% (3 ช่อง)'
        },
        'pieces': [
            {'name': 'เสื้อฮู้ดแห่งวารีของเชนวูมอน', 'slot': 'เสื้อ', 'grade': 'เชนวูมอน', 'icon': wiki_icon('Xuanwumon\'s_Aquatic_Hooded_Shirt.png')},
            {'name': 'เสื้อเพลิงของซูเซมอน', 'slot': 'เสื้อ', 'grade': 'ซูเซมอน', 'icon': wiki_icon('Flame_Top_of_Zhuqiaomon.png')},
            {'name': 'เสื้อฮู้ดอันไร้ที่ติของไบฟูมอน', 'slot': 'เสื้อ', 'grade': 'ไบฟูมอน', 'icon': wiki_icon('Baihumon\'s_Flawless_Hooded_Shirt.png')},
            {'name': 'เสื้อฮู้ดสายฟ้าของจินลอนมอน', 'slot': 'เสื้อ', 'grade': 'จินลอนมอน', 'icon': wiki_icon('Qinglongmon\'s_Radiant_Hoodie.png')}
        ]
    },
    {
        'id': 'top_standard_tshirts',
        'name': 'เสื้อยืดฝึกหัด & เสื้อยืดทั่วไป (Standard T-Shirts)',
        'type': 'เสื้อ (Top)',
        'duration': 'ถาวร / 30 วัน',
        'icon': client_icon(10215),
        'desc': get_desc(10215, 'เสื้อยืดสำหรับเทมเมอร์ สามารถสวมใส่เพื่อเพิ่มพลังชีวิตและใส่หินคุณลักษณะเสื้อได้'),
        'source': 'ซื้อจาก NPC คุณแม่ของโซระ ในหมู่บ้านโยโกฮาม่า / สแกนไข่ระดับสูง',
        'stats': {
            'เสื้อยืดทั่วไป': 'อัตราแอตทริบิวต์ 55%, 1 ช่องหินคุณลักษณะ',
            'เสื้อยืดนำโชค': 'อัตราแอตทริบิวต์ 70%, 2 ช่องหินคุณลักษณะ',
            'เสื้อยืดฝึกหัด': 'อัตราแอตทริบิวต์ 55%, 1 ช่องหินคุณลักษณะ'
        },
        'pieces': [
            make_piece(2001, 'เสื้อ', 'ลายทหาร'),
            make_piece(2002, 'เสื้อ', 'สกรีนลาย'),
            make_piece(2004, 'เสื้อ', 'ฝึกหัด'),
            make_piece(2005, 'เสื้อ', 'ฮู้ดดำ'),
            make_piece(2006, 'เสื้อ', 'ฮู้ดแดง'),
            make_piece(10215, 'เสื้อ', 'เสื้อยืด')
        ]
    }
]
categories.append({
    'id': 'top',
    'name': 'เสื้อ (Tops / Upper)',
    'desc': 'อุปกรณ์สวมใส่ส่วนเสื้อและเสื้อฮู้ด ช่วยเพิ่มค่าพลังชีวิตเทมเมอร์ (Tamer HP) และใส่หินคุณลักษณะเพิ่ม Max HP ได้ถึง 3 ช่อง',
    'icon': client_icon(48020),
    'items': top_items
})

# =========================================================================
# 3. กางเกง (Bottoms / Pants)
# =========================================================================
bottom_items = [
    {
        'id': 'bottom_four_beasts_pants',
        'name': 'กางเกงขาสั้นของ 4 สัตว์เทพ (Four Holy Beasts Short Pants)',
        'type': 'กางเกง (Bottom)',
        'duration': 'ถาวร / 30 วัน',
        'icon': wiki_icon('Flame_Pants_of_Zhuqiaomon.png', 48025),
        'desc': 'กางเกงขาสั้นที่บรรจุพลังแห่งธาตุของ 4 สัตว์เทพ เพิ่มค่าดิจิโซล (DS) ของเทมเมอร์อย่างมหาศาล',
        'source': 'ดรอปจากบอสเรดในดันเจี้ยน 4 สัตว์เทพ ระดับยาก (Hard Mode)',
        'stats': {
            'กางเกงขาสั้นแห่งวารีของเชนวูมอน': 'Tamer DS +1,100, แอตทริบิวต์ 120% (3 ช่อง)',
            'กางเกงขาสั้นเพลิงนรกของซูเซมอน': 'Tamer DS +1,100, แอตทริบิวต์ 120% (3 ช่อง)',
            'กางเกงขาสั้นอันไร้ที่ติของไบฟูมอน': 'Tamer DS +1,100, แอตทริบิวต์ 120% (3 ช่อง)',
            'กางเกงขาสั้นสายฟ้าของจินลอนมอน': 'Tamer DS +1,100, แอตทริบิวต์ 120% (3 ช่อง)'
        },
        'pieces': [
            {'name': 'กางเกงขาสั้นแห่งวารีของเชนวูมอน', 'slot': 'กางเกง', 'grade': 'เชนวูมอน', 'icon': wiki_icon('Xuanwumon\'s_Aquatic_Short_Pants.png')},
            {'name': 'กางเกงขาสั้นเพลิงของซูเซมอน', 'slot': 'กางเกง', 'grade': 'ซูเซมอน', 'icon': wiki_icon('Flame_Pants_of_Zhuqiaomon.png')},
            {'name': 'กางเกงขาสั้นอันไร้ที่ติของไบฟูมอน', 'slot': 'กางเกง', 'grade': 'ไบฟูมอน', 'icon': wiki_icon('Baihumon\'s_Flawless_Short_Pants.png')},
            {'name': 'กางเกงขาสั้นสายฟ้าของจินลอนมอน', 'slot': 'กางเกง', 'grade': 'จินลอนมอน', 'icon': wiki_icon('Qinglongmon\'s_Thunder_Short_Pants.png')}
        ]
    },
    {
        'id': 'bottom_standard_pants',
        'name': 'กางเกงขาสั้น & กางเกงยีนส์เดนิม (Standard Pants & Jeans)',
        'type': 'กางเกง (Bottom)',
        'duration': 'ถาวร / 30 วัน',
        'icon': client_icon(14001),
        'desc': get_desc(14001, 'กางเกงสำหรับเทมเมอร์ ช่วยเพิ่มความคล่องตัวและใส่หินคุณลักษณะกางเกงเพื่อเพิ่ม DS'),
        'source': 'ซื้อจาก NPC คุณแม่ของโซระ / สแกนไข่ดิจิมอนระดับสูง',
        'stats': {
            'กางเกงขาสั้นทั่วไป': 'อัตราแอตทริบิวต์ 55%, 2 ช่องหินคุณลักษณะ',
            'กางเกงขาสั้นลายทหาร': 'อัตราแอตทริบิวต์ 70%, 2 ช่องหินคุณลักษณะ',
            'กางเกงยีนส์ผ้าเดนิม': 'อัตราแอตทริบิวต์ 70%, 2 ช่องหินคุณลักษณะ'
        },
        'pieces': [
            make_piece(3001, 'กางเกง', 'ลายทหาร'),
            make_piece(3002, 'กางเกง', 'ยีนส์เดนิม'),
            make_piece(3003, 'กางเกง', 'ยีนส์ธรรมดา'),
            make_piece(3004, 'กางเกง', 'สีดำ'),
            make_piece(14001, 'กางเกง', 'สีแดง'),
            make_piece(14007, 'กางเกง', 'สีฟ้า'),
            make_piece(14013, 'กางเกง', 'สีเขียว'),
            make_piece(14019, 'กางเกง', 'สีเหลือง')
        ]
    }
]
categories.append({
    'id': 'bottom',
    'name': 'กางเกง (Bottoms / Pants)',
    'desc': 'อุปกรณ์สวมใส่ส่วนกางเกง ช่วยเพิ่มค่าดิจิโซลเทมเมอร์ (Tamer DS) และมีช่องใส่หินคุณลักษณะกางเกง',
    'icon': client_icon(48025),
    'items': bottom_items
})

# =========================================================================
# 4. ถุงมือ (Gloves)
# =========================================================================
glove_items = [
    {
        'id': 'gloves_power',
        'name': 'พาวเวอร์โกลฟ (Power Gloves)',
        'type': 'ถุงมือ (Gloves)',
        'duration': '1 วัน / 7 วัน / 15 วัน / 30 วัน / ถาวร',
        'icon': wiki_icon('20180620075346!Tape.png', 13001),
        'desc': 'ถุงมือที่ช่วยเพิ่มพลังโจมตีและเพิ่มค่าประสบการณ์ EXP ให้แก่เทมเมอร์และดิจิมอน นิยมใส่หิน AT สูงสุด +300 ต่อช่อง',
        'source': 'NPC ดิจิทามามอน ที่ศูนย์บัญชาการ DATS / แคชช็อป',
        'stats': {
            'อัตราการสวมใส่แอตทริบิวต์': '100% (แบบจำกัดเวลา) / 55% (แบบถาวร)',
            'ค่า EXP เทมเมอร์': '+50%',
            'ช่องใส่หินคุณลักษณะ': '2 ช่อง'
        }
    },
    {
        'id': 'gloves_four_beasts',
        'name': 'ถุงมือของ 4 สัตว์เทพ (Four Holy Beasts Gloves)',
        'type': 'ถุงมือ (Gloves)',
        'duration': 'ถาวร (Permanent)',
        'icon': wiki_icon('Baihumon\'s_Flawless_Gloves.png', 48030),
        'desc': 'ถุงมือที่สืบทอดพลังแห่ง 4 สัตว์เทพ มีช่องใส่หินคุณลักษณะ 2-3 ช่อง พร้อมอัตราการสวมใส่แอตทริบิวต์สูงสุด',
        'source': 'ดรอปจากบอสเรดในดันเจี้ยน 4 สัตว์เทพ ระดับยาก (Hard Mode)',
        'stats': {
            'ถุงมือแห่งวารีของเชนวูมอน': 'Tamer AT +50, แอตทริบิวต์ 120% (3 ช่อง)',
            'ถุงมือเพลิงนรกของซูเซมอน': 'Tamer AT +50, แอตทริบิวต์ 120% (3 ช่อง)',
            'ถุงมืออันไร้ที่ติของไบฟูมอน': 'Tamer AT +50, แอตทริบิวต์ 120% (3 ช่อง)',
            'ถุงมือสายฟ้าของจินลอนมอน': 'Tamer AT +50, แอตทริบิวต์ 120% (3 ช่อง)'
        },
        'pieces': [
            {'name': 'ถุงมือแห่งวารีของเชนวูมอน', 'slot': 'ถุงมือ', 'grade': 'เชนวูมอน', 'icon': wiki_icon('Xuanwumon\'s_Aquatic_Gloves.png')},
            {'name': 'ถุงมือเพลิงของซูเซมอน', 'slot': 'ถุงมือ', 'grade': 'ซูเซมอน', 'icon': wiki_icon('Flame_Gloves_of_Zhuqiaomon.png')},
            {'name': 'ถุงมืออันไร้ที่ติของไบฟูมอน', 'slot': 'ถุงมือ', 'grade': 'ไบฟูมอน', 'icon': wiki_icon('Baihumon\'s_Flawless_Gloves.png')},
            {'name': 'ถุงมือสายฟ้าของจินลอนมอน', 'slot': 'ถุงมือ', 'grade': 'จินลอนมอน', 'icon': wiki_icon('Qinglongmon\'s_Thunder_Gloves.png')}
        ]
    },
    {
        'id': 'gloves_digisoul_tape',
        'name': 'ถุงมือดิจิโซล & ผ้าพันมือทุกสี (Digisoul Gloves & Tapes)',
        'type': 'ถุงมือ (Gloves)',
        'duration': 'ถาวร / 60 วัน',
        'icon': client_icon(4101),
        'desc': 'ถุงมือและผ้าพันมือมาตรฐาน ช่วยเสริมพลังโจมตีและเพิ่มช่องใส่หินคุณลักษณะถุงมือ',
        'source': 'ซื้อจาก NPC มัดฟริจิมอน / ร้านค้าทั่วไป',
        'stats': {
            'ผ้าพันมือทั่วไป': 'อัตราแอตทริบิวต์ 55%, 2 ช่องหินคุณลักษณะ',
            'ถุงมือดิจิโซล (แดง/ฟ้า/เขียว/เหลือง/ดำ)': 'อัตราแอตทริบิวต์ 70%, 2 ช่องหินคุณลักษณะ'
        },
        'pieces': [
            make_piece(4101, 'ถุงมือ', 'สีแดง'),
            make_piece(4102, 'ถุงมือ', 'สีฟ้า'),
            make_piece(4103, 'ถุงมือ', 'สีเขียว'),
            make_piece(4104, 'ถุงมือ', 'สีเหลือง'),
            make_piece(4105, 'ถุงมือ', 'สีดำ'),
            make_piece(13001, 'ผ้าพันมือ', 'สีแดง'),
            make_piece(13005, 'ผ้าพันมือ', 'สีฟ้า'),
            make_piece(13017, 'ผ้าพันมือ', 'สีดำ'),
            make_piece(11021, 'ถุงมือ', 'ทะเลทราย 60D')
        ]
    }
]
categories.append({
    'id': 'gloves',
    'name': 'ถุงมือ (Gloves)',
    'desc': 'อุปกรณ์สวมใส่ส่วนถุงมือและผ้าพันมือ ใช้สำหรับใส่หินคุณลักษณะถุงมือเพื่อเพิ่มพลังโจมตี (AT) สูงสุดในเกม',
    'icon': client_icon(48030),
    'items': glove_items
})

# =========================================================================
# 5. รองเท้า (Shoes)
# =========================================================================
shoe_items = [
    {
        'id': 'shoes_four_beasts_upgrade_line',
        'name': 'รองเท้าแห่งสี่สัตว์เทพ (Four Holy Beasts Shoes - แสดงครบทุกเลเวล [48031-48035])',
        'type': 'รองเท้าเสริมแกร่ง (Upgradable Shoes)',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(48035),
        'icon_id': 48035,
        'desc': get_desc(48035, 'รองเท้าที่สัมผัสได้ถึงพลังของสี่สัตว์เทพ อุปกรณ์ที่สามารถเสริมแกร่งได้ เมื่อใช้งานเป็นเซ็ตพลังของสี่สัตว์เทพที่ศักดิ์สิทธิ์จะปลดปล่อยออกมา สามารถเสริมแกร่งได้ตั้งแต่ระดับปกติไปจนถึงอัลติเมท'),
        'source': 'ดรอปจากบอสในดันเจี้ยน 4 สัตว์เทพ (ระดับยาก) หรือคราฟต์ที่ NPC ดอลฟิน ศูนย์บัญชาการ DATS',
        'stats': {
            'ระดับปกติ [48031]': 'Movement Speed +20%, Max HP +100, 1 ช่องหินคุณลักษณะ',
            'ระดับแรร์ [48032]': 'Movement Speed +25%, Max HP +200, 1 ช่องหินคุณลักษณะ',
            'ระดับยูนีค [48033]': 'Movement Speed +28%, Max HP +300, 2 ช่องหินคุณลักษณะ',
            'ระดับเลเจนด์ [48034]': 'Movement Speed +30%, Max HP +400, 2 ช่องหินคุณลักษณะ',
            'ระดับอัลติเมท [48035]': 'Movement Speed +35%, Max HP +500, 2 ช่องหินคุณลักษณะ (BiS)'
        },
        'pieces': [
            make_piece(48031, 'ระดับ 1', 'ปกติ'),
            make_piece(48032, 'ระดับ 2', 'แรร์'),
            make_piece(48033, 'ระดับ 3', 'ยูนีค'),
            make_piece(48034, 'ระดับ 4', 'เลเจนด์'),
            make_piece(48035, 'ระดับ 5 (Max)', 'อัลติเมท')
        ],
        'notes': 'เป็นรองเท้าที่ดีที่สุดในเกมเซิร์ฟไทย และเป็นชิ้นส่วนสำคัญในการเปิดใช้งานเซ็ตเอฟเฟกต์ครบ 6 ชิ้นของ 4 สัตว์เทพ & ฟานลองมอน'
    },
    {
        'id': 'shoes_desert_shiny',
        'name': 'รองเท้าทะเลทรายที่เปล่งประกาย 60 วัน (Shiny Desert Shoes 60D)',
        'type': 'รองเท้า (Shoes)',
        'duration': '60 วัน',
        'icon': client_icon(11022),
        'desc': get_desc(11022, 'รองเท้าที่ผลิตขึ้นจากผลึกทรายเปล่งประกายในทวีปเซิร์ฟเวอร์ เพิ่มความเร็วในการเคลื่อนที่อย่างมาก'),
        'source': 'แลกเปลี่ยน 30 เหรียญทะเลทรายที่เปล่งประกาย กับ NPC วิซาร์ดมอน ในทะเลทรายทวีปเซิร์ฟเวอร์',
        'stats': {
            'ความเร็วในการเคลื่อนที่ (Movement Speed)': '+30%',
            'อัตราการสวมใส่แอตทริบิวต์': '115%',
            'ช่องใส่หินคุณลักษณะ': '1 ช่อง'
        }
    },
    {
        'id': 'shoes_sports_collection',
        'name': 'รองเท้าผ้าใบกีฬา & รองเท้าแตะ (Sports Sneakers & Slippers)',
        'type': 'รองเท้า (Shoes)',
        'duration': 'ถาวร / 30 วัน',
        'icon': client_icon(4501),
        'desc': 'รองเท้าผ้าใบน้ำหนักเบาและรองเท้าแตะสำหรับเทมเมอร์ มีหลายสีให้เลือกใช้งาน',
        'source': 'ซื้อจากคุณแม่ของโซระ / แมรี่ / บาบามอน',
        'stats': {
            'รองเท้าผ้าใบกีฬา': 'Movement Speed +30%, 1 ช่องหินคุณลักษณะ',
            'รองเท้าแตะ': 'อัตราแอตทริบิวต์ 100%, 1 ช่องหินคุณลักษณะ'
        },
        'pieces': [
            make_piece(4501, 'รองเท้าผ้าใบ', 'สีแดง'),
            make_piece(4502, 'รองเท้าผ้าใบ', 'สีฟ้า'),
            make_piece(4503, 'รองเท้าผ้าใบ', 'สีเขียว'),
            make_piece(4504, 'รองเท้าผ้าใบ', 'สีเหลือง'),
            make_piece(4505, 'รองเท้าผ้าใบ', 'สีดำ'),
            make_piece(4506, 'รองเท้าผ้าใบ', 'สีขาว')
        ]
    }
]
categories.append({
    'id': 'shoes',
    'name': 'รองเท้า (Shoes)',
    'desc': 'อุปกรณ์สวมใส่ส่วนรองเท้า ช่วยเพิ่มความเร็วในการเคลื่อนที่ของเทมเมอร์ (Movement Speed) และมีช่องใส่หินคุณลักษณะรองเท้า',
    'icon': client_icon(48035),
    'items': shoe_items
})

# =========================================================================
# 6. ชุดเซ็ตสวมใส่ & ดันเจี้ยน (Set Clothing & Dungeon Sets)
# =========================================================================
# Four Holy Beasts Complete 6-Pieces with ALL 5 GRADES = 30 PIECES
holy_beasts_pieces_all_grades = [
    # Head 5 grades
    make_piece(48006, 'ส่วนหัว (Head)', 'ปกติ'),
    make_piece(48007, 'ส่วนหัว (Head)', 'แรร์'),
    make_piece(48008, 'ส่วนหัว (Head)', 'ยูนีค'),
    make_piece(48009, 'ส่วนหัว (Head)', 'เลเจนด์'),
    make_piece(48010, 'ส่วนหัว (Head)', 'อัลติเมท'),
    # Cape 5 grades
    make_piece(48011, 'เสื้อคลุม (Cape)', 'ปกติ'),
    make_piece(48012, 'เสื้อคลุม (Cape)', 'แรร์'),
    make_piece(48013, 'เสื้อคลุม (Cape)', 'ยูนีค'),
    make_piece(48014, 'เสื้อคลุม (Cape)', 'เลเจนด์'),
    make_piece(48015, 'เสื้อคลุม (Cape)', 'อัลติเมท'),
    # Top 5 grades
    make_piece(48016, 'เสื้อ (Top)', 'ปกติ'),
    make_piece(48017, 'เสื้อ (Top)', 'แรร์'),
    make_piece(48018, 'เสื้อ (Top)', 'ยูนีค'),
    make_piece(48019, 'เสื้อ (Top)', 'เลเจนด์'),
    make_piece(48020, 'เสื้อ (Top)', 'อัลติเมท'),
    # Bottom 5 grades
    make_piece(48021, 'กางเกง (Bottom)', 'ปกติ'),
    make_piece(48022, 'กางเกง (Bottom)', 'แรร์'),
    make_piece(48023, 'กางเกง (Bottom)', 'ยูนีค'),
    make_piece(48024, 'กางเกง (Bottom)', 'เลเจนด์'),
    make_piece(48025, 'กางเกง (Bottom)', 'อัลติเมท'),
    # Gloves 5 grades
    make_piece(48026, 'ถุงมือ (Gloves)', 'ปกติ'),
    make_piece(48027, 'ถุงมือ (Gloves)', 'แรร์'),
    make_piece(48028, 'ถุงมือ (Gloves)', 'ยูนีค'),
    make_piece(48029, 'ถุงมือ (Gloves)', 'เลเจนด์'),
    make_piece(48030, 'ถุงมือ (Gloves)', 'อัลติเมท'),
    # Shoes 5 grades
    make_piece(48031, 'รองเท้า (Shoes)', 'ปกติ'),
    make_piece(48032, 'รองเท้า (Shoes)', 'แรร์'),
    make_piece(48033, 'รองเท้า (Shoes)', 'ยูนีค'),
    make_piece(48034, 'รองเท้า (Shoes)', 'เลเจนด์'),
    make_piece(48035, 'รองเท้า (Shoes)', 'อัลติเมท')
]

set_clothing_items = [
    {
        'id': 'set_four_holy_beasts_ultimate',
        'name': 'ชุดเซ็ตสี่สัตว์เทพ & ฟานลองมอน (ครบเซ็ต 6 ชิ้น แสดงครบทั้ง 5 เกรดการเสริมแกร่ง รวม 30 ชิ้น)',
        'type': 'ชุดเซ็ตดันเจี้ยนระดับสูงสุด (BiS Set)',
        'dungeon': 'ฟานลองมอน & ดันเจี้ยน 4 สัตว์เทพ (ระดับยาก)',
        'icon': client_icon(48010),
        'icon_id': 48010,
        'desc': 'ชุดเซ็ตอุปกรณ์สวมใส่ที่ทรงพลังที่สุดในเกม DMO เซิร์ฟไทย รวม 4 เทพและฟานลองมอนเข้าด้วยกันเป็นเซ็ตเดียวไม่แยกดันเจี้ยน แสดงชิ้นส่วนครบทั้ง 6 ตำแหน่ง และครบทั้ง 5 ระดับการเสริมแกร่ง [ปกติ -> แรร์ -> ยูนีค -> เลเจนด์ -> อัลติเมท] รวม 30 ชิ้นส่วนแท้จากไฟล์เกม',
        'source': 'ดรอปจากบอสเรดในดันเจี้ยนฟานลองมอน(ระดับยาก) และดันเจี้ยน 4 สัตว์เทพ(ระดับยาก) หรือคราฟต์ที่ NPC ดอลฟิน ศูนย์บัญชาการ DATS',
        'duration': 'ถาวร (Permanent)',
        'stats': {
            '1. มงกุฎศักดิ์สิทธิ์ของฟานลอนมอน [อัลติเมท 48010]': 'AT +300, EXP เทมเมอร์ +200%, 2 ช่องหินคุณลักษณะหมวก',
            '2. เสื้อคลุมขนนกฟีนิกซ์ของซูเซมอน [อัลติเมท 48015]': 'Skill Damage +15%, AT +300, 2 ช่องหินคุณลักษณะ',
            '3. เกราะแห่งห้วงมหาสมุทรของเชนวูมอน [อัลติเมท 48020]': 'Max HP +1,500, Defense +150, 2 ช่องหินคุณลักษณะเสื้อ',
            '4. กางเกงแห่งสายฟ้าของจินลอนมอน [อัลติเมท 48025]': 'Max DS +1,500, AT +200, 2 ช่องหินคุณลักษณะกางเกง',
            '5. สนับมือศักดิ์สิทธิ์ของไบฟูมอน [อัลติเมท 48030]': 'AT +400, Critical Rate +10%, 2 ช่องหินคุณลักษณะถุงมือ',
            '6. รองเท้าแห่งสี่สัตว์เทพ [อัลติเมท 48035]': 'Movement Speed +35%, Max HP +500, 2 ช่องหินคุณลักษณะรองเท้า'
        },
        'pieces': holy_beasts_pieces_all_grades,
        'set_bonus': 'เมื่อสวมใส่ครบเซ็ต 6 ชิ้น [อัลติเมท]: เพิ่ม Max HP +2,000, AT +800, Skill Damage +25%, Movement Speed +40%, EXP เทมเมอร์ +300% (เซ็ตที่ดีที่สุดอันดับ 1 ในเกม DMO เซิร์ฟไทย)'
    },
    {
        'id': 'set_digimon_kaiser',
        'name': 'ชุดเซ็ตดิจิมอนไกเซอร์ (Digimon Kaiser Set)',
        'type': 'ชุดเซ็ตดันเจี้ยน & กิจกรรม',
        'dungeon': 'ฐานทัพดิจิมอนไกเซอร์ (Digimon Kaiser Lab)',
        'icon': client_icon(181201),
        'icon_id': 181201,
        'desc': 'ชุดเซ็ตของจักรพรรดิดิจิมอน ประกอบด้วยแส้ไกเซอร์, เครื่องแต่งกายไกเซอร์ (HP/AT/SCD), แว่นตาไกเซอร์, หินแล็บ และแหวนโอนิกซ์ดำ',
        'source': 'ดันเจี้ยนห้องแล็บดิจิมอนไกเซอร์ หรือกิจกรรมพิเศษ',
        'duration': 'ถาวร / 30 วัน',
        'stats': {
            'แส้ของดิจิมอนไกเซอร์ [47375]': 'Skill Damage +15%, AT +300',
            'เครื่องแต่งกายของดิจิมอนไกเซอร์ [AT: 181201]': 'AT +700, EXP +200%',
            'เครื่องแต่งกายของดิจิมอนไกเซอร์ [HP: 181199]': 'HP +1,000, EXP +200%',
            'เครื่องแต่งกายของดิจิมอนไกเซอร์ [SCD: 181203]': 'Skill Damage +15%, Max HP +600',
            'แว่นตาของดิจิมอนไกเซอร์': 'เพิ่ม Hit Rate (HT) สูงสุด +1,500',
            'แหวนโอนิกซ์ดำ [47471]': 'แหวน 4 ออปชั่น ค่าสเตตัสระดับสูง'
        },
        'pieces': [
            make_piece(47375, 'อาวุธ/แส้', 'ไกเซอร์'),
            make_piece(181201, 'ชุดคอสตูม', 'สาย AT'),
            make_piece(181199, 'ชุดคอสตูม', 'สาย HP'),
            make_piece(181203, 'ชุดคอสตูม', 'สาย SCD'),
            make_piece(47545, 'แว่นตา', 'Lv 5 [HT]'),
            make_piece(47471, 'แหวน', 'โอนิกซ์ดำ')
        ],
        'set_bonus': 'โบนัสเซ็ตไกเซอร์: Skill Damage +20%, Tamer AT +500, Max HP +1,500'
    },
    {
        'id': 'set_frontier_spirits',
        'name': 'ชุดเซ็ตสปิริตแห่งฟรอนเทียร์ (Frontier Spirit Sets - 5 ธาตุ)',
        'type': 'ชุดเซ็ตสปิริตดันเจี้ยน',
        'dungeon': 'ดันเจี้ยนสปิริต & กิจกรรมฟรอนเทียร์',
        'icon': client_icon(47692),
        'icon_id': 47692,
        'desc': 'ชุดเซ็ตพลังแห่ง 10 นักรบในตำนานแบ่งออกเป็น 5 ธาตุหลัก ได้แก่ ไฟ (Agunimon), แสงสว่าง (Lobomon), น้ำแข็ง (Kumamon), ลม (Kazemon) และสายฟ้า (Beetlemon)',
        'source': 'เปิดจากกล่องอุปกรณ์สปิริต [47692] หรือแลกเปลี่ยนที่ NPC ฟรอนเทียร์',
        'duration': 'ถาวร / 30 วัน',
        'stats': {
            'Spirit of Fire Set (ไฟ)': 'เพิ่มพลังโจมตีธาตุไฟ +20%, Skill Damage +10%, AT +250',
            'Spirit of Light Set (แสงสว่าง)': 'เพิ่มพลังโจมตีธาตุแสง +20%, Skill Damage +10%, AT +250',
            'Spirit of Ice Set (น้ำแข็ง)': 'เพิ่มพลังชีวิต Max HP +2,000, Defense +200',
            'Spirit of Wind Set (สายลม)': 'เพิ่มความเร็วโจมตี (AS) +10%, Movement Speed +30%',
            'Spirit of Thunder Set (สายฟ้า)': 'เพิ่ม Critical Damage +15%, AT +300'
        },
        'pieces': [
            make_piece(47692, 'กล่องเซ็ต', 'สปิริต'),
            {'name': 'เซ็ตสปิริตแห่งไฟ (Agunimon Set)', 'slot': 'ครบ 6 ชิ้น', 'grade': 'ไฟ', 'icon': wiki_icon('20240106183939!The-Cold-Never-Bothered-Me-Anyway-Equipment-Set.png')},
            {'name': 'เซ็ตสปิริตแห่งแสงสว่าง (Lobomon Set)', 'slot': 'ครบ 6 ชิ้น', 'grade': 'แสงสว่าง', 'icon': client_icon(47692)},
            {'name': 'เซ็ตสปิริตแห่งน้ำแข็ง (Kumamon Set)', 'slot': 'ครบ 6 ชิ้น', 'grade': 'น้ำแข็ง', 'icon': client_icon(47692)},
            {'name': 'เซ็ตสปิริตแห่งสายลม (Kazemon Set)', 'slot': 'ครบ 6 ชิ้น', 'grade': 'สายลม', 'icon': client_icon(47692)},
            {'name': 'เซ็ตสปิริตแห่งสายฟ้า (Beetlemon Set)', 'slot': 'ครบ 6 ชิ้น', 'grade': 'สายฟ้า', 'icon': client_icon(47692)}
        ],
        'set_bonus': 'โบนัสเซ็ต 6 ชิ้น: เพิ่มความเสียหายสกิลของดิจิมอนตามธาตุตรงสาย +25%, Max HP +1,500, EXP +100%'
    },
    {
        'id': 'set_nanomon_desert',
        'name': 'ชุดเซ็ตทะเลทราย & ดันเจี้ยนนาโนมอน (Nanomon Desert Set)',
        'type': 'ชุดเซ็ตดันเจี้ยนทะเลทราย',
        'dungeon': 'ทางวงกตของนาโนมอน (Nanomon Maze Hero)',
        'icon': client_icon(11021),
        'icon_id': 11021,
        'desc': 'ชุดเซ็ตทะเลทรายจากทางวงกตของนาโนมอน ประกอบด้วยถุงมือทะเลทราย, รองเท้าทะเลทราย, ต่างหูนาโนมอน และหินคุณลักษณะทะเลทราย',
        'source': 'ดรอปจากกล่องสมบัตินาโนมอน (Hero) และแลกเปลี่ยนกับวิซาร์ดมอนในทะเลทราย',
        'duration': '60 วัน / ถาวร',
        'stats': {
            'ถุงมือทะเลทรายที่เปล่งประกาย 60 วัน [11021]': 'AT +50, แอตทริบิวต์ 115% (1 ช่อง)',
            'รองเท้าทะเลทรายที่เปล่งประกาย 60 วัน [11022]': 'Movement Speed +30%, แอตทริบิวต์ 115% (1 ช่อง)',
            'ต่างหูที่เปล่งประกายของนาโนมอน [47246]': 'ต่างหู 4 ออปชั่น ค่าสูงสุดระดับดีเยี่ยม',
            'สร้อยคอที่เปล่งประกายของนาโนมอน [47066]': 'สร้อยคอ 4 ออปชั่น',
            'หินเสริมคุณลักษณะ AT/MS ทะเลทราย [11019/11020]': 'หินใส่ถุงมือและรองเท้าเพิ่มค่าสถานะพิเศษ'
        },
        'pieces': [
            make_piece(11021, 'ถุงมือ', '60 วัน'),
            make_piece(11022, 'รองเท้า', '60 วัน'),
            make_piece(47246, 'ต่างหู', 'นาโนมอน'),
            make_piece(47066, 'สร้อยคอ', 'นาโนมอน'),
            make_piece(11019, 'หินเสริม', 'AT ทะเลทราย'),
            make_piece(11020, 'หินเสริม', 'MS ทะเลทราย')
        ]
    },
    {
        'id': 'set_royal_base',
        'name': 'ชุดเซ็ตรอยัลเบส (Royal Base Equipment & Royal Bracelets Line)',
        'type': 'ชุดเซ็ตดันเจี้ยนระดับเอนด์เกม',
        'dungeon': 'รอยัลเบส (Royal Base)',
        'icon': client_icon(47214),
        'icon_id': 47214,
        'desc': 'อุปกรณ์ระดับสูงจากฐานทัพอัศวินศักดิ์สิทธิ์รอยัลไนท์ แสดงสายการอัปเกรดกำไลครบทั้ง 7 ขั้น ตั้งแต่กำไลสนิมเก่าๆ ไปจนถึงกำไล รอยัล:เอ็กซ์ไนท์ (5 ออฟชั่น BiS)',
        'source': 'ดรอปจากดันเจี้ยนรอยัลเบสและคราฟต์ที่ NPC โอเมกามอน',
        'duration': 'ถาวร (Permanent)',
        'stats': {
            'ขั้น 1: กำไลที่เป็นสนิมเก่าๆ [47210]': 'กำไลตั้งต้นจากรอยัลเบส',
            'ขั้น 2: กำไลที่เป็นสนิม [47211]': 'กำไลวัตถุดิบสำหรับคราฟต์',
            'ขั้น 3: กำไลของอัศวิน [47212]': 'กำไล 3 ออปชั่น',
            'ขั้น 4: กำไลของอัศวินที่เปล่งประกาย [47213]': 'กำไล 4 ออปชั่น',
            'ขั้น 5: กำไลของ รอยัล:ไนท์ [47214]': 'กำไล 4 ออปชั่น สเตตัสพื้นฐานสูง',
            'ขั้น 6: กำไลของ รอยัล:ไนท์ที่เปล่งประกาย [47215]': 'กำไล 4 ออปชั่น อัตราสเตตัสระดับท็อป',
            'ขั้น 7 (สูงสุด): กำไลของ รอยัล:เอ็กซ์ไนท์ [47216]': 'กำไล 5 ออปชั่น ที่ดีที่สุดในเกม (BiS)'
        },
        'pieces': [
            make_piece(47210, 'ขั้น 1', 'สนิมเก่าๆ'),
            make_piece(47211, 'ขั้น 2', 'สนิม'),
            make_piece(47212, 'ขั้น 3', 'อัศวิน'),
            make_piece(47213, 'ขั้น 4', 'อัศวินเปล่งประกาย'),
            make_piece(47214, 'ขั้น 5', 'รอยัล:ไนท์'),
            make_piece(47215, 'ขั้น 6', 'รอยัล:ไนท์เปล่งประกาย'),
            make_piece(47216, 'ขั้น 7 (BiS)', 'รอยัล:เอ็กซ์ไนท์ 5 ช่อง')
        ]
    }
]
categories.append({
    'id': 'set_clothing',
    'name': 'ชุดเซ็ตสวมใส่ & ดันเจี้ยน (Set Clothing & Dungeon Sets)',
    'desc': 'รวมชุดเซ็ตอุปกรณ์สวมใส่จากดันเจี้ยนสำคัญทั้งหมด โดยรวม 4 เทพอัลติเมทเป็นเซ็ตเดียวกันครบทั้ง 6 ชิ้น และแสดงครบทั้ง 5 เกรดการเสริมแกร่ง รวม 30 ชิ้นส่วน',
    'icon': client_icon(48010),
    'items': set_clothing_items
})

# =========================================================================
# 7. ชุดคอสทูม & ชุดนอน (Costumes & Onesies)
# =========================================================================
duck_pajamas_pieces = [make_piece(iid, 'ชุดนอนเป็ด', f'เทมเมอร์คนที่ {idx+1}') for idx, iid in enumerate(range(180332, 180352))]

costume_items = [
    {
        'id': 'costume_duck_pajamas_20',
        'name': 'ชุดนอนเป็ดสีเหลือง (Duck Pajamas - ครบ 20 เทมเมอร์ในเซิร์ฟไทย)',
        'type': 'ชุดคอสทูมแบบเต็มตัว (Onesie / Suit)',
        'duration': '30 วัน / ถาวร',
        'icon': client_icon(180332),
        'icon_id': 180332,
        'desc': 'ชุดนอนเป็ดสีเหลืองสุดน่ารัก มีเฉพาะสำหรับเทมเมอร์ทั้ง 20 ตัวละครในเกมเซิร์ฟไทย แสดงครบทั้ง 20 คน มอบบัฟสเตตัสความเร็วในการเคลื่อนที่ +77%, EXP เทมเมอร์ +200% และพลังโจมตี AT +600',
        'source': 'กิจกรรมพิเศษ / โปรโมชั่นแคชช็อป / กล่องสุ่มคอสตูม',
        'stats': {
            'ความเร็วในการเคลื่อนที่ (Movement Speed)': '+77%',
            'ค่า EXP เทมเมอร์': '+200%',
            'พลังโจมตีเทมเมอร์ (Tamer AT)': '+600'
        },
        'pieces': duck_pajamas_pieces
    },
    {
        'id': 'costume_agumon_5piece',
        'name': 'ชุดคอสทูมอากูมอนครบ 5 ชิ้น (Agumon Suit [5-Piece])',
        'type': 'ชุดคอสทูมแยกชิ้น (5-Piece Costume)',
        'duration': '30 วัน / ถาวร',
        'icon': client_icon(10095),
        'icon_id': 10095,
        'desc': 'ชุดมาสคอตอากูมอนครบทั้ง 5 ชิ้นส่วน ประกอบด้วยหัว, เสื้อ, กางเกง, ถุงมือ และรองเท้าเท้าอากูมอน เมื่อใส่ครบจะแปลงร่างเป็นอากูมอนตัวจริง',
        'source': 'แคชช็อป / กล่องสุ่มคอสตูมอากูมอน / กิจกรรมพิเศษ',
        'stats': {
            'หัวอากูมอน [10095]': 'EXP +100%, 2 ช่องหินคุณลักษณะ',
            'เสื้ออากูมอน [10096]': 'Tamer HP +700, 2 ช่องหินคุณลักษณะ',
            'กางเกงอากูมอน [10097]': 'Tamer DS +700, 2 ช่องหินคุณลักษณะ',
            'ถุงมือกรงเล็บอากูมอน [10098]': 'Tamer AT +300, 2 ช่องหินคุณลักษณะ',
            'รองเท้าเท้าอากูมอน [10099]': 'Movement Speed +30%, 1 ช่องหินคุณลักษณะ'
        },
        'pieces': [
            make_piece(10095, 'ส่วนหัว', 'อากูมอน'),
            make_piece(10096, 'เสื้อ', 'อากูมอน'),
            make_piece(10097, 'กางเกง', 'อากูมอน'),
            make_piece(10098, 'ถุงมือ', 'อากูมอน'),
            make_piece(10099, 'รองเท้า', 'อากูมอน')
        ]
    },
    {
        'id': 'costume_hikari_tailmon',
        'name': 'ชุดเทลมอนของฮิคาริ (Hikari Tailmon Costume [HP/AT/SCD])',
        'type': 'ชุดคอสทูมพิเศษ',
        'duration': '30 วัน / ถาวร',
        'icon': client_icon(180415),
        'icon_id': 180415,
        'desc': 'ชุดคอสทูมเทลมอนสุดน่ารักของฮิคาริ แสดงครบทั้ง 3 สายสเตตัส (HP, AT, SCD)',
        'source': 'กิจกรรมพิเศษ / กล่องสุ่มชุดคอสตูมฮิคาริ',
        'stats': {
            'ชุดเทลมอนของฮิคาริ [HP: 180415]': 'Max HP +1,000, EXP +100%',
            'ชุดเทลมอนของฮิคาริ [AT: 180416]': 'Tamer AT +600, EXP +100%',
            'ชุดเทลมอนของฮิคาริ [SCD: 180417]': 'Skill Damage +15%, Max HP +600'
        },
        'pieces': [
            make_piece(180415, 'ชุดคอสตูม', 'สาย HP'),
            make_piece(180416, 'ชุดคอสตูม', 'สาย AT'),
            make_piece(180417, 'ชุดคอสตูม', 'สาย SCD')
        ]
    },
    {
        'id': 'costume_animal_seasonal_dats',
        'name': 'ชุดนอนสัตว์, ซานต้า, ว่ายน้ำ & เครื่องแบบ DATS (Costumes Collection)',
        'type': 'ชุดคอสทูมตามฤดูกาลและแฟชั่น',
        'duration': '30 วัน / ถาวร',
        'icon': wiki_icon('D.A.T.S._Uniform.png', 181201),
        'desc': 'รวมชุดนอนสัตว์ไดโนเสาร์, แพนด้า, แมว, หมี, ชุดว่ายน้ำฤดูร้อน, ชุดซานต้าคริสต์มาส และเครื่องแบบ DATS ถาวร',
        'source': 'แคชช็อป / กิจกรรมประจำเทศกาล',
        'stats': {
            'เครื่องแบบ DATS ถาวร': 'Tamer AT +100, Max HP +500, EXP +100%',
            'ชุดว่ายน้ำฤดูร้อน': 'Movement Speed +50%, EXP +100%',
            'ชุดซานต้าครอส': 'Tamer AT +300, Skill Damage +10%'
        }
    }
]
categories.append({
    'id': 'costumes',
    'name': 'ชุดคอสทูม & ชุดนอน (Costumes & Onesies)',
    'desc': 'รวมชุดนอนเป็ดครบทั้ง 20 เทมเมอร์ในเซิร์ฟไทย, ชุดอากูมอน 5 ชิ้น, ชุดเทลมอนฮิคาริ และชุดคอสทูมสัตว์พร้อมบัฟสเตตัสความเร็วและ EXP',
    'icon': client_icon(180332),
    'items': costume_items
})

# =========================================================================
# 8. เครื่องประดับ (Accessories: แหวน, สร้อยคอ, ต่างหู, กำไล) - ทุกเลเวล
# =========================================================================
# 1. Miracle Ring 1-10 & Special
miracle_ring_pieces = [make_piece(iid, f'เลเวล {idx+1}', 'ปาฏิหาริย์') for idx, iid in enumerate(range(47010, 47020))] + [make_piece(47020, 'ระดับพิเศษ', 'Special')]

# 2. Miracle Bracelet 1-10 & Special
miracle_bracelet_pieces = [make_piece(iid, f'เลเวล {idx+1}', 'ปาฏิหาริย์') for idx, iid in enumerate(range(47221, 47231))] + [make_piece(47231, 'ระดับพิเศษ', 'Special')]

# 3. Miracle Earring 1-10 & Special
miracle_earring_pieces = [make_piece(iid, f'เลเวล {idx+1}', 'ปาฏิหาริย์') for idx, iid in enumerate(range(46984, 46994))] + [make_piece(46994, 'ระดับพิเศษ', 'Special')]

# 4. Fanglongmon Sacred Ring 1-10
fang_ring_pieces = [make_piece(iid, f'เลเวล {idx+1}', 'ฟานลองมอน') for idx, iid in enumerate(range(75515, 75525))]

# 5. Fanglongmon Sacred Necklace 1-10
fang_necklace_pieces = [make_piece(iid, f'เลเวล {idx+1}', 'ฟานลองมอน') for idx, iid in enumerate(range(75525, 75535))]

# 6. Fanglongmon Sacred Earring 1-10
fang_earring_pieces = [make_piece(iid, f'เลเวล {idx+1}', 'ฟานลองมอน') for idx, iid in enumerate(range(75535, 75545))]

# 7. Four Beasts Ring 1-5 (Regular & Radiant)
four_beasts_ring_pieces = [make_piece(iid, f'ระดับ {idx+1}', 'ปกติ') for idx, iid in enumerate(range(75615, 75620))] + [make_piece(iid, f'ระดับ {idx+1}', 'เปล่งประกาย') for idx, iid in enumerate(range(76082, 76087))]

# 8. Four Beasts Necklace 1-5
four_beasts_necklace_pieces = [make_piece(iid, f'ระดับ {idx+1}', '4 สัตว์เทพ') for idx, iid in enumerate(range(75653, 75658))]

# 9. Four Beasts Earring 1-5 (Regular & Radiant)
four_beasts_earring_pieces = [make_piece(iid, f'ระดับ {idx+1}', 'ปกติ') for idx, iid in enumerate(range(75684, 75689))] + [make_piece(iid, f'ระดับ {idx+1}', 'เปล่งประกาย') for idx, iid in enumerate(range(76092, 76097))]

# 10. Infinite Accessory Series (4 levels)
infinite_ring_pieces = [make_piece(6559, 'ระดับต่ำสุด', 'อนันต์'), make_piece(6562, 'ระดับต่ำ', 'อนันต์'), make_piece(6565, 'ระดับกลาง', 'อนันต์'), make_piece(6568, 'ระดับสูง', 'อนันต์')]
infinite_necklace_pieces = [make_piece(6560, 'ระดับต่ำสุด', 'อนันต์'), make_piece(6563, 'ระดับต่ำ', 'อนันต์'), make_piece(6566, 'ระดับกลาง', 'อนันต์'), make_piece(6569, 'ระดับสูง', 'อนันต์')]
infinite_earring_pieces = [make_piece(6561, 'ระดับต่ำสุด', 'อนันต์'), make_piece(6564, 'ระดับต่ำ', 'อนันต์'), make_piece(6567, 'ระดับกลาง', 'อนันต์'), make_piece(6570, 'ระดับสูง', 'อนันต์')]

accessory_items = [
    {
        'id': 'acc_miracle_ring_all_levels',
        'name': 'แหวนแห่งปาฏิหาริย์ (Miracle Ring - แสดงครบทุกเลเวล 1 ถึง 10 & พิเศษ)',
        'type': 'แหวนเสริมแกร่ง (Upgradable Ring)',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(47020),
        'desc': 'แหวนแห่งปาฏิหาริย์ที่ได้รับพลังจากแมกนามอน สามารถเสริมแกร่งได้ตั้งแต่เลเวล 1 ถึงเลเวล 10 และระดับพิเศษ สเตตัสจะเพิ่มขึ้นอย่างต่อเนื่องตามระดับเลเวล',
        'source': 'กิจกรรมอัปเกรดปาฏิหาริย์แมกนามอน ศูนย์บัญชาการ DATS',
        'stats': {
            'เลเวล 1 [47010]': 'Max HP +360, AT +180, DS +360, DE +45, 1-2 ออปชั่น',
            'เลเวล 5 [47014]': 'Max HP +456, AT +228, DS +456, DE +57, 3 ออปชั่น',
            'เลเวล 10 [47019]': 'Max HP +576, AT +288, DS +576, DE +72, 4 ออปชั่น',
            'ระดับพิเศษ [47020]': 'Max HP +600, AT +300, DS +600, DE +75, 5 ออปชั่น (Max Roll)'
        },
        'pieces': miracle_ring_pieces,
        'slots': '1 ถึง 5 ออปชั่น (ตามระดับเลเวล)',
        'bis_options': 'AT / AT / Attribute / Crit Damage (หรือ AT / AT / CT / CT)',
        'max_values': 'AT +600 ต่อช่อง, Crit Damage +10% ต่อช่อง, Attribute +10% ต่อช่อง, Max HP +1,200'
    },
    {
        'id': 'acc_fanglongmon_ring_all_levels',
        'name': 'แหวนศักดิ์สิทธิ์ของฟานลองมอน (Fanglongmon Sacred Ring - แสดงครบทุกเลเวล 1 ถึง 10)',
        'type': 'แหวนดันเจี้ยนระดับสูง',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(75524),
        'desc': 'แหวนโบราณที่บรรจุพลังของเทพมังกรทองฟานลองมอน เสริมแกร่งได้ตั้งแต่ lv.1 ไปจนถึง lv.10 เพิ่มค่า Max HP, Max DS, Attack และ Skill อย่างมหาศาล',
        'source': 'ดันเจี้ยนฟานลองมอน และหลอมรวมอุปกรณ์ที่ NPC ดอลฟิน',
        'stats': {
            'lv.1 [75515]': 'Max HP +640, Max DS +640, AT +240, Skill +320',
            'lv.5 [75519]': 'Max HP +736, Max DS +736, AT +276, Skill +368',
            'lv.7 [75521]': 'Max HP +800, Max DS +800, AT +300, Skill +400',
            'lv.10 [75524]': 'Max HP +960, Max DS +960, AT +360, Skill +480, Critical +6%, Attribute +6%'
        },
        'pieces': fang_ring_pieces,
        'slots': '4 ถึง 5 ออปชั่น',
        'bis_options': 'AT / AT / Attribute / Crit Damage'
    },
    {
        'id': 'acc_four_beasts_ring_all_levels',
        'name': 'แหวนของสี่สัตว์เทพ (Four Holy Beasts Ring - แสดงครบทั้งแบบปกติ & เปล่งประกาย รวม 10 เลเวล)',
        'type': 'แหวนดันเจี้ยน 4 สัตว์เทพ',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(76086),
        'desc': 'แหวนประจำตัวของ 4 สัตว์เทพ แบ่งเป็นรุ่นปกติ (lv.1-5) และรุ่นเปล่งประกาย (Lv.1-5) แสดงครบทุกเลเวลพร้อมไอคอนแท้',
        'source': 'ดรอปจากบอสเรดในดันเจี้ยน 4 สัตว์เทพ (Hard Mode)',
        'stats': {
            'ปกติ lv.1 [75615]': 'Max HP +816, AT +306, Skill +408',
            'ปกติ lv.5 [75619]': 'Max HP +880, AT +330, Skill +440, Defense +28',
            'เปล่งประกาย Lv.1 [76082]': 'Max HP +896, AT +336, Skill +448, 5 ออปชั่น',
            'เปล่งประกาย Lv.5 [76086]': 'Max HP +960, AT +360, Skill +480, Critical +6%, 5 ออปชั่น'
        },
        'pieces': four_beasts_ring_pieces,
        'slots': '4 ถึง 5 ออปชั่น',
        'bis_options': 'AT / AT / Attribute / Crit Damage'
    },
    {
        'id': 'acc_miracle_bracelet_all_levels',
        'name': 'กำไลแห่งปาฏิหาริย์ (Miracle Bracelet - แสดงครบทุกเลเวล 1 ถึง 10 & พิเศษ)',
        'type': 'กำไลเสริมแกร่ง (Upgradable Bracelet)',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(47231),
        'desc': 'กำไลแห่งปาฏิหาริย์ที่ได้รับพลังจากแมกนามอน เสริมแกร่งได้ตั้งแต่เลเวล 1 ถึงเลเวล 10 และระดับพิเศษ ให้ค่าสเตตัสครอบคลุมทุกค่า รวมถึง Critical Damage และ Hit Rate',
        'source': 'กิจกรรมอัปเกรดปาฏิหาริย์แมกนามอน ศูนย์บัญชาการ DATS',
        'stats': {
            'เลเวล 1 [47221]': 'Max HP +720, AT +360, CD +18%, Hit Rate +450, 3 ออปชั่น',
            'เลเวล 5 [47225]': 'Max HP +912, AT +456, CD +22.8%, Hit Rate +570, 4 ออปชั่น',
            'เลเวล 10 [47230]': 'Max HP +1,152, AT +576, CD +28.8%, Hit Rate +720, 5 ออปชั่น',
            'ระดับพิเศษ [47231]': 'Max HP +1,200, AT +600, CD +30%, Hit Rate +750, 5 ออปชั่น (Max Roll)'
        },
        'pieces': miracle_bracelet_pieces,
        'slots': '3 ถึง 5 ออปชั่น',
        'bis_options': 'Crit Damage (CD) / Crit Damage (CD) / AT / AT / Hit Rate (HT)'
    },
    {
        'id': 'acc_miracle_earring_all_levels',
        'name': 'ต่างหูแห่งปาฏิหาริย์ (Miracle Earrings - แสดงครบทุกเลเวล 1 ถึง 10 & พิเศษ)',
        'type': 'ต่างหูเสริมแกร่ง (Upgradable Earrings)',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(46994),
        'desc': 'ต่างหูแห่งปาฏิหาริย์ที่ได้รับพลังจากแมกนามอน เสริมแกร่งได้ตั้งแต่เลเวล 1 ถึงเลเวล 10 และระดับพิเศษ เป็นต่างหูที่สุ่มได้ค่า Double CD',
        'source': 'กิจกรรมอัปเกรดปาฏิหาริย์แมกนามอน ศูนย์บัญชาการ DATS',
        'stats': {
            'เลเวล 1 [46984]': 'Max HP +400, AT +100, CD +10%, Hit Rate +200, 2 ออปชั่น',
            'เลเวล 5 [46988]': 'Max HP +600, AT +150, CD +14%, Hit Rate +300, 3 ออปชั่น',
            'เลเวล 10 [46993]': 'Max HP +800, AT +200, CD +18%, Hit Rate +400, 4 ออปชั่น',
            'ระดับพิเศษ [46994]': 'Max HP +900, AT +250, CD +20%, Hit Rate +500, 4 ออปชั่น (Max Roll)'
        },
        'pieces': miracle_earring_pieces,
        'slots': '2 ถึง 4 ออปชั่น',
        'bis_options': 'Crit Damage (CD) / Crit Damage (CD) / Attribute / Hit Rate (HT)'
    },
    {
        'id': 'acc_fanglongmon_necklace_all_levels',
        'name': 'สร้อยศักดิ์สิทธิ์ของฟานลองมอน (Fanglongmon Sacred Necklace - แสดงครบทุกเลเวล 1 ถึง 10)',
        'type': 'สร้อยคอดันเจี้ยนระดับสูง',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(75534),
        'desc': 'สร้อยคอศักดิ์สิทธิ์ที่บรรจุพลังของเทพมังกรทองฟานลองมอน เสริมแกร่งได้ตั้งแต่ lv.1 ถึง lv.10 สุ่มได้ค่า Attack Speed (AS) และ Crit Damage (CD)',
        'source': 'ดันเจี้ยนฟานลองมอน และหลอมรวมอุปกรณ์ที่ NPC ดอลฟิน',
        'stats': {
            'lv.1 [75525]': 'Max HP +640, AT +240, AS +8%, CD +10%',
            'lv.5 [75529]': 'Max HP +736, AT +276, AS +10%, CD +14%',
            'lv.10 [75534]': 'Max HP +960, AT +360, AS +15%, CD +20%, Critical +6%, Attribute +6%'
        },
        'pieces': fang_necklace_pieces,
        'slots': '4 ถึง 5 ออปชั่น',
        'bis_options': 'Attack Speed (AS) / Crit Damage (CD) / AT / Attribute'
    },
    {
        'id': 'acc_four_beasts_necklace_all_levels',
        'name': 'สร้อยคอของสี่สัตว์เทพ (Four Holy Beasts Necklace - แสดงครบทุกเลเวล 1 ถึง 5)',
        'type': 'สร้อยคอดันเจี้ยน 4 สัตว์เทพ',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(75657),
        'desc': 'สร้อยคอประจำตัวของ 4 สัตว์เทพ เสริมแกร่งได้ตั้งแต่ lv.1 ถึง lv.5 แสดงครบทุกเลเวล',
        'source': 'ดรอปจากบอสเรดในดันเจี้ยน 4 สัตว์เทพ (Hard Mode)',
        'stats': {
            'lv.1 [75653]': 'Max HP +816, AT +306, AS +10%, CD +12%',
            'lv.3 [75655]': 'Max HP +848, AT +318, AS +12%, CD +16%',
            'lv.5 [75657]': 'Max HP +880, AT +330, AS +15%, CD +20%'
        },
        'pieces': four_beasts_necklace_pieces,
        'slots': '4 ถึง 5 ออปชั่น',
        'bis_options': 'Attack Speed (AS) / Crit Damage (CD) / AT / Attribute'
    },
    {
        'id': 'acc_fanglongmon_earring_all_levels',
        'name': 'ต่างหูศักดิ์สิทธิ์ของฟานลองมอน (Fanglongmon Sacred Earring - แสดงครบทุกเลเวล 1 ถึง 10)',
        'type': 'ต่างหูดันเจี้ยนระดับสูง',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(75544),
        'desc': 'ต่างหูศักดิ์สิทธิ์ที่บรรจุพลังของเทพมังกรทองฟานลองมอน เสริมแกร่งได้ตั้งแต่ lv.1 ถึง lv.10 สุ่มได้ค่า Crit Damage ซ้ำ 2 ช่อง (Double CD)',
        'source': 'ดันเจี้ยนฟานลองมอน และหลอมรวมอุปกรณ์ที่ NPC ดอลฟิน',
        'stats': {
            'lv.1 [75535]': 'Max HP +640, AT +240, CD +10%, Hit Rate +250',
            'lv.5 [75539]': 'Max HP +736, AT +276, CD +15%, Hit Rate +350',
            'lv.10 [75544]': 'Max HP +960, AT +360, CD +20% (Double CD สูงสุด +40%), Hit Rate +500'
        },
        'pieces': fang_earring_pieces,
        'slots': '4 ถึง 5 ออปชั่น',
        'bis_options': 'Crit Damage (CD) / Crit Damage (CD) / Attribute / Hit Rate (HT)'
    },
    {
        'id': 'acc_four_beasts_earring_all_levels',
        'name': 'ต่างหูของสี่สัตว์เทพ (Four Holy Beasts Earrings - แสดงครบทั้งแบบปกติ & เปล่งประกาย รวม 10 เลเวล)',
        'type': 'ต่างหูดันเจี้ยน 4 สัตว์เทพ',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(76096),
        'desc': 'ต่างหูประจำตัวของ 4 สัตว์เทพ แบ่งเป็นรุ่นปกติ (ระดับ 1-5) และรุ่นเปล่งประกาย (Lv.1-5) แสดงครบทุกเลเวล',
        'source': 'ดรอปจากบอสเรดในดันเจี้ยน 4 สัตว์เทพ (Hard Mode)',
        'stats': {
            'ปกติ ระดับ 1 [75684]': 'Max HP +816, CD +12%, Hit Rate +300',
            'ปกติ ระดับ 5 [75688]': 'Max HP +880, CD +18%, Hit Rate +450',
            'เปล่งประกาย Lv.1 [76092]': 'Max HP +896, CD +15%, Hit Rate +350, 4 ออปชั่น',
            'เปล่งประกาย Lv.5 [76096]': 'Max HP +960, CD +20% (Double CD สูงสุด +40%), Hit Rate +500, 4 ออปชั่น'
        },
        'pieces': four_beasts_earring_pieces,
        'slots': '4 ออปชั่น',
        'bis_options': 'Crit Damage (CD) / Crit Damage (CD) / Attribute / Hit Rate (HT)'
    },
    {
        'id': 'acc_infinite_series',
        'name': 'เครื่องประดับแห่งอนันต์ (Infinite Accessories - แหวน, สร้อย, ต่างหู ครบ 4 ระดับ)',
        'type': 'เครื่องประดับเสริมแกร่งระดับเริ่มต้น-กลาง',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(6568),
        'desc': 'เครื่องประดับสายอนันต์สำหรับผู้เล่นระดับเริ่มต้นถึงกลาง แบ่งการอัปเกรดออกเป็น 4 ระดับ: ต่ำสุด, ต่ำ, กลาง และระดับสูง',
        'source': 'เควสต์และคราฟต์ที่ศูนย์บัญชาการ DATS',
        'stats': {
            'ระดับต่ำสุด (Inferior)': '2 ออปชั่น สเตตัสพื้นฐาน',
            'ระดับต่ำ (Crude)': '3 ออปชั่น สเตตัสระดับกลาง',
            'ระดับกลาง (Plain)': '3-4 ออปชั่น สเตตัสระดับดี',
            'ระดับสูง (Advanced)': '4 ออปชั่น สเตตัสระดับสูง'
        },
        'pieces': infinite_ring_pieces + infinite_necklace_pieces + infinite_earring_pieces
    },
    {
        'id': 'acc_zero_unit_arena_hope',
        'name': 'เครื่องประดับซีโร่ยูนิต, อารีน่า & ความหวัง (Zero Unit, Arena & Hope Accessories)',
        'type': 'เครื่องประดับระดับเอนด์เกม',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(45057),
        'desc': 'เครื่องประดับซีโร่ยูนิต (Zero Unit) 5 ออปชั่น, แหวนอารีน่าที่เปล่งประกาย, และแหวนแห่งความหวังอันเปล่งประกาย',
        'source': 'ดิจิมอนอารีน่า, กิจกรรมพิเศษ, คราฟต์ระดับสูง',
        'stats': {
            'แหวนซีโร่ยูนิต [Zero Unit Ring]': '5 ออปชั่น สเตตัสสูงสุด',
            'สร้อยคอซีโร่ยูนิต [Zero Unit Necklace]': '5 ออปชั่น สเตตัสสูงสุด',
            'ต่างหูซีโร่ยูนิต [Zero Unit Earrings]': '5 ออปชั่น สเตตัสสูงสุด',
            'กำไลซีโร่ยูนิต [45057]': '5 ออปชั่น สเตตัสระดับท็อป',
            'แหวนอารีน่าที่เปล่งประกาย [47328]': '4 ออปชั่น จากดิจิมอนอารีน่า',
            'แหวนแห่งความหวังอันเปล่งประกาย [47540]': '4 ออปชั่น สเตตัสพิเศษ'
        },
        'pieces': [
            make_piece(45057, 'กำไล', 'ซีโร่ยูนิต 5 ช่อง'),
            make_piece(45058, 'กำไล', 'ซีโร่ยูนิตผนึก'),
            make_piece(47328, 'แหวน', 'อารีน่าเปล่งประกาย'),
            make_piece(47540, 'แหวน', 'ความหวังเปล่งประกาย')
        ]
    }
]
categories.append({
    'id': 'accessories',
    'name': 'เครื่องประดับ (Accessories: แหวน, สร้อยคอ, ต่างหู, กำไล)',
    'desc': 'รายละเอียดเครื่องประดับครบทุกประเภท แหวน, สร้อยคอ, ต่างหู, กำไล แสดงครบทุกเลเวลการเสริมแกร่ง (1-10, ระดับพิเศษ, ปกติ-เปล่งประกาย) พร้อมตาราง BiS และ Max Roll',
    'icon': client_icon(47216),
    'items': accessory_items
})

# =========================================================================
# 9. ดิจิไวซ์ (Digivices - หมวดหมู่เฉพาะ แสดงครบทุกเลเวล)
# =========================================================================
# 1. First Digivice Lv 1 - 10 & Complete
first_digivice_pieces = [make_piece(iid, f'เลเวล {idx+1}', 'เฟิร์สท์') for idx, iid in enumerate(range(47512, 47522))] + [make_piece(47522, 'สมบูรณ์ (Max)', 'เฟิร์สท์ ดิจิไวซ์')]

# 2. Mystery Digivice Lv.1 to Lv.Max (8 pieces)
mystery_digivice_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'จัมปิ้ง') for idx, iid in enumerate(range(151440, 151448))]

# 3. Digivice of Beginning & Adventure (6 pieces)
beginning_adventure_pieces = [
    make_piece(76043, 'Lv. 0', 'ต้นแบบ'),
    make_piece(76044, 'Lv. 1', 'ต้นแบบ'),
    make_piece(76045, 'Lv. 2', 'ต้นแบบ'),
    make_piece(76046, 'Lv. 0', 'แอดแวนเจอร์'),
    make_piece(76047, 'Lv. 1', 'แอดแวนเจอร์'),
    make_piece(76048, 'Lv. 2', 'แอดแวนเจอร์')
]

# 4. True Digivice & 11 Crests (12 pieces)
true_digivice_pieces = [make_piece(76049, 'ดิจิไวซ์แท้จริง', 'True Digivice')] + [
    make_piece(47453, 'ตราสัญลักษณ์', 'ความกล้าหาญ (Courage)'),
    make_piece(47454, 'ตราสัญลักษณ์', 'มิตรภาพ (Friendship)'),
    make_piece(47455, 'ตราสัญลักษณ์', 'ความรัก (Love)'),
    make_piece(47456, 'ตราสัญลักษณ์', 'ความบริสุทธิ์ (Purity)'),
    make_piece(47457, 'ตราสัญลักษณ์', 'ความรู้ (Knowledge)'),
    make_piece(47458, 'ตราสัญลักษณ์', 'ความซื่อสัตย์ (Reliability)'),
    make_piece(47459, 'ตราสัญลักษณ์', 'ความหวัง (Hope)'),
    make_piece(47460, 'ตราสัญลักษณ์', 'แสง (Light)'),
    make_piece(47461, 'ตราสัญลักษณ์', 'ความเมตตา (Kindness)'),
    make_piece(47462, 'ตราสัญลักษณ์', 'โชคชะตา (Fate)'),
    make_piece(47463, 'ตราสัญลักษณ์', 'ปาฏิหาริย์ (Miracles)')
]

digivice_items = [
    {
        'id': 'dv_first_digivice_all_levels',
        'name': 'เฟิร์สท์ ดิจิไวซ์ (First Digivice - แสดงครบทุกเลเวล 1 ถึง 10 & สมบูรณ์)',
        'type': 'ดิจิไวซ์เสริมแกร่งดันเจี้ยนใหม่',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(47522),
        'desc': 'ดิจิไวซ์รุ่นใหม่ที่ได้รับจากเควสต์รายสัปดาห์ Ring of Light และดันเจี้ยน สามารถเสริมแกร่งได้ตั้งแต่ Lv 1 ไปจนถึง Lv 10 และระดับสมบูรณ์ เพิ่มช่องชิปเซ็ตและบัฟสเตตัสระดับสูง',
        'source': 'เควสต์ Ring of Light / ดันเจี้ยนระดับสูง',
        'stats': {
            'Lv 1 [47512]': '2 ช่องชิปเซ็ต, สเตตัสพื้นฐาน',
            'Lv 5 [47516]': '3 ช่องชิปเซ็ต, Max HP +400, AT +100',
            'Lv 10 [47521]': '4 ช่องชิปเซ็ต, Max HP +1,000, AT +250, Skill Damage +10%',
            'เฟิร์สท์ ดิจิไวซ์ สมบูรณ์ [47522]': '4 ช่องชิปเซ็ตระดับสูงสุด, Max HP +1,500, AT +400, Skill Damage +15%'
        },
        'pieces': first_digivice_pieces
    },
    {
        'id': 'dv_true_digivice_all_crests',
        'name': 'ดิจิไวซ์ที่แท้จริง & 11 ตราสัญลักษณ์ (True Digivice - แสดงครบทั้ง 11 ตราสัญลักษณ์)',
        'type': 'ดิจิไวซ์ระดับสูง (True Digivice)',
        'duration': 'ถาวร (Permanent)',
        'icon': wiki_icon('True_Digivice.PNG', 76049),
        'desc': 'ดิจิไวซ์แท้จริงที่สถิตพลังแห่งตราสัญลักษณ์ทั้ง 11 ประการ แสดงครบทุกตราสัญลักษณ์พร้อมไอคอนแท้จากเกมเซิร์ฟไทย มีช่องใส่ชิปเซ็ต 4 ช่อง และมอบออร่าประจำตราสัญลักษณ์',
        'source': 'อัปเกรดจาก Digivice of Beginning ผ่านเควสต์ Ring of Light',
        'stats': {
            'ดิจิไวซ์ที่แท้จริง [76049]': '4 ช่องชิปเซ็ต, Max HP +600, AT +150',
            '11 ตราสัญลักษณ์ [47453-47463]': '4 ช่องชิปเซ็ต + บัฟความเสียหายธาตุตรงสาย +15% และเอฟเฟกต์ออร่าเฉพาะตรา'
        },
        'pieces': true_digivice_pieces
    },
    {
        'id': 'dv_beginning_adventure_mystery',
        'name': 'ดิจิไวซ์ต้นแบบ, แอดแวนเจอร์ & ปริศนา (Beginning, Adventure & Mystery Lv.1-Max)',
        'type': 'ดิจิไวซ์สายอัปเกรดพื้นฐาน & จัมปิ้ง',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(76045),
        'desc': 'ดิจิไวซ์สายต้นแบบและแอดแวนเจอร์ที่สามารถอัปเกรดได้ตั้งแต่ Lv. 0 ถึง Lv. 2 รวมถึงดิจิไวซ์ปริศนาสำหรับจัมปิ้งที่อัปเกรดได้ถึง Lv.Max',
        'source': 'เควสต์เนื้อเรื่องเริ่มต้น / กิจกรรมจัมปิ้ง',
        'stats': {
            'ต้นแบบ Lv. 0-2 [76043-76045]': '2 ถึง 3 ช่องชิปเซ็ต',
            'แอดแวนเจอร์ Lv. 0-2 [76046-76048]': '3 ถึง 4 ช่องชิปเซ็ต',
            'ดิจิไวซ์ปริศนา Lv.1 ถึง Lv.Max [151440-151447]': 'อัปเกรดสเตตัสทีละขั้นจนถึงระดับ Max'
        },
        'pieces': beginning_adventure_pieces + mystery_digivice_pieces
    },
    {
        'id': 'dv_standard_dark_vital',
        'name': 'ดิจิไวซ์ 101-103, D-Ark & ไวทัลเบรธ (Standard, D-Ark & Vital Breath)',
        'type': 'ดิจิไวซ์มาตรฐานและพิเศษ',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(40002),
        'desc': 'ดิจิไวซ์มาตรฐานประจำตัวเทมเมอร์ 101 สีส้ม (2 ช่อง), 102 สีฟ้า/แดง (3 ช่อง), 103 สีม่วง (4 ช่อง), D-Ark รุ่นต้นแบบ และไวทัล เบรธ ดิจิไวซ์ -v-',
        'source': 'เควสต์เริ่มต้น / ดันเจี้ยนนาโนมอนฮีโร่ / ดันเจี้ยน 4 สัตว์เทพ / กิจกรรม',
        'stats': {
            '101-สีส้ม-AP1 [40001]': '2 ช่องชิปเซ็ต',
            '102-สีฟ้า-BT [40002]': '3 ช่องชิปเซ็ต',
            '102-สีแดง-BT [40010]': '3 ช่องชิปเซ็ต',
            '103-สีม่วง-BT [40011]': '4 ช่องชิปเซ็ต',
            'D-Ark [รุ่นต้นแบบ 40081]': 'เพิ่มพลังโจมตีสกิลดิจิมอนเฉพาะสาย และเพิ่มช่องชิปเซ็ต',
            'ไวทัล เบรธ ดิจิไวซ์ -v- [47420]': 'ดิจิไวซ์พิเศษจากความร่วมมือ Vital Breath'
        },
        'pieces': [
            make_piece(40001, '2 ช่อง', 'สีส้ม'),
            make_piece(40002, '3 ช่อง', 'สีฟ้า'),
            make_piece(40010, '3 ช่อง', 'สีแดง'),
            make_piece(40011, '4 ช่อง', 'สีม่วง'),
            make_piece(40081, 'การ์ดสแลช', 'D-Ark'),
            make_piece(47420, 'พิเศษ', 'Vital Breath')
        ]
    }
]
categories.append({
    'id': 'digivices',
    'name': 'ดิจิไวซ์ (Digivices)',
    'desc': 'หมวดหมู่ดิจิไวซ์เฉพาะ แสดงครบทุกเลเวลการเสริมแกร่ง (เฟิร์สท์ ดิจิไวซ์ Lv 1-10, ดิจิไวซ์ต้นแบบ/แอดแวนเจอร์ Lv 0-2, ดิจิไวซ์ปริศนา Lv.1-Max, ทรูดิจิไวซ์ 11 ตราสัญลักษณ์, 101-103, D-Ark)',
    'icon': client_icon(40002),
    'items': digivice_items
})

# =========================================================================
# 10. คีย์ริง (Key Rings - ทุกเลเวล)
# =========================================================================
# Ghost Game 9 Families
ghost_keyring_pieces = [
    make_piece(47425, 'Dark Area', '[DA] ความมืด'),
    make_piece(47426, 'Dragon\'s Roar', '[DR] มังกร'),
    make_piece(47427, 'Deep Savers', '[DS] น้ำ/ทะเล'),
    make_piece(47428, 'Jungle Troopers', '[JT] ป่า/พืช'),
    make_piece(47429, 'Metal Empire', '[ME] จักรกล'),
    make_piece(47430, 'Nightmare Soldiers', '[Nso] ผี/ปีศาจ'),
    make_piece(47431, 'Nature Spirits', '[Nsp] สัตว์ป่า'),
    make_piece(47432, 'Virus Busters', '[VB] ศักดิ์สิทธิ์'),
    make_piece(47433, 'Wind Guardians', '[WG] วิหค/ลม')
]

# Spiral Key Rings Standard (144001-144008)
spiral_std_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอลทั่วไป') for idx, iid in enumerate(range(144001, 144009))]

# Spiral Key Rings WG (144101-144108)
spiral_wg_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [WG]') for idx, iid in enumerate(range(144101, 144109))]

# Spiral Key Rings DS (144201-144208)
spiral_ds_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [DS]') for idx, iid in enumerate(range(144201, 144209))]

# Spiral Key Rings JT (144301-144308)
spiral_jt_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [JT]') for idx, iid in enumerate(range(144301, 144309))]

# Spiral Key Rings ME (144401-144408)
spiral_me_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [ME]') for idx, iid in enumerate(range(144401, 144409))]

# Spiral Key Rings DR (144501-144508)
spiral_dr_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [DR]') for idx, iid in enumerate(range(144501, 144509))]

# Spiral Key Rings VB (144601-144608)
spiral_vb_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [VB]') for idx, iid in enumerate(range(144601, 144609))]

# Spiral Key Rings NSp (144701-144708)
spiral_nsp_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [NSp]') for idx, iid in enumerate(range(144701, 144709))]

# Spiral Key Rings DA (144901-144908)
spiral_da_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [DA]') for idx, iid in enumerate(range(144901, 144909))]

# Spiral Key Rings Nso (145001-145008)
spiral_nso_pieces = [make_piece(iid, f'Lv.{idx+1}' if idx < 7 else 'Lv.Max', 'สไปรอล [Nso]') for idx, iid in enumerate(range(145001, 145008))]

keyring_items = [
    {
        'id': 'keyring_ghost_game_9',
        'name': 'โกสท์ คีย์ริง (Ghost Game Key Rings - ครบทั้ง 9 ตระกูลดิกรัม)',
        'type': 'คีย์ริงประจำตระกูล (Family Key Ring)',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(47425),
        'icon_id': 47425,
        'desc': 'คีย์ริงจากซีรีส์ Digimon Ghost Game แบ่งตาม 9 ตระกูลดิจิมอน แสดงครบทั้ง 9 ตระกูล เพิ่มพลังโจมตีและความเสียหายสกิลให้แก่ดิจิมอนที่อยู่ในตระกูลนั้นๆ +15%',
        'source': 'แลกเปลี่ยนที่ NPC กัมมามอน ในศูนย์บัญชาการ DATS หรือกิจกรรมโกสท์เกม',
        'stats': {
            'ดาร์กแอเรีย [DA 47425]': 'เพิ่มดาเมจดิจิมอนสายความมืด +15%',
            'ดรากอนส์รอร์ [DR 47426]': 'เพิ่มดาเมจดิจิมอนสายมังกร +15%',
            'ดีพเซฟเวอร์ส [DS 47427]': 'เพิ่มดาเมจดิจิมอนสายน้ำ/ทะเล +15%',
            'จังเกิลทรูเปอร์ส [JT 47428]': 'เพิ่มดาเมจดิจิมอนสายป่า/พืช +15%',
            'เมทัลเอ็มไพร์ [ME 47429]': 'เพิ่มดาเมจดิจิมอนสายจักรกล +15%',
            'ไนท์เมอร์โซลเยอร์ส [Nso 47430]': 'เพิ่มดาเมจดิจิมอนสายผี/ปีศาจ +15%',
            'เนเจอร์สปิริตส์ [Nsp 47431]': 'เพิ่มดาเมจดิจิมอนสายสัตว์ป่า +15%',
            'ไวรัสบัสเตอส์ [VB 47432]': 'เพิ่มดาเมจดิจิมอนสายศักดิ์สิทธิ์ +15%',
            'วินด์การ์เดียนส์ [WG 47433]': 'เพิ่มดาเมจดิจิมอนสายวิหค/สายลม +15%'
        },
        'pieces': ghost_keyring_pieces
    },
    {
        'id': 'keyring_spiral_standard_all_levels',
        'name': 'สไปรอลคีย์ริงทั่วไป (Spiral Key Ring Standard - แสดงครบทุกเลเวล Lv.1 ถึง Lv.Max)',
        'type': 'คีย์ริงเสริมแกร่งสไปรอล',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(144008),
        'desc': 'สไปรอลคีย์ริงแบบทั่วไป เสริมแกร่งได้ตั้งแต่ Lv.1 ถึง Lv.Max เพิ่มค่าสถานะพื้นฐานของเทมเมอร์อย่างต่อเนื่อง',
        'source': 'ดันเจี้ยน Spiral Mountain และคราฟต์ที่ศูนย์บัญชาการ DATS',
        'stats': {
            'Lv.1 [144001]': 'Tamer HP +25~50, Tamer AT +4~8, Tamer DE +3~6',
            'Lv.3 [144003]': 'Tamer HP +105~210, Tamer AT +15~30, Tamer DE +11~22',
            'Lv.5 [144005]': 'Tamer HP +295~590, Tamer AT +42~84, Tamer DE +29~59',
            'Lv.7 [144007]': 'Tamer HP +590~1180, Tamer AT +84~168, Tamer DE +59~119',
            'Lv.Max [144008]': 'Tamer HP +775~1550, Tamer AT +111~222, Tamer DE +78~156'
        },
        'pieces': spiral_std_pieces
    },
    {
        'id': 'keyring_spiral_families_all_levels',
        'name': 'สไปรอลคีย์ริงแยกตระกูล (Spiral Key Rings Families - แสดงครบทุกเลเวล Lv.1 ถึง Lv.Max ทุกตระกูล)',
        'type': 'คีย์ริงเสริมแกร่งประจำตระกูล',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(144108),
        'desc': 'สไปรอลคีย์ริงเฉพาะตระกูล [WG, DS, JT, ME, DR, VB, NSp, DA, Nso] เสริมแกร่งได้ตั้งแต่ Lv.1 ถึง Lv.Max เพิ่มดาเมจสกิลและสเตตัสดิจิมอนเฉพาะตระกูลสูงสุด',
        'source': 'ดันเจี้ยน Spiral Mountain และคราฟต์ที่ศูนย์บัญชาการ DATS',
        'stats': {
            'ระดับ Lv.1': 'Digimon HP +12~60, Digimon Attack +2~10',
            'ระดับ Lv.5': 'Digimon HP +146~730, Digimon Attack +21~105',
            'ระดับ Lv.Max': 'Digimon HP +388~1940, Digimon Attack +42~210, Skill Damage +2~10%'
        },
        'pieces': spiral_wg_pieces + spiral_ds_pieces + spiral_jt_pieces + spiral_me_pieces + spiral_dr_pieces + spiral_vb_pieces + spiral_nsp_pieces + spiral_da_pieces + spiral_nso_pieces
    }
]
categories.append({
    'id': 'keyrings',
    'name': 'คีย์ริง (Key Rings)',
    'desc': 'อุปกรณ์ช่องคีย์ริง ช่วยเพิ่มพลังโจมตีและความเสียหายสกิลเฉพาะตระกูลของดิจิมอน แสดงครบทุกเลเวล (โกสท์คีย์ริง 9 ตระกูล และสไปรอลคีย์ริง Lv.1-Max ทุกตระกูล รวมกว่า 80 ชิ้นส่วน)',
    'icon': client_icon(47425),
    'items': keyring_items
})

# =========================================================================
# 11. แว่นตา (Goggles - ทุกเลเวล)
# =========================================================================
# 1. Tamer Goggles Lv 1-15 & Complete (16 pieces)
tamer_goggles_all_levels = [make_piece(iid, f'เลเวล {idx+1}', 'เทมเมอร์') for idx, iid in enumerate(range(76649, 76664))] + [make_piece(76664, 'สมบูรณ์ (Max)', 'แว่นตาสมบูรณ์')]

# 2. Kaiser Goggles HT Lv 1-10 (10 pieces)
kaiser_ht_pieces = [make_piece(iid, f'Lv {idx+1} [HT]', 'ไกเซอร์แม่นยำ') for idx, iid in enumerate(range(47541, 47551))]

# 3. Kaiser Goggles EV Lv 1-10 (10 pieces)
kaiser_ev_pieces = [make_piece(iid, f'Lv {idx+1} [EV]', 'ไกเซอร์หลบหลีก') for idx, iid in enumerate(range(47560, 47570))]

# 4. Kaiser Goggles CT Lv 1-10 (10 pieces)
kaiser_ct_pieces = [make_piece(iid, f'Lv {idx+1} [CT]', 'ไกเซอร์คริติคอล') for idx, iid in enumerate(range(47579, 47589))]

# 5. Kaiser Goggles DE Lv 1-10 (10 pieces)
kaiser_de_pieces = [make_piece(iid, f'Lv {idx+1} [DE]', 'ไกเซอร์ป้องกัน') for idx, iid in enumerate(range(47598, 47608))]

# 6. Kaiser Goggles HP Lv 1-10 (10 pieces)
kaiser_hp_pieces = [make_piece(iid, f'Lv {idx+1} [HP]', 'ไกเซอร์พลังชีวิต') for idx, iid in enumerate(range(47617, 47627))]

goggle_items = [
    {
        'id': 'goggles_tamer_all_levels',
        'name': 'แว่นตาของเทมเมอร์ (Tamer\'s Goggles - แสดงครบทุกเลเวล 1 ถึง 15 & ที่สมบูรณ์ รวม 16 ชิ้น)',
        'type': 'แว่นตาเสริมแกร่ง (Upgradable Goggles)',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(76664),
        'icon_id': 76664,
        'desc': get_desc(76664, 'แว่นตาของเทมเมอร์ที่ผ่านการอัปเกรดจนถึงขีดสุด แสดงครบทุกเลเวลตั้งแต่ Lv 1 ถึง Lv 15 และแว่นตาของเทมเมอร์ที่สมบูรณ์ เพิ่มค่าความแม่นยำ (Hit Rate - HT) สูงสุดในเกม เพื่อไม่ให้การโจมตีและการใช้สกิลติด Miss ในดันเจี้ยนระดับสูง'),
        'source': 'อัปเกรดจากแว่นตา Lv.1 โดยใช้หินอัปเกรดแว่นตาที่ NPC ศูนย์บัญชาการ DATS',
        'stats': {
            'Lv 1 [76649]': 'แว่นตาเริ่มต้น พลังยังไม่ตื่นขึ้น',
            'Lv 5 [76653]': 'Tamer Attack +30~150, Exp +4%~20%',
            'Lv 10 [76658]': 'Tamer Attack +55~275, Exp +10%~50%',
            'Lv 15 [76663]': 'Tamer Attack +80~400, Exp +20%~100%, Tamer HP +500',
            'ระดับสมบูรณ์ (Max) [76664]': 'Hit Rate (HT) +1,500 - +2,000, Tamer HP +800, Tamer AT +200 (BiS)'
        },
        'pieces': tamer_goggles_all_levels,
        'notes': 'จำเป็นอย่างยิ่งสำหรับการลงดันเจี้ยนระดับยาก เช่น ฟานลองมอนฮาร์ด หรือรอยัลเบส ที่มอนสเตอร์มีค่าหลบหลีก (EV) สูง'
    },
    {
        'id': 'goggles_kaiser_all_levels',
        'name': 'แว่นตาของดิจิมอนไกเซอร์ (Kaiser\'s Goggles - แสดงครบทุกเลเวล 1 ถึง 10 ครบทุกสาย HT/EV/CT/DE/HP)',
        'type': 'แว่นตาเสริมแกร่งดิจิมอนไกเซอร์',
        'duration': 'ถาวร (Permanent)',
        'icon': client_icon(47550),
        'icon_id': 47550,
        'desc': 'แว่นตาสีดำของดิจิมอนไกเซอร์ แสดงครบทุกเลเวลการเสริมแกร่งตั้งแต่ Lv 1 ถึง Lv 10 ครบทั้ง 5 สายสเตตัส ได้แก่ [HT] แม่นยำ, [EV] หลบหลีก, [CT] คริติคอล, [DE] ป้องกัน และ [HP] พลังชีวิต',
        'source': 'ดรอปจากดันเจี้ยนห้องแล็บดิจิมอนไกเซอร์',
        'stats': {
            'สายแม่นยำ [HT: 47541-47550]': 'Hit Rate +1,000 - +1,500, Skill Damage +10%',
            'สายหลบหลีก [EV: 47560-47569]': 'Evasion +15% - +25%, Defense +150',
            'สายคริติคอล [CT: 47579-47588]': 'Critical Rate +20%, Critical Damage +10%',
            'สายป้องกัน [DE: 47598-47607]': 'Defense +200, Max HP +800',
            'สายพลังชีวิต [HP: 47617-47626]': 'Max HP +1,500, Tamer HP +600'
        },
        'pieces': kaiser_ht_pieces + kaiser_ev_pieces + kaiser_ct_pieces + kaiser_de_pieces + kaiser_hp_pieces
    }
]
categories.append({
    'id': 'goggles',
    'name': 'แว่นตา (Goggles)',
    'desc': 'อุปกรณ์ช่องแว่นตา ช่วยเพิ่มค่าความแม่นยำ (Hit Rate - HT) สูงสุดในเกม แสดงครบทุกเลเวล (แว่นตาเทมเมอร์ Lv 1-15 & สมบูรณ์, แว่นตาไกเซอร์ Lv 1-10 ครบทุกสาย รวม 66 ชิ้นส่วน)',
    'icon': client_icon(76664),
    'items': goggle_items
})

# =========================================================================
# 12. XAI, ดิจิออร่า & ปีกป้ายแม่เหล็ก (ทุกเวอร์ชัน)
# =========================================================================
xai_pieces_all = [
    make_piece(40014, 'Ver.I', 'กิจกรรม'),
    make_piece(40017, 'Ver.II', '30 วัน'),
    make_piece(40020, 'Ver.III', '30 วัน'),
    make_piece(40023, 'Ver.IV', '30 วัน'),
    make_piece(40035, 'Ver.V', '30 วัน'),
    make_piece(40038, 'Ver.VI', '30 วัน'),
    make_piece(40078, 'Ver.VI (ซากุระ)', '30 วัน'),
    make_piece(40082, 'Ver.สายฟ้า', '30 วัน'),
    make_piece(40092, 'Ver.สายฟ้า2', '30 วัน'),
    make_piece(40090, 'Ver.X-Mas', '30 วัน'),
    make_piece(40125, 'Ver.Spring', '30 วัน'),
    make_piece(40127, 'Ver.Anniversary', 'พิเศษ')
]

xai_items = [
    {
        'id': 'xai_system_all_versions',
        'name': 'ระบบ XAI (XAI System - แสดงครบทุกเวอร์ชัน Ver. I ถึง Ver. VI, ซากุระ, สายฟ้า, X-Mas, Anniversary)',
        'type': 'อุปกรณ์ขับเคลื่อน X-Antibody (XAI)',
        'duration': '7 วัน / 15 วัน / 30 วัน / ถาวร',
        'icon': client_icon(40014),
        'icon_id': 40014,
        'desc': get_desc(40014, 'อุปกรณ์ XAI สำหรับกักเก็บพลังงาน X-Gauge เพื่อรักษาและคงสถานะการวิวัฒนาการของดิจิมอนร่าง X-Antibody แสดงครบทุกเวอร์ชันและทุกรุ่นพิเศษในเซิร์ฟไทย'),
        'source': 'เควสต์เกาะไฟล์ / แคชช็อป / กิจกรรม X-Antibody',
        'stats': {
            'XAI Ver. I [40014]': 'ความจุ X-Gauge: 2,000 หน่วย',
            'XAI Ver. II [40017]': 'ความจุ X-Gauge: 3,000 หน่วย, Max HP +200',
            'XAI Ver. III [40020]': 'ความจุ X-Gauge: 4,000 หน่วย, Max HP +400, AT +100',
            'XAI Ver. IV [40023]': 'ความจุ X-Gauge: 5,000 หน่วย, Max HP +600, AT +150',
            'XAI Ver. V [40035]': 'ความจุ X-Gauge: 6,000 หน่วย, Max HP +800, AT +200',
            'XAI Ver. VI [40038]': 'ความจุ X-Gauge: 8,000 หน่วย, Max HP +1,000, AT +250',
            'XAI รุ่นพิเศษ (ซากุระ/สายฟ้า/X-Mas/Anniversary)': 'ความจุ X-Gauge: 10,000 - 12,000 หน่วย, Max HP +1,500, AT +300, คริสตัลลดช้าลง 50%'
        },
        'pieces': xai_pieces_all
    },
    {
        'id': 'digiaura_system',
        'name': 'ดิจิออร่า & โจเกรสชิป (DigiAura & Jogress Chip - 1D, 7D, 15D, 30D, ถาวร & ฮาโลวีน)',
        'type': 'ออร่าพลังงานดิจิโซล',
        'duration': '1 วัน / 7 วัน / 15 วัน / 30 วัน / ถาวร',
        'icon': client_icon(5107),
        'desc': 'ไอเทมติดตั้งในช่องออร่า ช่วยให้การรักษาร่างวิวัฒนาการของดิจิมอนคู่หูไม่สูญเสียค่าดิจิโซล (DS) 0 หน่วยตลอดเวลา และโจเกรสชิปที่ช่วยให้คงร่างโจเกรสได้ตลอดเวลา',
        'source': 'แคชช็อป / กิจกรรมล็อกอิน / แลกเปลี่ยนเหรียญอารีน่า',
        'stats': {
            'ดิจิออร่า [ถาวร] [5107]': 'ลดการใช้ DS ในการคงร่างวิวัฒนาการเหลือ 0 หน่วยถาวร (ฟรี DS 100%)',
            'ดิจิออร่า (30 วัน) [5104]': 'ฟรี DS 100% ระยะเวลา 30 วัน',
            'โจเกรสชิป': 'ทำให้สามารถคงร่างรวมร่างโจเกรสได้โดยไม่ต้องใช้ชิปเซ็ตทีละอัน',
            'ฮาโลวีน ดิจิออร่า': 'ฟรี DS 100% + เพิ่ม Max HP +500, AT +200'
        },
        'pieces': [
            make_piece(5103, 'ออร่า', 'แบบทั่วไป'),
            make_piece(5104, 'ออร่า', '30 วัน'),
            make_piece(5107, 'ออร่า', 'ถาวร')
        ]
    },
    {
        'id': 'magnetic_id_cards',
        'name': 'บัตรชื่อแม่เหล็ก & ป้ายชื่อ (Magnetic ID Cards - Kaiser, Dark, Rainbow, Time Ruler)',
        'type': 'บัตรชื่อแม่เหล็กดูดของอัตโนมัติ',
        'duration': '30 วัน / ถาวร',
        'icon': wiki_icon('Fancy_ID_Card_-_Dark_Shadow.png', 181203),
        'desc': 'บัตรประจำตัวเทมเมอร์แบบแม่เหล็ก ช่วยดูดเก็บไอเทมที่ดรอปจากมอนสเตอร์รอบตัวเข้าสู่กระเป๋าสัมภาระโดยอัตโนมัติจากระยะไกล พร้อมเอฟเฟกต์กรอบชื่อและบัฟสเตตัส',
        'source': 'แคชช็อป / กิจกรรมกล่องสมบัติแม่เหล็ก',
        'stats': {
            'ฟังก์ชันหลัก': 'ดูดเก็บไอเทมดรอปจากระยะไกลอัตโนมัติ 100%',
            'Magnetic ID Card - Kaiser': 'ดูดของอัตโนมัติ + Tamer AT +300, EXP +100%',
            'Magnetic ID Card - Time Ruler [HT]': 'ดูดของอัตโนมัติ + Hit Rate +500',
            'Magnetic ID Card - Rainbow': 'ดูดของอัตโนมัติ + กรอบชื่อสายรุ้งสุดเท่'
        }
    }
]
categories.append({
    'id': 'xai_aura_aux',
    'name': 'XAI, ดิจิออร่า & ปีกป้ายแม่เหล็ก',
    'desc': 'อุปกรณ์สนับสนุนการเล่น ได้แก่ ระบบ XAI สำหรับดิจิมอน X-Antibody แสดงครบทุกเวอร์ชัน, ดิจิออร่าลดการใช้ DS เหลือ 0 และบัตรชื่อแม่เหล็กดูดเก็บไอเทมอัตโนมัติ',
    'icon': client_icon(40014),
    'items': xai_items
})

# =========================================================================
# Output Assembly & Strict Disk Image Validation
# =========================================================================
final_data = {
    'version': '2.7.0',
    'updated_at': '2026-11-25',
    'server': 'Thai Official Server',
    'categories': categories
}

total_items = 0
total_pieces = 0
missing_icons = []

for cat in categories:
    for it in cat['items']:
        total_items += 1
        icon_path = it.get('icon', '')
        if icon_path.startswith('/images/'):
            full_p = os.path.join(IMAGES_DIR, icon_path[len('/images/'):])
            if not os.path.exists(full_p) or os.path.getsize(full_p) == 0:
                missing_icons.append((it['name'], icon_path))
        if 'pieces' in it:
            for p in it['pieces']:
                total_pieces += 1
                p_icon = p.get('icon', '')
                if p_icon.startswith('/images/'):
                    full_p = os.path.join(IMAGES_DIR, p_icon[len('/images/'):])
                    if not os.path.exists(full_p) or os.path.getsize(full_p) == 0:
                        missing_icons.append((p['name'], p_icon))

print(f"Generated {len(categories)} categories, {total_items} main items, {total_pieces} pieces.")
print(f"Missing icons: {len(missing_icons)}")
if missing_icons:
    for m in missing_icons[:10]:
        print("  Missing:", m)

# Write to files
with open(OUT_FILE_1, 'w', encoding='utf-8') as f:
    json.dump(final_data, f, ensure_ascii=False, indent=2)

with open(OUT_FILE_2, 'w', encoding='utf-8') as f:
    json.dump(final_data, f, ensure_ascii=False, indent=2)

print(f"Successfully saved to {OUT_FILE_1} and {OUT_FILE_2}")
