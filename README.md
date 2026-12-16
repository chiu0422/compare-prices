# 惠康 · 百佳 · AEON 超市格價器

自動比較 **惠康 (Wellcome)**、**百佳 (ParknShop)** 同 **AEON** 三間超市貨品價錢嘅工具，資料源自消委會「網上價格一覽通」開放數據。

## 網上開啟

部署 GitHub Pages 之後，喺瀏覽器開：

```
https://<你嘅github user>.github.io/<repo名>/格價器.html
```

開頁會自動讀取 `wellcome_parknshop_import.json` 同步最新價錢，並會用瀏覽器 `localStorage` 永久記住你嘅最愛清單同手動改動。

## 主要功能

- **三間超市同場格價**：涵蓋惠康、百佳、AEON 當中至少兩間有售嘅貨品（支援「三間都有」篩選）
- **自動計優惠後實際價**：支援買 N 件平 $X、買 N 件 $X、買 N 送 M、第 2 件半價、+$1 多 1 件、折頭同多段優惠比較
- **穩定記錄最愛**：獨立儲存喺 `localStorage`，重新整理網頁或每日同步新價錢都唔會唔見
- **分類 / 篩選 / 排序**：支援消委會貨品分類、按最平超市篩選、按慳最多百分比／金額排序
- **手動新增同更新價錢**：內置表單即時修改三間超市價錢及優惠，並保留歷史價格記錄

## 檔案講解

- **格價器.html** — 主格價工具網頁
- **更新格價.py** — 下載消委會 CSV，篩出惠康／百佳／AEON 至少兩間有賣嘅貨品，輸出做 `wellcome_parknshop_import.json`
- **wellcome_parknshop_import.json** — 最新一次嘅比對結果（由 GitHub Actions 每日自動生成）
- **.github/workflows/update-price.yml** — 排程任務，每日香港時間早上 8 點自動跑 `更新格價.py` 並 commit 返入 repo

## 手動即刻更新一次

1. 入 repo，揀「Actions」頁
2. 左邊揀「每日更新格價」
3. 撳「Run workflow」→「Run workflow」
4. 等大概 1 分鐘，repo 入面嘅 JSON 就會更新

## 本機執行（唔經 GitHub）

```bash
python 更新格價.py
```

會喺同一資料夾生成新嘅 JSON，再喺 `格價器.html` 撳「匯入 JSON」揀嗰個檔案就得。

---
資料來源：[消委會網上價格一覽通](https://online-price-watch.consumer.org.hk/opw/) 開放數據，每日更新。
