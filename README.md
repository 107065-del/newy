# 股市新手村・每日同步版

## 在自己電腦上玩（Windows）
1. 安裝 Python（python.org，安裝時勾選 Add to PATH）。
2. 先把壓縮檔「全部解壓縮」，再點兩下 `start.bat`。第一次會花約 2 分鐘下載歷史資料。
3. 瀏覽器會打開 http://localhost:8000 。玩的時候黑色視窗不要關。

## 架設步驟（免費，用 GitHub）
1. 註冊 GitHub，建立一個新的 **Public** repository。
2. 把這個資料夾裡的全部內容上傳到 `main` 分支（包含 `.github` 資料夾）。
   網頁上傳看不到 `.github` 時：按 Add file → Create new file，檔名輸入 `.github/workflows/sync.yml`，貼上內容。
3. Settings → Pages → Source 選 **GitHub Actions**。
4. Actions → 每日同步台股 → Run workflow，第一次可勾選「補最近 3 個月歷史」。
5. 完成後，網址是 `https://你的帳號.github.io/專案名稱/`。
6. 手機開啟網址 → 分享 → 加入主畫面，就會像 App 一樣。

## 要改追蹤的股票
編輯 `watchlist.json`（僅支援上市股票與 ETF，不含上櫃）。

## 資料來源
臺灣證券交易所 OpenAPI（政府資料開放授權）。

## 限制
- 每天收盤後更新，不是盤中即時行情。
- 委託以下一個交易日的價格成交，電腦時間以台北時間判斷。
- 真實台股模式沒有模擬配息與除權。
- 玩家紀錄只存在自己的瀏覽器。
- 上架或收費前，請確認證交所開放資料授權條款（需標示資料來源）。
