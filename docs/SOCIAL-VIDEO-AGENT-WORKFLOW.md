# 社群影音 Agent 整合工作流：工具路由、原生交接與品質治理

> 2026-12-05｜狀態：**RESEARCH / routing prototype**。本 PR 整合可執行的離線路由工具、來源台帳與專案技能；沒有安裝或運行上游剪輯引擎，也沒有製作或發布影片。
>
> 研究背景：[PR #19](https://github.com/waydefu/YT-video/pull/19)（可獨立審查；本 PR 不依賴其合併）。本文件與現行 [G0–G5](QUALITY-GATED-WORKFLOW.md)、[AGENTS.md](../AGENTS.md) 相容。既有片頭、簡報與任何個案原始規格保持不變。

## 1. 使用入口

- [social-video-production](../.agents/skills/social-video-production/SKILL.md)：專案內可由 Agent 讀取的入口技能。Codex 可顯式呼叫 $social-video-production，其他 Agent 若不自動發現本 repo 技能，直接指示讀取該檔；不宣稱已安裝到使用者 Hermes／Claude／Codex 全域技能。
- [social_video_route.py](../scripts/social_video_route.py)：標準庫 Python 路由器，只讀本 repo 的 [JSON 來源台帳](../config/social-video-toolchain.json)，輸出候選與阻擋，不讀影片、不裝軟體、不發網路請求。
- [test_social_video_route.py](../tests/test_social_video_route.py)：離線測試。全數通過只證明路由契約、候選與來源結構正確，不代表上游實際可用。

先選精確交付目標，勿因選錯工具暗中更換媒介。路由不接受 Canva、PPTX、Blender 等既有媒介目標，應走原有各自專業技能。

```sh
# 僅研究：不需要選擇剪輯器或渲染引擎。
python3 scripts/social_video_route.py --task reference --target plan

# 訪談粗剪：以 Resolve 免費版手動匯入 XML 為候選。
python3 scripts/social_video_route.py --task edit --target timeline-xml --editor resolve-free --data-class sensitive

# 完整採訪＋動態合成：只規劃 Resolve Studio 原生工程與 HyperFrames 中介圖層。
python3 scripts/social_video_route.py --task full --target resolve-native --editor resolve-studio --engine hyperframes --data-class sensitive

# 品牌資訊卡：可編輯程式碼工程；數字原值固定，不插值。
python3 scripts/social_video_route.py --task data --target code-project --engine hyperframes

python3 -m unittest discover -s tests -p 'test_social_video_route.py' -v
```

參數 task 可選 reference / edit / broll / data / motion / qa / full；target 可選 plan / resolve-native / timeline-xml / code-project / mp4；editor 可選 none / resolve-free / resolve-studio / premiere；engine 可選 none / hyperframes / remotion。預設 contract=unresolved、data-class=unknown，保守阻擋。只有真實核准的契約才可填 approved；即使填 approved，輸出仍是 PLAN_ONLY，execution_allowed 和 remote_processing_allowed 永遠為 false。阻擋是規劃結果；程序成功結束不等同 G0、G1、安裝或製片 PASS。

## 2. 路由與工具分工

| 路徑 | 使用 | 交付與限制 |
| --- | --- | --- |
| 研究／對照 | Hermes Profile 方法、Video Editing Skills | 參考片分析、風格與 provenance；不建立／切換現役 Profile，不下載無授權影片 |
| 原聲粗剪／可編輯 XML | Video Timeline Copilot | 逐字稿、EDL、字幕；Resolve 用 FCPXML，Premiere 用 cuts-only FCP7 XML；先試匯入，不保證完整效果或相容所有版本 |
| 原生 NLE 工程 | Resolve Edit Kit | Resolve Studio 21.1+ 的本地 API 候選；不能拿免費版或 MP4 偷換原生工程 |
| 程式化動態 | HyperFrames；Remotion 待授權查核 | 可編輯碼與逐幀動態；合成回剪輯器時只承諾中介渲染，不冒充 NLE 原生可編輯特效 |
| 美術決策 | LottieFiles、Motion Skills、Motion Video Production、GSAP | timing/easing/choreography、視覺語言、gate 參考；不可硬套 UI 時間或固定節拍 |
| 真人補畫與資料卡 | Talking Head B-roll、Data Animation | 只用原片和資料真值；依語意與授權選圖；圖卡逐項漸亮可候選，不插值數字，不以圖形暗示療效 |
| 驗收 | Video Editing Skills、repo G3 | 技術資料、剪接、聲音、圖層、mobile；必須原生播放與人眼／耳朵實查 |

上游候選 12 個均固定到核對日的完整 commit SHA，README 與可取得 LICENSE 同版本 blob SHA 在台帳中；這是來源快照，不是 runtime lock 或安全稽核。台帳中的 kind=reference 表示從其概念研究，不應當作自動執行入口。adapter／engine 仍是候選。所有安裝狀態 NOT_INSTALLED 表示本 PR 沒有安裝，並非偵測使用者設備。工具適用性依當次 G0、OS/CPU 架構、現有版本、權利及 G2 實測；不得從一般 Linux 支援推論 Android PRoot 或 ARM 可用。

## 3. 上游選擇及擴展規範

1. 只選單一主要剪輯器和必要的動態引擎；若已有足夠原生工具，不增加渲染框架。若輸出需要特定 native project，拒絕降級成合成影片。
2. 取得獨立授權後，逐一審看選定 SHA 的技能、腳本、依賴、安裝器、遠端連線、傳輸、寫入、工具權限和可逆性；不使用 latest、無版本的 CLI 自動升級或整包下載。引用連結不等同安裝指令。
3. 在隔離本地工作區記錄：provider SHA、實際軟體版本、鎖檔／雜湊、各依賴及商用授權、安裝日期、可選雲端功能關閉狀態、OS/CPU/GPU、探測輸出與是否能原生播放。先以合成非醫療資料測最小匯入／合成／輸出。失敗停在 BLOCKED，禁止自動切換引擎、付費、上傳或修改現役 Profile。
4. 根 LICENSE 不覆蓋套件、字型、示範素材、第三方模型及服務。11 個候選的根 LICENSE 已讀（MIT／Apache-2.0）；Remotion Skills 所查 revision 的 LICENSE 路徑未取得，狀態 UNVERIFIED，只參考，其實際引擎、服務與商業使用另核對 [官方條款](https://www.remotion.dev/docs/terms)。不複製任何第三方技能原文、程式、樣例媒體或素材入庫。
5. 明確禁止未授權雲端語音辨識、TTS、聲音複製、AI 外貌生成、素材下載、發佈、外部 MCP 啟用；對於私有資料，只在獲准的存取管控區工作，不將任何可識別資料或私有 URL 混入公有 repo 或 CI。若有合理醫療廣告目的，使用者／內容審核人與合規責任人另行驗收，患者同意、素材權利與合法刊播彼此不是替代關係。

## 4. 階段與工作產物（實際執行時使用）

| Gate | Agent 應完成／核准節點 | 失敗如何處理 |
| --- | --- | --- |
| G0 | 交付契約：native vs XML vs code vs MP4、版位規格、基準風格、敘事、必留與禁用、決策者、素材作用域、待決欄位 | 不替使用者補定時長、照片運動或順序；規格未核准可研究，不進正式製作 |
| G1 | 私有素材台帳、原片 metadata／代理映射、權利、逐字稿校對、selects/stringout、beat map、原聲剪輯、visual direction、資料證據台帳；選擇工具的實際 runtime 與權利審查 | 缺來源、語意、品牌、原片或權利標 BLOCKED；不以生成圖補真實事件 |
| G2 | 先做短小且最難的連續段落：合成工具檢驗、可追溯剪接、動作保護、數據卡、音畫同步、原生匯入／匯出往返；分鏡、styleframe、animatic | 試片只標 SPIKE/PREVIEW；不拿靜態幀替代實播 |
| G3 | A 檔案與結構；B 實際畫面／字幕／遮擋；C 原生實播；D 桌機/手機、安全區、靜音／有聲；E 原意、事實、素材權利、內容與合規 | FAIL 則重新剪或修視覺方向，BLOCKED/NOT RUN 不升級；逐條紀錄證據 |
| G4 | 已通過關鍵樣片後按批次完成剪輯、圖層合成、原始人聲混音、字幕、調色、母帶與可編輯源；每次修改重跑相關測試 | 不覆寫原始檔與正被審查的 timeline；比較 revision |
| G5 | 源工程、參考預覽、合法來源記錄、可編輯字幕/音軌、版本與測試報告；使用者與必要審核責任人批准 | PR/CI 綠不代表作品完成；不得自動合併、發布、投放或授權 |

## 5. 最小共用工作資料契約（不指定私人檔案路徑）

| 產物 | 最小欄位／關係 |
| --- | --- |
| contract | id/revision，媒介/版位、畫幅、幀率、長度、受眾、主旨、必留、禁用、未決、privacy、人工核准 |
| asset inventory | asset id、來源 reference、雜湊、available range、rate、旋轉／色彩、license/consent、是否允許處理；保留只讀原始檔 |
| selects / paper edit | beat id、資產與原片 in/out、timeline in/out、語意功能、原片上下文、候補、需核准內容、動作保護區 |
| storyboard / shot cards | 畫面主焦點、說話錨點、遮裁保護、字幕區、圖層與動態限制、entry/hold/exit、source id、否決條件 |
| data ledger | 原始圖識別、欄名、原值字串、單位、位置、核對人／revision；未知留空，不計算補值、不推論因果 |
| edit / native handoff | sequence revision、timebase、range start-inclusive/end-exclusive、clip source-to-timeline map、handles、audio source、原生工程及參考渲染 |
| review record | gate / A–E 層、精確 revision、frame/time range、預期、實際、環境、證據、severity、fix、複驗、審核狀態 |

原片時間與成片時間是兩個時基，須分開映射；字幕與音訊跟隨同一序列 revision，轉場應檢查前後有效餘量。對 VFR/變速／不同幀率先建立映射。修剪前保護完整有價值動作；每個素材切換至少有敘事、資訊或合理遮剪用途。保留真實人聲和語意，不從個別感受或前後運動記錄推論療效。資料卡保持數字／單位，動作僅引導閱讀；不硬套固定照片秒數、Ken Burns 或補圖頻率。本 repo 不儲存真實個案工作資料。

## 6. 最小落地計畫（尚未執行）

| 優先 | Spike（合成、非敏感 fixture） | PASS 所需證據 |
| --- | --- | --- |
| P0 | 確認目標工具、合法來源及版本，準備合成影音／繁中測試文本 | 本機能力探測與權利，無未授權外傳 |
| P1 | 編輯短對話：兩段剪輯、前後動作保護、一次遮剪 | EDL source mapping、原始人聲、真實目標 NLE 匯入並連續播放 |
| P1 | 四列假資料比較，穩定原值與逐列提示，合成回時間軸 | 原資料一致、無字形缺失／中間錯值、視覺/音訊/手機播放 |
| P2 | 一段完整音軌、字幕、參考輸出與工程回讀 | 原生源可再開啟、同步、裝置、格式與實聽 |
| P3 | 使用者確認最難段落後才建立正式個案製作契約及版本 | G2/G3 A–E 皆有實際證據；未批不投放 |

源工具測試與真正患者素材兩者分離；實驗不可在公開倉庫或 CI 包含真實患者資訊。本 PR 僅包含規劃器、測試、源台帳及 repo 入口。未實作 media adapters、未下載外部程式、未做實際剪輯、動畫、原生播放、裝置或法律審核。無法宣稱任何畫面達到專業水準。

## 7. Agent 呼叫示例（可先規劃，非安裝授權）

「使用 social-video-production。先閱讀本 repo 的 G0–G5 與整合 playbook，保留現有的個案批准規則；讀取路由器輸出，確認我選定的 native project、素材和權限，只提交 source-to-timeline paper edit、styleframe/animatic 計畫及 G2 驗收清單。先不正式剪片、不安裝外部工具、不上傳素材，也不要改原始文件。」

後續另獲准才做私有合成 Spike；每次上游版本切換應開獨立 PR，更新來源台帳、審查相容性與權利、重跑離線測試和合成實測。PR #19 仍是研究資料，這份整合文件提供獨立操作入口。
