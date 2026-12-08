# 第四十輪程式化衝突大審計報告 (taylor)

- **掃描簽章 (SCAN-DIGEST)**：`725f04526bf7040f`
- **總規則數**：0（現役/候選：0）
- **審計範圍**：`01_事實庫.md` 全庫 49 條（既有 #1–#39 對照本次新入庫第 31–40 輪 #40–#49；帳本累計 40 輪、`停機鎖=是`）

## 1. 矛盾比對
- 經程式掃描全量規則庫，0 項直接語義矛盾（forbid vs prefer 零交集）。
- 本輪（第 31–40 輪，事實庫 #40–#49）與全庫既有條目（#1–#39）逐條比對，共檢出 **7 項**「平台政策硬衝突／指標世代替代與適用邊界」（其中直接平台／法規行為衝突 **1 項**、指標迭代替代 **1 項**、需要補充適用條件 **5 項**；以下僅據實列出原句與張力點，未擅自調和或改動任何條目）：

1. **第 31 輪（#40｜Google 地圖禁止報酬換評政策） vs 第 3 輪（#12｜薦證廣告揭露）、第 9 輪（#18｜贈品額度上限）＆ 第 12 輪（#21｜免費試吃試用排除範圍）** 〔分類：真的衝突〕
   - **新入庫原句（#40）**：Contributions to Google Maps should reflect a genuine experience at a place or business, and a review or rating should reflect an actual experience with a business, and be genuine and unbiased. ... We do not allow merchants or users to: Solicit or encourage the posting of content that does not represent a genuine experience. Offer incentives – such as payment, discounts, free of cost goods and/or services – in exchange for posting any review or revision or removal of a negative review.
   - **既有條目原句（#12／#18／#21）**：薦證者與廣告主間具有非一般大眾可合理預期之利益關係者，應於廣告中充分揭露。 ／ 事業銷售商品或服務附送贈品，其贈品價值上限如下： 一、商品或服務價值在新臺幣一百元以上者，為商品或服務價值之二分之一。 ／ 下列各款情形不列入前條贈品、贈獎之適用範圍： 一、免費試吃、試用，及其他不以交易為要件之促銷行為。
   - **衝突在哪**：我國公平法架構（#12、#18、#21）在揭露利益關係或符合額度上限與排除條件下容許商業薦證與附送贈品；但 #40 Google 地圖政策明確禁止商家提供金錢、折扣或免費商品／服務作為換取任何評論、修改或刪除負評的誘因，兩者在「打卡／五星評論換優惠或贈品」實務上直接衝突，即使有利益揭露或符合贈品額度仍違反 Google 政策。

2. **第 34 輪（#43｜圖形 API「觀眾人數」衡量指標取代舊版「觸及人數」） vs 第 33 輪（#42｜舊版 `page_impressions_unique` 已停用）＆ 第 5 輪（#14｜互動誘餌降權涉及人為獲取 reach）** 〔分類：指標迭代替代（舊指標已停用）〕
   - **新入庫原句（#43／#42）**：我們計畫於 2026 年 6 月底前在圖形 API 中推出「粉絲專頁觀眾」衡量指標。「觀眾人數」衡量指標旨在取代舊版的「觸及人數」衡量指標，並提供一致的跨平台成效衡量功能（Facebook 和 Instagram），讓您知道看過一則內容的用戶人數。開發人員應開始計畫改用「觀眾人數」衡量指標，以確保繼續存取廣告受眾洞察報告。 ／ page_impressions_unique* 針對圖形 API 25 以上版本停用：看到你的任何粉絲專頁內容或相關內容進入其瀏覽畫面的用戶人數，包括貼文、打卡、廣告、曾與你專頁互動之用戶的社群資訊等內容。此衡量指標為 估計值 。
   - **既有條目原句（#14）**：Additionally, over the coming weeks, we will begin implementing stricter demotions for Pages that systematically and repeatedly use engagement bait to artificially gain reach in News Feed.
   - **衝突與替代點在哪**：#42 之 `page_impressions_unique` 已於圖形 API 第 25 版以上停用，#43 明確公告以「觀眾人數」（Viewers）取代舊版「觸及人數」作為跨 Facebook 與 Instagram 之成效口徑；歷史文件如 #14 仍沿用舊時期 `reach` 詞彙，新版指標與舊指標定義不可混用。

3. **第 32 輪（#41｜Google 商家檔案驗證與公開回覆審核機制） vs 第 0 輪（#9｜情感勞動 Emotional Labor）＆ 第 31 輪（#40｜真實評論政策）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#41）**：After your business is verified, you can reply to reviews on your Business Profile. ... Replies usually take up to 10 minutes to review, but sometimes a review can take up to 30 days. Your reply is publicly posted: If your reply is approved, it will be publicly posted under the customer’s review. It will appear like your business replied, and your personal name won't be shown.
   - **對照條目原句（#9／#40）**：Emotional labor is the act of managing one's own emotions and the emotions of others to meet job expectations. ／ Offer incentives – such as payment, discounts, free of cost goods and/or services – in exchange for posting any review or revision or removal of a negative review.
   - **張力與邊界在哪**：#41 規定僅完成驗證商家能以「商家名義」（不顯示個人姓名）公開回覆評論，且送審通常約需 10 分鐘、最長達 30 天；面對負評時受 #40 禁止誘導刪改負評限制，無法私下以補償要求刪評，而公開回覆本身又牽動 #9 客服情感勞動與品牌官方語氣把關。

4. **第 35 輪（#44｜LINE 官方帳號使用條款第 8 條） vs 第 8 輪（#17｜個資法第 19 與 20 條）＆ 第 18 輪（#27｜個資法第 8 條免告知情形）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#44）**：客戶只能在營運本帳號之必要範圍內，蒐集並使用用戶資訊。未經本公司之事前書面同意（包括經由電子郵件所授予之同意），客戶不得揭露、提供或洩漏用戶資訊給任何第三人，亦不得將該等資訊用於營運本帳號此一目的以外之其他目的。 ... 客戶應遵守個人資料保護法及其他與使用LINE官方帳號有關之資訊時之相關法律、命令、指引，例如於提供給本公司的資訊中包含個人資料時，應取得個人資料當事人之事前同意。
   - **既有條目原句（#17／#27）**：非公務機關對個人資料之利用，除第六條第一項所規定資料外，應於蒐集之特定目的必要範圍內為之。... 非公務機關於首次行銷時，應提供當事人表示拒絕接受行銷之方式，並支付所需費用。 ／ 有下列情形之一者，得免為前項之告知：...
   - **張力與邊界在哪**：#27 在法定六款情形下免除個資法第 8 條告知義務，#17 亦設法定特定目的外利用事由；但透過 LINE 官方帳號取得之用戶資訊另受 #44 平台契約限制（未經 LINE 事前書面同意不得揭露給第三人或作營運帳號以外目的使用，且提供予 LINE 公司之資訊含個資時須取得當事人事前同意），契約門檻高於單純免告知條款。

5. **第 36 輪（#45｜消保法第 23 條媒體經營者連帶責任） vs 第 6 輪（#15｜公平法第 21 條薦證者十倍上限）、第 14 輪（#23｜消保法第 22 條）＆ 第 19 輪（#28｜網路廣告主）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#45）**：刊登或報導廣告之媒體經營者明知或可得而知廣告內容與事實不符者，就消費者因信賴該廣告所受之損害與企業經營者負連帶責任。 前項損害賠償責任，不得預先約定限制或拋棄。
   - **既有條目原句（#15／#23／#28）**：但廣告薦證者非屬知名公眾人物、專業人士或機構，僅於受廣告主報酬十倍之範圍內，與廣告主負連帶損害賠償責任。 ／ 企業經營者應確保廣告內容之真實，其對消費者所負之義務不得低於廣告之內容。 ／ 前項所稱廣告主，包含經常提供商品或服務從事交易之社群網站用戶(例如：部落客、網紅、直播主等)。
   - **張力與邊界在哪**：#15 對一般薦證者設有報酬十倍連帶責任上限，但 #28 將經常交易之社群用戶認定為廣告主，#45 更課予明知或可得而知廣告不實之「媒體經營者」連帶賠償責任且**不得預先約定限制或拋棄**；跨通路合作或委刊條款若企圖以契約免除責任，在媒體經營者要件下會與 #45 強制規定衝突。

6. **第 37 輪（#46｜TWNIC 2025 上網率與 70 歲以上長者上網率 53.80%） vs 第 0 輪（#5｜社會資本）＆ 第 26 輪（#35｜線下互惠與 e-mail 頻率負相關）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#46）**：台灣整體上網率達88.75%，較2024年的88.39% 提升0.36個百分點；其中固網上網率為69.77%，行動上網率高達87.12%，5G行動上網率也攀升至40.76%。 ... 值得關注的是，70歲以上長者上網率從2024年的50.20% 提升至2025年的53.80%，增加3.6個百分點
   - **既有條目原句（#5／#35）**：Social capital is a concept used in sociology and economics to define networks of relationships which are productive towards advancing the goals of individuals and groups. ／ Reciprocation likelihood was negatively correlated with perceived threat/suspicion and e-mail use. It appears that reciprocating a gift from a stranger in offline settings may be less likely than expected.
   - **張力與邊界在哪**：#46 反映全體行動上網率雖高（87.12%），70 歲以上長者上網率僅 53.80%，仍有將近半數高齡族群未上網，單靠社群與數位訊息無法完整涵蓋高齡端；同時 #35 亦顯示數位工具使用頻率高未必轉化為線下互惠信任，高齡孝親與實體社區仍須補齊線下觸點（#5 關係網絡）。

7. **第 38–40 輪（#47 A/B 測試、#48 工作階段轉換率、#49 UTM 參數） vs 第 25 輪（#34｜發表偏誤）、第 29 輪（#38｜故事與事實）＆ 第 30 輪（#39｜峰終定律非加總交互作用）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#47／#48／#49）**：An A/B test (also known as an A/B/n test or A/B experiment) is a randomized experiment using 2 or more variants on the same web page. ... Each variant is shown to a random sample of users at the same time. ／ Session key event rate = number of sessions in which a key event happened / total number of sessions ／ utm_content : Use to differentiate creatives.
   - **既有條目原句（#34／#38／#39）**：Journals tend to publish only statistically significant evidence, creating a scientific record that markedly overstates the size of effects. ／ coupling facts with stories can either enhance or undermine persuasion. ／ the effect of optimizing one node was reduced when the other node had already been optimized.
   - **張力與邊界在哪**：#47–#49 提供標準化實驗與歸因量測框架（A/B 隨機分流、轉換率公式、`utm_content` 創意辨識），可用來驗證 #38（純事實 vs 故事嵌入）等行銷假設；但若於多節點頁面同時上線優化測試，會受 #39 非加總交互作用影響而不宜假設效果線性疊加，且內部覆盤不可只挑選顯著勝出案例而落入 #34 的選擇性呈現偏誤。

## 2. 互斥掃描
- 經程式掃描所有正則與數值上下限，0 項互斥死鎖現象。
- 人工交叉檢核全庫 49 條：除上述 #40 與「報酬換評」活動之政策直接衝突（實務應禁止該類換評誘因），及 #42 已停用指標與 #43 新指標之世代替換外，其餘皆屬跨法規與跨領域邊界條件，無無法拆解之規則系統互斥死鎖（**0 項系統規則死鎖**）。

## 3. 淘汰清單
- 本周期無過期或劣化待退場規則，全數通過真值檢驗。
- 檢視 `01_事實庫.md` 全庫 49 條（含新入庫 #40–#49 與既有 #1–#39）：
  - **已停用／被取代之舊指標條目（列為待汰換／僅作歷史對照，未刪條目）**：
    - **#42（第 33 輪｜Meta 圖形 API 粉絲專頁洞察報告對觸及人數指標之定義（舊指標，已停用））**：條目原文已明示 `page_impressions_unique* 針對圖形 API 25 以上版本停用`，並由 **#43（第 34 輪｜圖形 API「觀眾人數」衡量指標）** 取代；建議保留作為 API v20→v25 指標口徑交接對照，後續報表與營運規則不得再採舊版 `page_impressions_unique` 定義。
  - **延續既有備查清單（未刪條目）**：
    - **#15 與 #22 部分原句重複**：同引公平法第 21 條網址，#15 收錄第 1、5 項，#22 收錄第 1、3、4 項，其中第 1 項開頭一句重複。
    - **#30–#39（第 21–30 輪 PubMed 來源）**：靠的註記 PubMed 網頁拒絕其端抓取，摘句與是否撤稿留待 Opus 複審（本機 `bionic_knowledge_gate.py check` 全數通過）。
  - **立即刪除條目數**：0 條（本報告僅列出供創辦人與靠的裁決，未擅自刪改事實庫）。
