# [交件送審 R1] T-20261210-bffc13｜職人食堂官網2.0前端建置與部署
> 摘要：neo 提交第 1 輪交付物，請戴明審查。
> 狀態：待驗證（已交件，待戴明審查）

---

| 欄位 | 內容 |
| :--- | :--- |
| 任務編號 | `T-20261210-bffc13` |
| 信件類型 | `submit` |
| 寄件人 | `neo` |
| 收件人 | `deming` |
| 審查輪次 | 第 1 輪 |
| 任務類別 | 職人食堂官網2.0前端建置與部署 |
| 寄件時間 | 2026-12-10T01:33:19 |
| 交付物路徑 | `00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/clients/01_Taitung_Shokunin_Diner/website/index.html` |

---

## 交件送審資訊

- 交付作者：`neo`
- 交付物檔案：`00-05_AI_Education/Tutorial_08_Google_Business_AI_Manager/clients/01_Taitung_Shokunin_Diner/website/index.html`
- 交付物 SHA256：`d6c3142b63516f1d226a6e47397d6c02e6e8d07aca6742c48701e9e7904b3cc6`
- 交件說明：完成職人食堂官網2.0響應式單頁應用建置並部署至GitHub Pages，已通過HTTP 200、零破圖與零內部代號驗證

## 戴明審查指令

執行 `dispatch.py review --task T-20261210-bffc13` 進行四道審查把關。

## 專案現場紅線清單（FIELD_NOTES）

# 🎨 職人食堂｜AI 生圖現場視覺與真實道具規範 (Visual Reference Guide)

> **建立日期**：2026-12-08  
> **資料來源**：創辦人（品碩）實地拍攝之 16 張門市現場高畫質照片（歸檔於 `reference_photos/`）  
> **核心鐵律**：未來為「職人食堂」產出 Google 商家相簿、最新動態貼文或官網配圖時，**嚴禁憑空捏造不符合本店風格的昂貴日料高級擺盤或不存在的裝潢**，必須嚴格對齊以下現場物理特徵！

---

## 一、 現場照片分類歸檔索引 (`reference_photos/`)

| 分類目錄 | 檔案清單 | 關鍵參考內容 |
| :--- | :--- | :--- |
| **`storefront/`** | `01_facade_full_IMG_2675.JPG`<br>`02_round_lightbox_IMG_2676.JPG`<br>`03_entrance_glass_door_IMG_2681.JPG` | 米棕色書法橫招牌、圓形白底黑紅字吊掛燈箱、白鐵餐台與竹蒸籠、白格子玻璃門與木匾「食堂」、中山里安慶街60號門牌 |
| **`interior/`** | `01_kitchen_cooking_stove_IMG_2680.JPG`<br>`02_interior_counter_view_IMG_2682.JPG`<br>`03_interior_wide_angle_IMG_2683.JPG`<br>`04_wall_poster_dishes_IMG_2688.JPG`<br>`05_dining_area_tables_IMG_2689.JPG`<br>`06_dining_area_seating_IMG_2690.JPG` | **淺原木色紋理桌面**、黑色鐵藝椅、米白碎花壁紙＋局部紅磚裝飾、**暖黃色日式圓燈籠**、**大紅底白字「職人食堂」暖簾**、正紅色收銀台、雪平鍋現煮廚房 |
| **`dishes/`** | `01_udon_real_dish_IMG_2686.JPG`<br>`02_yakiniku_donburi_real_dish_IMG_2687.JPG` | 現場真實出餐擺盤、碗盤器皿形狀與配料比例（最關鍵的 AI 食材/器皿參照基準！） |
| **`menu/`** | `01_menu_full_spread_IMG_2677.JPG`<br>`02_menu_donburi_side_IMG_2678.JPG`<br>`03_menu_udon_dumpling_side_IMG_2679.JPG`<br>`04_counter_photo_menu_IMG_2684.JPG`<br>`05_counter_payment_and_menu_IMG_2685.JPG` | 雙面完整菜單、實體餐點照片牆、收銀台立牌（確認支援 **LINE Pay / 全支付 PXPay Plus / TWQR**） |

---

## 二、 AI 生圖「真實器皿與擺盤」強制規格

以後呼叫 `image-generator` 生成「職人食堂」餐點圖時，必須在 Prompt 中明確指定以下真實道具特徵，確保生成圖與現場端上桌的樣子高度一致（避免客訴落差）：

### 1. 烏龍麵系列（參考 `dishes/01_udon_real_dish_IMG_2686.JPG`）
* **器皿**：**深黑色帶有灰白刷紋質感的粗陶大圓拉麵碗**（不可用純白磁碗或華麗漆器）。
* **真實配料**：Q彈讚岐烏龍麵、煎香微焦糖色的燒肉片（豬肉或牛肉）、1 條蟹味棒、半顆水煮蛋、1 顆貢丸、1 隻帶殼熟鮮蝦、脆綠切塊高麗菜、撒上翠綠蔥花。
* **視覺調性**：熱氣蒸騰、家常澎湃料多實在。

### 2. 丼飯系列（參考 `dishes/02_yakiniku_donburi_real_dish_IMG_2687.JPG`）
* **器皿**：**黑色亮面圓形深丼飯碗**。
* **真實配料**：炙燒醬香肉片鋪飯、韓式泡菜、翠綠青花菜佐白色胡麻醬、細海苔絲、白色脆筍絲、切半／摺疊狀煎荷包蛋淋醬油膏、撒上黑白芝麻與少許蔥花。

### 3. 小籠湯包・蒸餃系列（參考 `menu/04_counter_photo_menu_IMG_2684.JPG`、`storefront/01_facade_full_IMG_2675.JPG`）
* **器皿**：
  * **內用出餐**：**白色長條形瓷盤（盤緣右側自帶圓形小醬料凹槽）**，一字排開擺放 8 粒現蒸湯包/蒸餃，旁佐白嫩薑絲與深色醬油醋。
  * **現蒸意象**：門口白鐵餐台上的**傳統深色竹蒸籠**。

---

## 三、 AI 生圖「環境背景與光線」規範

1. **純餐點微距特寫（預設推薦）**：
   * 若背景需帶到桌面，請一律使用 **「淺原木色紋理餐桌（light oak wood tabletop）」**，切勿使用大理石或深色高級吧台。
   * 局部帶到廚房作業或櫃檯邊緣時，可出現 **正紅色桌面** 或 **不鏽鋼檯面**。
2. **帶入店內氛圍時（Context Shots）**：
   * 背景虛化（Bokeh）可隱約呈現：**暖黃色日式圓燈籠**、**大紅底白字日式門簾（暖簾）**、淺色溫馨的室內白光混和暖黃燈光。
   * 呈現「在地家庭食堂、乾淨明亮、真材實料、溫暖日常」的氛圍，絕不套用冷冽高檔米其林風格。

---

## 四、 連帶發現之商家檔案更新建議（待品碩拍板執行）

從本次實拍照片中，雪柔額外核對出兩項與目前 Google 商家設定有差異的真實情報：
1. **支付方式更新**：現場收銀台明確擺設 **LINE Pay**、**全支付（PXPay Plus）** 與 **TWQR** 立牌（目前 Google 商家屬性仍標註「只收現金」，建議解除「只收現金」標籤並改為支援行動支付！）。
2. **菜單與價格實拍全貌**：實拍菜單顯示更多品項與最新價格（例如：雞肉湯包 $80、素食蒸餃 $80、打拋豬蒸餃 $75、職人燒肉丼豬/牛 $160/$170、法式烤豬排飯 $210、蒲燒鰻魚丼 $385、燒肉烏龍麵各口味 $160~$185 等），日後可隨時一鍵透過 API 同步擴充進 Google 商家「編輯菜單」。
