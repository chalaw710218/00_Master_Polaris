# 第三十輪程式化衝突大審計報告 (taylor)

- **掃描簽章 (SCAN-DIGEST)**：`725f04526bf7040f`
- **總規則數**：0（現役/候選：0）
- **審計範圍**：`01_事實庫.md` 全庫 39 條（既有 #1–#29 對照本次新入庫第 21–30 輪 #30–#39；帳本累計 30 輪、`停機鎖=是`）

## 1. 矛盾比對
- 經程式掃描全量規則庫，0 項直接語義矛盾（forbid vs prefer 零交集）。
- 本輪（第 21–30 輪，事實庫 #30–#39）與全庫既有條目（#1–#29）及同批心理學正反研究逐條比對，共檢出 **9 項**「適用邊界、反面證據張力與法規疊加限制」（其中直接語義矛盾 **0 項**、需要補充適用條件 **8 項**、互補與實務約束 **1 項**；以下僅據實列出原句與張力點，未擅自調和或改動任何條目）：

1. **第 21 輪（#30｜社會規範統合分析與發表偏誤） vs 第 0 輪（#5｜社會資本）＆ 第 26 輪（#35｜線下互惠重現失敗）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#30）**：The relationship was stronger for injunctive than descriptive norms, when the norm referent was friends and family (vs. no referent or another ingroup), for internalized (vs. externally presented) norms, and potentially when the giving behavior was observed by others. ... Effects, however, were only found in published research and non-preregistered studies.
   - **對照條目原句（#5／#35）**：Social capital is a concept used in sociology and economics to define networks of relationships which are productive towards advancing the goals of individuals and groups. ／ The reciprocation rate was unexpectedly low (2%), which did not allow for a test of a similarity effect. ... It appears that reciprocating a gift from a stranger in offline settings may be less likely than expected.
   - **張力與邊界在哪**：#5 與 #30 顯示關係網絡與親友參照規範具較強正向關聯，但 #30 同時指出該效果僅見於已發表且未預先註冊之研究；#35 亦顯示陌生人線下互惠率僅 2% 且與威脅懷疑感呈負相關，將熟人社會規範效應外推至陌生客群時需留意發表偏誤與信任門檻。

2. **第 22 輪（#31｜單純曝光效應倒 U 型與聽覺例外） vs 第 0 輪（#2｜聲景）＆ 第 4 輪（#13｜Meta 多層排序模型）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#31）**：the mere exposure effect was characterized by a positive slope and negative quadratic effect consistent with an inverted-U shaped curve. In fact, such curves were associated with (a) all visual, but not auditory stimuli; (b) exposure durations shorter than 10 s and longer than 1 min
   - **既有條目原句（#2／#13）**：A soundscape is the acoustic environment as perceived by humans ／ the system determines which posts show up in your News Feed, and in what order, by predicting what you’re most likely to be interested in or engage with.
   - **張力與邊界在哪**：#31 指出單純曝光效應呈先升後降之倒 U 型曲線，且見於視覺刺激而不適用於聽覺刺激（與 #2 聲景感官通道不同），既存模型尚不足以完全解釋；在社群分發（#13）依據互動預測排序下，單純堆疊曝光頻次可能觸及倒 U 型反轉而降低興趣與互動。

3. **第 23 輪（#32｜損失趨避歷史重檢） vs 第 24 輪（#33｜框架效應統合分析）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#32）**：Specifically, the early studies of utility functions have shown that while very large losses are overweighted, smaller losses are often not. In addition, the findings of some of these studies have been systematically misrepresented to reflect loss aversion, though they did not find it.
   - **新入庫原句（#33）**：The use of loss-framed messages improved cancer detection behavior (OR 0.76, 95% CI 0.64-0.90; P=.001), and the results from subgroup analysis indicated that the effect would be weak with time. No effect of framing was found when effectiveness was assessed by attitudes (prevention: SMD=0.02, 95% CI -0.13 to 0.17; P=.79; detection: SMD=-0.05, 95% CI -0.15 to 0.05; P=.32) or intentions
   - **張力與邊界在哪**：#32 指出較小額損失往往不被過度權重且部分早期文獻曾遭誤述；#33 雖觀察到損失框架改善篩檢行為，但效果隨時間轉弱且對態度或意圖無效。兩者共同限制了「無條件套用損失趨避必勝」的推論。

4. **第 24 輪（#33｜健康溝通框架效應） vs 第 7 輪（#16｜食安法第 28 條）、第 14 輪（#23｜消保法第 22 條）＆ 第 19 輪（#28｜網路廣告真實義務）** 〔分類：互補與實務約束〕
   - **新入庫原句（#33）**：A total of 24 randomized controlled trials were included, predominantly examining message framing on cancer prevention and detection behavior change interventions. ... No effect of framing was found when effectiveness was assessed by attitudes ... or intentions
   - **既有條目原句（#16／#23／#28）**：食品、食品添加物、食品用洗潔劑及經中央主管機關公告之食品器具、食品容器或包裝，其標示、宣傳或廣告，不得有不實、誇張或易生誤解之情形。 食品不得為醫療效能之標示、宣傳或廣告。 ／ 企業經營者應確保廣告內容之真實，其對消費者所負之義務不得低於廣告之內容。 ／ 事業刊播網路廣告應善盡真實表示義務
   - **張力與邊界在哪**：#33 之損失框架研究脈絡屬癌症預防與篩檢行為干預；若將健康風險或損失恐懼話術移用於食品與生鮮廣告，將受制於 #16 食安法醫療效能與易生誤解紅線，以及 #23、#28 之真實表示與履約義務。

5. **第 25 輪（#34｜選擇過多假說之發表偏誤與 p-curve） vs 第 28 輪（#37｜稀缺訴求與評論量一致性）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#34）**：Journals tend to publish only statistically significant evidence, creating a scientific record that markedly overstates the size of effects. ... We demonstrate that p-curve can arrive at conclusions opposite that of existing tools by reanalyzing the meta-analysis of the "choice overload" literature.
   - **新入庫原句（#37）**：In contrast, when review volume is incongruent with the supply-based scarcity message, the incongruence prompts consumers to process information more carefully and reduces their reliance on review valence.
   - **張力與邊界在哪**：#34 警示「選擇過多」文獻經 p-curve 校正後可能得出相反結論，不可把簡化選品或限量訴求視為絕對定律；#37 進一步指出若限量稀缺宣稱與評論量不一致，會反促消費者仔細審查並降低對評價依賴（同時受 #15 公平法第 21 條真實規範限制）。

6. **第 26 輪（#35｜互惠原則線下重現失敗） vs 第 9 輪（#18｜贈品額度上限）＆ 第 12 輪（#21｜免費試吃試用排除範圍）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#35）**：The reciprocation rate was unexpectedly low (2%), which did not allow for a test of a similarity effect. ... Reciprocation likelihood was negatively correlated with perceived threat/suspicion and e-mail use. It appears that reciprocating a gift from a stranger in offline settings may be less likely than expected.
   - **既有條目原句（#18／#21）**：事業銷售商品或服務附送贈品，其贈品價值上限如下： 一、商品或服務價值在新臺幣一百元以上者，為商品或服務價值之二分之一。 ／ 第三條 下列各款情形不列入前條贈品、贈獎之適用範圍： 一、免費試吃、試用，及其他不以交易為要件之促銷行為。
   - **張力與邊界在哪**：#21 雖允許不以交易為要件之免費試吃試用免受 #18 贈品額度限制，但 #35 實證顯示線下陌生贈禮之互惠回報率僅 2%，且受懷疑與威脅感負向抑制，法規空間並不等同心理回報保證。

7. **第 27 輪（#36｜電商信任統合分析非顯著調節邊界）＆ 第 28 輪（#37） vs 第 0 輪（#3｜UGC）＆ 第 3 輪（#12｜薦證廣告揭露）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#36／#37）**：Perceived Risk plays a substantial moderating role in the relationship between Trust and e-commerce purchasing decisions ... Contrastingly, the roles of Perceived Security and e-WOM do not hold the same moderating effect on the trust-purchasing decision nexus ／ when review volume is incongruent with the supply-based scarcity message, the incongruence prompts consumers to process information more carefully and reduces their reliance on review valence.
   - **既有條目原句（#3／#12／#15）**：is content generated by users of the Internet such as images, videos, audio, text, testimonials, and software. ／ 薦證者與廣告主間具有非一般大眾可合理預期之利益關係者，應於廣告中充分揭露。
   - **張力與邊界在哪**：#36 指出知覺風險才會實質調節信任與購買決策，電子口碑（e-WOM）與知覺安全性並未扮演相同調節角色；#37 顯示稀缺宣稱與評論量矛盾會削弱評論效價依賴；且若用戶見證（#3）存在利益關係卻未依 #12、#15 充分揭露，還會觸犯我國廣告不實與公平法規範。

8. **第 29 輪（#38｜故事結合事實有時反削弱說服） vs 第 6 輪（#15｜公平法第 21 條）、第 14 輪（#23｜消保法第 22 條）＆ 第 19 輪（#28｜限制條件揭示）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#38）**：In contrast to this perspective, the present research suggests that coupling facts with stories can either enhance or undermine persuasion. ... Across three experiments, evidence is found for when it is more effective to embed facts within a story versus to use facts alone.
   - **既有條目原句（#15／#23／#28）**：對於與商品相關而足以影響交易決定之事項，為虛偽不實或引人錯誤之表示或表徵。 ／ 企業經營者應確保廣告內容之真實，其對消費者所負之義務不得低於廣告之內容。 ／ 對於足以影響消費者交易決定之限制條件應充分揭示，避免以不當版面編排及呈現方式，致消費者難以認知限制條件內容
   - **張力與邊界在哪**：#38 證明單純呈現事實有時比把事實嵌入故事更具說服力，打破「萬事皆須講故事」迷思；疊加 #23 與 #28，重要交易資訊與限制條件依法必須清晰可辨，不可被故事敘事稀釋或掩蓋。

9. **第 30 輪（#39｜峰終定律非加總交互作用） vs 第 0 輪（#1｜彩蛋 Easter Egg）、第 0 輪（#9｜情感勞動）＆ 第 15 輪（#24｜消保法第 19 條）** 〔分類：需要補充適用條件〕
   - **新入庫原句（#39）**：Retrospective emotional valence correlated more strongly with the peak-end mean than with the mean of reconstructed page-level ratings ( r = 0.761 vs. r = 0.314; Steiger's Z = 3.03, p = 0.002). ... the effect of optimizing one node was reduced when the other node had already been optimized.
   - **既有條目原句（#1／#9／#24）**：An Easter egg is a message, image, or feature hidden in software ／ Emotional labor is the act of managing one's own emotions and the emotions of others to meet job expectations. ／ 未依前條第一項第三款規定提供消費者解除契約相關資訊者，第一項七日期間自提供之次日起算。
   - **張力與邊界在哪**：#39 顯示峰值與終點兩節點的體驗優化具非加總交互作用（一方已優化時，再優化另一方效果減弱），故同時投入大量情感勞動（#9）或彩蛋驚喜（#1）在雙節點疊加未必線性增益；且交易終點頁仍須確保符合 #24 法定解除權告知義務。

## 2. 互斥掃描
- 經程式掃描所有正則與數值上下限，0 項互斥死鎖現象。
- 人工交叉檢核全庫 39 條：第 21–30 輪皆屬實證研究與方法學邊界檢討，與既有法規及概念條目間為跨領域條件限制或理論反例警示，無邏輯絕對互斥死鎖（**0 項互斥死鎖**）。

## 3. 淘汰清單
- 本周期無過期或劣化待退場規則，全數通過真值檢驗。
- 檢視 `01_事實庫.md` 全庫 39 條（含新入庫 #30–#39）：
  - **#30–#39（第 21–30 輪 PubMed 官方 `efetch` 來源）**：10 條 PMID 各異（`41230884`、`28263645`、`29663131`、`34528887`、`26186117`、`26666577`、`38665587`、`35369118`、`31179845`、`42193656`），皆已納入方法學制限與反面結論且通過 `bionic_knowledge_gate.py check`；惟靠的於覆核時註記 PubMed 網頁拒絕其端抓取、摘句與是否撤稿尚未獨立複核（留待 Opus 複審），先列為待複審觀察項目，未刪條目。
  - **既有清單延續**：第 20 輪報告所列之 `#15` 與 `#22` 第 1 項原句部分重複等事項維持列示備查、未刪條目。
  - **立即淘汰數**：0 項確定過期或失效條目。
