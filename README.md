# 台股每日分析網站

每個台灣交易日 16:30（台北時間），GitHub Actions 會：
1. 取得 [ZhuLinsen/daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis) 並分析台股
2. 推播到 Discord（機器人名稱：台股分析機器人，內容為繁體中文）
3. 將報告存入 `reports/`，產生繁體中文靜態網站並發布到 GitHub Pages

## 設定
- Secrets：`GEMINI_API_KEY`、`DISCORD_WEBHOOK_URL`、`TAVILY_API_KEYS`（選填）
- Variables（選填）：`STOCK_LIST`、`LITELLM_MODEL`
- 手動執行：Actions → 每日台股分析並發布網站 → Run workflow

本網站內容由 AI 自動產生，僅供參考，不構成投資建議。
