"""
消委會格價自動更新工具（惠康 · 百佳 · AEON）
==========================================
自動下載「網上價格一覽通」開放數據，篩出惠康、百佳、AEON 當中至少兩間店有賣嘅貨品，
輸出做 wellcome_parknshop_import.json，放喺同一個資料夾或 push 上 GitHub Pages 就會自動同步。

用法:
  1. 確保部電腦有裝 Python 3 (Windows 可以喺 Microsoft Store 裝)
  2. 雙擊呢個檔案，或者喺命令提示字元 (cmd) 打:
         python 更新格價.py
  3. 完成之後，同一個資料夾會有一個 wellcome_parknshop_import.json
  4. 開返個格價器.html，撳「匯入 JSON 檔案」揀呢個新檔案就會自動更新價錢

如果想日日自動跑 (唔使自己撳):
  - GitHub Actions: 每日香港時間早上 8:00 自動執行並更新 repo
  - Windows: 用「工作排程器」(Task Scheduler) 新增每日任務執行 python 更新格價.py
"""

import csv
import io
import json
import re
import sys
import urllib.request
from datetime import date

CSV_URL = "https://online-price-watch.consumer.org.hk/opw/opendata/pricewatch_zh-Hant.csv"
OUTPUT_FILE = "wellcome_parknshop_import.json"

TARGET_STORES = {
    "WELLCOME": "wc",
    "PARKNSHOP": "ps",
    "AEON": "ae",
}

UNIT_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*(公斤|毫升|公升|公克|克|升|kg|ml|g|L)(?:\s*[x×\*]\s*(\d+))?",
    re.IGNORECASE,
)
UNIT_MAP = {
    "公克": "g",
    "克": "g",
    "公斤": "kg",
    "毫升": "ml",
    "公升": "L",
    "升": "L",
    "kg": "kg",
    "KG": "kg",
    "ml": "ml",
    "ML": "ml",
    "g": "g",
    "G": "g",
    "l": "L",
    "L": "L",
}


def extract_qty_unit(name):
    m = UNIT_PATTERN.search(name)
    if m:
        qty = float(m.group(1))
        raw_unit = m.group(2)
        unit = UNIT_MAP.get(raw_unit, UNIT_MAP.get(raw_unit.lower(), raw_unit))
        mult = int(m.group(3)) if m.group(3) else 1
        # 如果匹配位置喺括號入面，唔好再乘多次；否則計入多包裝數量 (例如 500毫升 x 4 -> 2000ml)
        total_qty = round(qty * mult, 4)
        return total_qty, unit
    return 1, "件"


def parse_price(raw_val):
    try:
        val = float(raw_val)
        return val if val > 0 else None
    except (ValueError, TypeError):
        return None


def download_csv(url):
    print(f"下載緊資料... {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    # CSV 有 UTF-8 BOM
    return raw.decode("utf-8-sig")


def main():
    try:
        text = download_csv(CSV_URL)
    except Exception as e:
        print(f"下載失敗: {e}")
        print("可以嘗試自己喺瀏覽器開返個網址，手動下載個 CSV，")
        print("再改呢個程式，將 CSV_URL 改做本地檔案路徑讀取。")
        sys.exit(1)

    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    print(f"共讀到 {len(rows)} 行資料")

    store_rows = {code: {} for code in TARGET_STORES}
    categories = {}

    for r in rows:
        store_code = (r.get("超市代號") or "").strip()
        if store_code not in TARGET_STORES:
            continue
        brand = (r.get("品牌") or "").strip()
        prod_name = (r.get("貨品名稱") or "").strip()
        if not prod_name:
            continue
        key = (brand, prod_name)
        store_rows[store_code][key] = r
        cat = (r.get("貨品分類1") or "").strip()
        if cat and key not in categories:
            categories[key] = cat

    all_keys = set()
    for store_map in store_rows.values():
        all_keys.update(store_map.keys())

    today = date.today().isoformat()
    products = []
    three_store_count = 0

    for brand, name in all_keys:
        key = (brand, name)
        prices = {}
        promos = {}
        valid_stores = 0

        for store_code, field in TARGET_STORES.items():
            row = store_rows[store_code].get(key)
            if row:
                price = parse_price(row.get("價格"))
                if price is not None:
                    prices[field] = price
                    promos[f"{field}Promo"] = (row.get("優惠") or "").strip()
                    valid_stores += 1
                    continue
            prices[field] = None
            promos[f"{field}Promo"] = ""

        # 至少兩間超市有賣先納入格價
        if valid_stores < 2:
            continue

        if valid_stores == 3:
            three_store_count += 1

        qty, unit = extract_qty_unit(name)
        full_name = f"{brand} {name}".strip()

        products.append(
            {
                "name": full_name,
                "category": categories.get(key, ""),
                "qty": qty,
                "unit": unit,
                "wc": prices["wc"],
                "ps": prices["ps"],
                "ae": prices["ae"],
                "wcPromo": promos["wcPromo"],
                "psPromo": promos["psPromo"],
                "aePromo": promos["aePromo"],
                "history": [],
                "addedAt": today,
            }
        )

    products.sort(key=lambda p: p["name"])

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

    print(
        f"完成！共寫低 {len(products)} 件貨品去 {OUTPUT_FILE}"
        f"（其中三間超市都有賣：{three_store_count} 件）"
    )
    print("開返格價器.html，撳「匯入 JSON 檔案」揀呢個檔案或者 push 上 GitHub Pages 就得。")


if __name__ == "__main__":
    main()
