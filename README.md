# Magic Clock 智慧桌面時鐘 v1.2
適用目標：iPad mini 2 / iOS 12.5.8 Safari，橫向 4:3。無需越獄、Xcode、npm、伺服器或 API 金鑰。
 
## 先在 Mac 測試
解壓縮後，點兩下 index.html。時鐘、農曆與月曆可離線顯示。天氣需要網路。Safari 若對本機檔案的跨網域連線有限制，部署 HTTPS 後再確認。

## GitHub Pages 發布
1. 登入 https://github.com/new ，建立公開 repository，名稱 magic-clock。
2. 將 index.html、sw.js 與 README.md 上傳至 repository 的根目錄，Commit。
3. 點 Settings → Pages → Build and deployment → Source: Deploy from a branch。
4. Branch 選 main、資料夾 /(root)、Save。
5. 等候 Pages 完成，按 Visit site；一般網址是 https://你的帳號.github.io/magic-clock/。
6. 日後更新檔案直接 Commit；不必重裝 App。若修改 sw.js 的離線快取版本，請同步提高 CACHE 名稱的版本數字。
官方說明：https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## iPad mini 2 使用
1. 先確認 Wi-Fi 與電源，橫放平板。
2. 使用 Safari 開啟 GitHub Pages 的網址，點分享按鈕 → 加入主畫面 → 加入。
3. 由主畫面的 Magic Clock 開啟（避免 Safari 工具列）；控制列與狀態列是否完全隱藏依舊版 iOS 支援而定。
4. 設定 → 螢幕顯示與亮度 → 自動鎖定 → 永不（若無選項，先檢查管理限制/省電設定）。
5. 點右上角「自動」切換日間、夜間、自動（21:00～07:00 自動使用低亮度配色；只改網頁色彩，不會改系統背光）。
6. 點天氣區下方最後更新時間可手動更新天氣。網頁每 15 分鐘更新；失敗使用已取得的資料並標示快取，5 分鐘後重試。
7. 右下排四個實體風格捷徑：YT Music、今日台股（內建台股觀察清單）、今日美股（Yahoo 股市國際指數）、今日頭條（中央社聚焦新聞）。今日台股留在本 App，其餘點擊開啟外部網站；第五顆暫不設定。外部網站的 iOS 12 相容性和播放功能需實機確認。
8. 長時間插電使用建議降低實體螢幕亮度、注意散熱與電池狀況。

## 資料與限制
- 時間固定台北時區 UTC+8，取裝置系統時間；請讓 iPad 自動設定日期與時間。
- 農曆使用開發時預先生成的 2020–2050 月份起始日期資料，不依賴新版瀏覽器的 Intl Chinese Calendar。
- 今日台股內建 12 個自選格，預設加權指數、2330、0050、00631L，可直接在裝置新增或移除上市股票及 ETF（選擇儲存在本機）。資料由證交所公開盤後 API 提供，顯示最近交易日收盤價、漲跌幅與最近最多 20 個交易日實際收盤走勢，不是盤中即時報價。開啟時載入、停留每 15 分鐘更新；網路失敗採用最近成功快取並標示。
- 每日一句內建 90 則原創繁體中文短句，以台北時間每天午夜更換，90 天輪播一次，離線也能使用。
- 月曆自動處理 4、5、6 週月份，今天以橘色標記，週末紅色。
- 天氣來源 Open-Meteo (https://open-meteo.com/)，使用林口區（林口氣象站附近）的經緯度。非中央氣象署測站實測，而是模型估計；降雨機率為當前小時預報，未來五天為每日最大降雨機率（不含今天）。
- HTTPS 部署後，如果裝置支援 Service Worker，會嘗試保存網頁供離線開啟；首次開啟必須連上網路。天氣則採本機最近成功快取。
- 採 ES5 JavaScript、XMLHttpRequest、Flexbox 與無外部依賴，為 iOS 12 設計；仍須在實際 iPad mini 2 測試。
- 網頁不會自行阻止裝置睡眠，也不會控制硬體背光。
