# 天母的優格（簡琛祐）全站設計與靜態產生專案

本專案為「天母的優格（簡琛祐）」全站 24 頁一致性重塑專案，以暖曜石暗黑建築美學（`#131209` / `#181818` / `#1F1F1F`）與暖香檳金點綴（`#D4C3A1`）統一全站設計語言，並完整保留原網站所有真實物件規格、實價登錄依據、市場稅務文章與法定證照揭露。

## 全站頁面結構（24 頁 ＋ `sitemap.xml`）

- `index.html`：天母高資產屋主專屬 Landing Page
- `about/index.html`：關於簡琛祐（真實背景、六大技術、服務範圍）
- `for-sale/index.html`：待售物件總覽（15 件真實物件多維度即時篩選與排序）
- `listings/<slug>/index.html`：15 件物件專屬詳細頁（含互動相簿燈箱、格局圖、影音與實價查詢範圍）
- `articles/index.html`：市場與稅務研究筆記總覽（分類篩選與搜尋）
- `articles/<slug>/index.html`：3 篇長篇市場／稅務分析全文（附 KPI 卡片與資料來源）
- `contact/index.html`：一對一保密聯繫、賣屋／買屋雙模式線上預約表單與圓璽／中信門市據點
- `404.html`：品牌專屬 404 頁面
- `sitemap.xml`：完整收錄 23 個正式頁面路徑

## 維護與新增物件或文章方式（Pages CMS 後台）

內容改在 Pages CMS 後台（https://app.pagescms.org ，設定檔 `.pages.yml`）用中文表單編輯，按儲存後 GitHub Actions（`.github/workflows/build-site.yml`）會自動執行建站、稽核並把產生的 HTML 推回 `main`，GitHub Pages 隨即發佈。

內容檔位置（建站程式只讀這些檔案）：

- `data/listings/<slug>.json`：每個物件一個檔（狀態選「已售」會自動從清單、首頁與網站地圖移除，物件頁下架）
- `content/articles/<slug>.md`：每篇文章一個 Markdown 檔（上方欄位 ＋ 正文，正文格式同文案管家文章區）
- `data/articles-legacy/<slug>.json`：三篇早期文章（舊版段落排版）
- `data/home.json`：首頁首屏、資歷小卡與兩個區塊標題；`index.html` 裡 `<!--cms:…-->`、`<!--gen:…-->` 標記之間的內容由建站程式產生，請不要直接改
- 圖片：`assets/images/listings/<slug>/`、`assets/images/articles/<slug>/`

產生的 HTML（`index.html`、`about/`、`for-sale/`、`listings/`、`articles/`、`contact/`、`404.html`、`sitemap.xml`）不要手改，改內容檔即可。本機重建：

```bash
pip install pyyaml
python scripts/build_site.py --verify
```

## 上線前請自行替換的佔位符

為嚴格遵守不捏造屋主評價與交易數字之原則，[index.html](index.html) 的「屋主委託見證與實績欄位」預留了以下佔位符（搜尋 `{{` 即可定位）：

- `{{屋主真實回饋 01：請填入實際成交屋主授權感言}}`
- `{{屋主稱謂與社區，例如：天母忠誠路屋主 陳先生}}`
- `{{屋主真實回饋 02：請填入實際成交屋主授權感言}}`
- `{{屋主稱謂與社區，例如：中山北路七段屋主 林女士}}`
- `{{累計協助成交總銷金額}}`
- `{{平均委託至成交天數}}`

## 部署至 GitHub Pages（`lohateve.github.io`）

將本目錄內除 `scripts/` 與 `data/` 以外的檔案（或整個專案目錄）推送至您的 `lohateve.github.io` 儲存庫根目錄即可上線；原有遠端圖片素材網址（`https://lohateve.github.io/assets/images/...`）皆已完整銜接。
