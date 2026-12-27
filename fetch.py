"""每天抓證交所公開資料，寫入 site/data/market.json。只用 Python 內建模組。
  python fetch.py             抓最新一個交易日
  python fetch.py --backfill  另外補最近 3 個月日 K（來源是證交所網站查詢介面，非 OpenAPI，使用前請確認其條款）
"""
import json, sys, time, datetime, pathlib, urllib.request

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "site" / "data" / "market.json"
API = "https://openapi.twse.com.tw/v1/"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "stock-village/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def roc(s):
    """民國日期 1151225 或 115/12/25 -> 2026-12-25"""
    s = str(s).replace("/", "").strip()
    return f"{int(s[:-4]) + 1911}-{s[-4:-2]}-{s[-2:]}"

def num(s):
    try:
        return float(str(s).replace(",", ""))
    except ValueError:
        return None

def bar(date, o, h, l, c, shares):
    v = [num(x) for x in (o, h, l, c)]
    if any(x is None or x <= 0 for x in v):
        return None  # 當天沒有成交
    return dict(d=date, o=v[0], h=v[1], l=v[2], c=v[3], v=round((num(shares) or 0) / 1000))

def put(stock, b):
    if b:
        stock["bars"] = sorted([x for x in stock["bars"] if x["d"] != b["d"]] + [b], key=lambda x: x["d"])[-90:]

def main():
    codes = json.loads((ROOT / "watchlist.json").read_text(encoding="utf-8"))
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"stocks": [], "news": []}
    have = {s["code"]: s for s in old["stocks"]}
    stocks = {c: have.get(c, {"code": c, "name": c, "bars": []}) for c in codes}

    if "--backfill" in sys.argv:
        first = datetime.date.today().replace(day=1)
        for _ in range(3):
            for c in codes:
                j = get(f"https://www.twse.com.tw/exchangeReport/STOCK_DAY?response=json&date={first:%Y%m%d}&stockNo={c}")
                for r in j.get("data", []):
                    put(stocks[c], bar(roc(r[0]), r[3], r[4], r[5], r[6], r[1]))
                time.sleep(4)  # 放慢，避免被擋
            first = (first - datetime.timedelta(days=1)).replace(day=1)

    rows = get(API + "exchangeReport/STOCK_DAY_ALL")
    found = 0
    for r in rows:
        s = stocks.get(r.get("Code"))
        if s:
            s["name"] = r["Name"]
            put(s, bar(roc(r["Date"]), r["OpeningPrice"], r["HighestPrice"], r["LowestPrice"], r["ClosingPrice"], r["TradeVolume"]))
            found += 1
    if not found:
        sys.exit("抓不到任何指定股票，資料格式可能改了，保留舊檔。")

    news = old.get("news", [])
    for name, path in (("重大訊息", "opendata/t187ap04_L"), ("證交所新聞", "news/newsList")):
        try:
            for r in get(API + path):
                r = {k.strip(): v for k, v in r.items()}
                if name == "重大訊息":
                    if r.get("公司代號") not in stocks:
                        continue
                    item = dict(d=roc(r["發言日期"]), tag=name, t=f"{r['公司名稱']}：{r['主旨']}", url="https://mops.twse.com.tw/")
                else:
                    item = dict(d=roc(r["Date"]), tag=name, t=r["Title"], url=r.get("Url", ""))
                if not any(n["t"] == item["t"] for n in news):
                    news.append(item)
        except Exception as e:  # 新聞抓不到不影響行情
            print(f"{name} 略過：{e}")

    news = sorted(news, key=lambda n: n["d"], reverse=True)[:60]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    result = {"stocks": [s for s in stocks.values() if s["bars"]], "news": news}
    OUT.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"完成：{len(result['stocks'])} 檔股票，{len(news)} 則消息")

if __name__ == "__main__":
    main()
