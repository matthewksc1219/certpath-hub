# 續學橋 CertPath Hub

**版本 v1.1.0** ｜ 持續進修總樞紐 ｜ 單一檔案 WebApp（PWA）｜ 全站無廣告

整合 Microsoft AZ-802、Cisco CCNA 現有平台，並擴展到更多證書（特別係 AI）：證書目錄、自定學習計劃、翻卡錯題模擬考、AI 學習教練。與「備考通用引擎」合併定位，唔重複造輪。

> 本項目係非官方個人學習工具，與 Microsoft、Cisco、AWS、Google、CompTIA 無隸屬或認可關係，商標屬其擁有人。嚴禁 exam dumps／真題外洩；準備度只作參考，唔保證合格。

## 功能

- **今日**：今日任務卡、連續學習、信心準備度、AZ-802 進行中／CCNA 待啟動狀態卡（一鍵跳現有平台；AZ-802 同 CCNA Pages 2026-12-19 核實均已開通，附倉庫後備；CCNA 待考完 AZ-802 先啟動）
- **證書目錄**：16 張證書（Microsoft／Cisco／AI／AWS／Google／CompTIA），分類搜尋、官方考綱＋官方免費學習連結、難度／時數／費用提示／前置知識；AI-900／AI-102 已退休改用 AI-901／AI-103
- **自定學習計劃**：目標證書／考試日期／每日分鐘／基礎／每週日數，動態配速、里程碑、超前達標落後燈、太趕誠實建議；多證書路線圖
- **通用備考引擎（輕量）**：範本包 JSON 匯入匯出、翻卡間隔重溫 1/3/7/14 日、錯題本、計時模擬考（原創示例題）、信心準備度
- **CertAnvil 兼容**：匯入 schema 1.0／1.1 範本包（模塊／翻卡／五種題型映射，未映射欄位如實列出）、匯出 CertAnvil 格式、12 包範本包庫目錄（數字真數；CertAnvil 網站未公開唔俾假連結，用匯出檔匯入）
- **Anki**：翻卡＋錯題匯出 Anki TSV（牌組／標籤可揀），亦可匯入 Anki TSV
- **每週學習報告**：本機紀錄生成（分鐘／日數／連續／配速／重溫／錯題清除／模考／準備度快照趨勢），可複製或下載 Markdown；28 日學習日曆熱力圖；無數據友善空狀態唔填假數字
- **AI 學習教練**：無 Key 本機規則教練；最多 5 個自帶 Key，免費／本地（Ollama／LM Studio／Jan／GPT4All）優先，付費明示，Key 只存裝置、匯出剔除、送雲端前預覽確認
- **同步**：JSON 匯出匯入備份（剔除 Key）；Google Drive／OneDrive 手動同步＋自備 Client ID 最小權限引導，唔假裝直連
- **雙模式三語**：一般（大字大掣）／進階一鍵切換；繁體（香港，預設）／簡體／英文即時切換
- **不同人士**：成年人／青少年／長者／SEN 易讀／小朋友（家長陪同，隱藏 Key）；大字三檔、高對比、減少動畫、低刺激、朗讀、深色跟系統
- **PWA**：加入主畫面；首次開啟需要網絡，唔係 100% 離線

## 點開／點用

- 本機：瀏覽器開 `index.html`，或任何靜態伺服器託管根目錄。
- GitHub Pages：https://matthewksc1219.github.io/certpath-hub/ （部署後實測為準）
- 進度存瀏覽器 `localStorage`，跨裝置用 JSON 備份或自己 Drive／OneDrive 同步。

## 開發／驗證

```bash
python3 scripts/automate.py
```

一鍵流水線：測試 → 三語檢查 → 密鑰掃描 → 打包 zip → SHA-256 → manifest → 合併報告（輸出 `dist/`，唔入倉庫）。

---

## 简体中文

续学桥 CertPath Hub：持续进修总枢纽，整合 AZ-802／CCNA 平台，扩展 AI 等更多证书。证书目录、自定学习计划动态配速、翻卡错题模拟考、AI 教练（最多 5 个自带 Key，免费／本地优先，Key 只存装置）、双模式三语、PWA、全站无广告。严禁 exam dumps；准备度只作参考，不保证合格。进度存 localStorage，备份剔除 Key。

## English

CertPath Hub is a lifelong-learning hub integrating the existing AZ-802 and CCNA platforms and extending to more certificates, especially AI: a 16-certificate catalog with verified official links, custom study plans with dynamic pacing and milestones, spaced flashcards, mistake book, timed mock exams with original sample questions, and an AI coach (on-device rules without a key; up to 5 bring-your-own keys, free/local first, keys never leave your device and are excluded from backups). Simple/advanced modes, Traditional Chinese / Simplified Chinese / English, senior/SEN/child modes, PWA, no ads anywhere. No exam dumps; readiness is reference only, no pass guarantee.

## 授權

MIT License 開源，冇廣告版、免費、任何人都可以用。見 [LICENSE](LICENSE)。
