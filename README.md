# Magic Clock 智慧桌面時鐘 v1.4.12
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
7. 右下排五顆捷徑：廣播（內建網路收音機）、今日台股、今日美股、即時新聞、待辦事項（內建清單）。五顆都留在本 App，新聞原文在外部網站開啟；外部服務可能需要登入並受舊版 iOS 限制。
8. 長時間插電使用建議降低實體螢幕亮度、注意散熱與電池狀況。

## 資料與限制
- 時間固定台北時區 UTC+8，取裝置系統時間；請讓 iPad 自動設定日期與時間。
- 農曆使用開發時預先生成的 2020–2050 月份起始日期資料，不依賴新版瀏覽器的 Intl Chinese Calendar。
- 網路廣播：12 格常用頻道，預設 ICRT、新加坡 YES 933 FM 93.3、亞洲廣播電台 FM 92.7、飛碟聯播網 FM 92.1、中廣流行網 FM 103.3，第六格留空；點已設定電台直接播放，點空格新增，編輯頻道可調整和移除，也可自行輸入獲授權的官方 HTTPS MP3/AAC/HLS 直播網址。原生 HTMLAudioElement，不代理或儲存音訊；回主時鐘仍可播放並停止，不會在重新開啟時自動播放。播放或連線中斷會自動重試（3、8、15、30、最長 60 秒間隔），Wi-Fi 恢復時立即重試，手動停止、切台或系統暫停會取消舊連線重試；若 iOS 阻擋自動播放，會提示重新點擊電台。待機或背景時 iOS 可能暫停計時。公開播放來源：ICRT（Radios.tw 的公開 AAC 串流連結）、YES 933（RadioSingapore 的公開 AAC 串流連結）、亞洲電台、飛碟聯播網與中廣流行網（Radios.tw 公開 AAC 串流連結）、央廣及 SomaFM，串流服務仍須實際 iPad 驗證。
- 今日台股內建 12 個自選格，預設加權指數、2330、0050、00631L、2454、00662、00670L，可直接在裝置新增或移除上市股票及 ETF（選擇儲存在本機）。資料由證交所公開盤後 API 提供，顯示最近交易日收盤價、漲跌幅與最近最多 20 個交易日實際收盤走勢，不是盤中即時報價。開啟時載入、停留每 15 分鐘更新；網路失敗採用最近成功快取並標示。
- 今日美股採用相同 12 格設計，預設美股四大指數，另可從 20 個常見美股/ETF 代號選擇，設定只儲存在裝置。Yahoo Finance 日線收盤資料由 scripts/update_us_market.py 整理為 us-market.json；GitHub Actions 每週一至五 UTC 22:30 嘗試更新。非即時報價，行情來源非官方 API，可能失效或延遲；每格顯示實際交易日，失敗保留快取。
- 即時新聞以 ETtoday 官方即時新聞（https://www.ettoday.net/news/news-list.htm）的主要清單呈現最新 12 則標題、原文連結及發布時間（台北時間），每頁 6 則。scripts/update_latest_news.py 整理成 latest-news.json；GitHub Actions 每 15 分鐘嘗試更新（實際時間會受排程與來源影響）。新聞標題點開原網站，無轉載內文或照片。
- 上述兩個看板從公開 GitHub 原始資料檔取得最新快取，同源部署檔為備援；GitHub Actions 設定、網路與來源網站需正常運作，若排程尚未啟用則需手動更新資料檔。
- 待辦事項可新增、編輯、勾選、取消完成或刪除，並篩選全部、未完成或已完成；最多 250 筆、每筆最多 160 字元。使用 localStorage 存於目前裝置與瀏覽器，不需登入、不傳送內容、不跨裝置同步；清除網站資料後可能遺失。網頁成功快取後可離線使用。
- 每日一句內建 365 則原創繁體中文短句，以台北時間每天午夜更換，365 天輪播一次，離線也能使用。
- 五顆捷徑高度由 93 px 縮至 62 px（約三分之二），捷徑區由 116 px 縮至 77 px；月曆加高至 246 px，自動處理 4、5、6 週月份，今天以橘色標記，週末紅色；五日天氣預報維持 229 px。
- 天氣來源 Open-Meteo (https://open-meteo.com/)，使用林口區（林口氣象站附近）的經緯度。非中央氣象署測站實測，而是模型估計；降雨機率為當前小時預報，未來五天為每日最大降雨機率（不含今天）。
- HTTPS 部署後，如果裝置支援 Service Worker，會嘗試保存網頁供離線開啟；首次開啟必須連上網路。天氣則採本機最近成功快取。
- 採 ES5 JavaScript、XMLHttpRequest、Flexbox 與無外部依賴，為 iOS 12 設計；仍須在實際 iPad mini 2 測試。
- 網頁不會自行阻止裝置睡眠，也不會控制硬體背光。
