# A股数据获取 - 腾讯财经API
import urllib.request, urllib.error, json, pandas as pd
from datetime import datetime
from ..config import DATA_DIR
from ..utils.helpers import log

API = "https://web.ifzq.gtimg.cn/appstock/app/fqkline/get"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

def _get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        r = urllib.request.urlopen(req, timeout=15)
    except urllib.error.HTTPError as e:
        if e.code in (301,302,303,307,308):
            loc = e.headers.get("Location","")
            req = urllib.request.Request(loc, headers={"User-Agent": UA})
            r = urllib.request.urlopen(req, timeout=15)
        else:
            raise
    raw = r.read().decode("utf-8")
    if raw.strip().startswith("<"):
        raise ConnectionError("API返回HTML而非JSON")
    return json.loads(raw)

def _parse_klines(data, symbol):
    d = data.get("data")
    if isinstance(d, dict):
        info = d.get(symbol, {})
        return info.get("qfqday") or info.get("day") or info.get("hfqday") or []
    if isinstance(d, list):
        for item in d:
            if isinstance(item, dict) and symbol in item:
                info = item[symbol]
                return info.get("qfqday") or info.get("day") or info.get("hfqday") or []
    return []

class DataFetcher:
    @staticmethod
    def stock_daily(code, start="20230101", end=None, adjust="qfq"):
        if end is None:
            end = datetime.now().strftime("%Y%m%d")
        code = code.zfill(6)
        market = "sh" if code.startswith(("6","9")) else "sz"
        symbol = f"{market}{code}"
        try:
            days = max((datetime.strptime(end,"%Y%m%d") - datetime.strptime(start,"%Y%m%d")).days + 200, 640)
        except:
            days = 640
        url = f"{API}?param={symbol},day,{start[:4]}-{start[4:6]}-{start[6:]},,{days},{adjust}"
        log(f"获取 {code} 数据...")
        data = _get_json(url)
        if data.get("code") != 0:
            raise ValueError("API错误: " + str(data.get("msg","")))
        klines = _parse_klines(data, symbol)
        if not klines:
            raise ValueError(f"{code} 无K线数据")
        rows = []
        for row in klines:
            if isinstance(row, dict) or len(row) < 6:
                continue
            ds = row[0]
            if ds.replace("-","") < start or ds.replace("-","") > end:
                continue
            rows.append({"date": ds, "open": float(row[1]), "close": float(row[2]),
                         "high": float(row[3]), "low": float(row[4]), "volume": float(row[5]) * 100})
        if not rows:
            raise ValueError(f"日期范围 {start}-{end} 内无数据")
        df = pd.DataFrame(rows)
        df["date"] = pd.to_datetime(df["date"])
        df["amount"] = df["close"] * df["volume"]
        df = df.sort_values("date").reset_index(drop=True)
        log(f"  获取 {code}: {len(df)} 条, {df.close.iloc[0]:.2f} ~ {df.close.iloc[-1]:.2f}")
        return df

    @staticmethod
    def stock_list():
        cache = DATA_DIR / "stock_list.parquet"
        if cache.exists():
            return pd.read_parquet(cache)
        try:
            data = _get_json("http://ifzq.gtimg.cn/appstock/app/stockinfo/list?t=all&p=1&ps=5000")
            items = data.get("data", {}).get("list", [])
            df = pd.DataFrame([{"code": i.get("code",""), "name": i.get("name",""), "price": float(i.get("price",0))} for i in items])
            df.to_parquet(cache)
            return df
        except:
            return pd.DataFrame(columns=["code","name","price"])

    @staticmethod
    def index_daily(code="000300", start="20230101", end=None):
        code = code.zfill(6)
        market = "sh" if code.startswith(("0","6","9")) else "sz"
        symbol = f"{market}{code}"
        try:
            data = _get_json(f"{API}?param={symbol},day,,,,640,qfq")
            klines = _parse_klines(data, symbol)
            rows = [{"date": r[0], "open": float(r[1]), "close": float(r[2]),
                     "high": float(r[3]), "low": float(r[4]), "volume": float(r[5])*100} for r in klines if len(r)>=6]
            df = pd.DataFrame(rows)
            df["date"] = pd.to_datetime(df["date"])
            return df.sort_values("date").reset_index(drop=True)
        except:
            return pd.DataFrame()

    @staticmethod
    def stock_minute(code):
        """获取最近交易日分时数据（5分钟线）"""
        code = code.zfill(6)
        market = "sh" if code.startswith(("6","9")) else "sz"
        symbol = f"{market}{code}"
        url = f"https://ifzq.gtimg.cn/appstock/app/kline/mkline?param={symbol},m5,,320"
        log(f"获取 {code} 分时数据...")
        try:
            data = _get_json(url)
            stock_data = data.get("data", {}).get(symbol, {})
            klines = stock_data.get("m5") or stock_data.get("m1") or []
            if not klines:
                raise ValueError(f"{code} 无分时数据")
            rows = []
            for row in klines:
                if isinstance(row, dict) or len(row) < 3:
                    continue
                # m5 format: [timestamp, open, close, high, low, volume, ?, amount]
                ts = row[0]
                price = float(row[2])  # close price
                vol = float(row[5]) * 100 if len(row) > 5 else 0
                # Parse timestamp: 202605221100 -> 2026-05-22 11:00
                try:
                    dt = datetime.strptime(ts, "%Y%m%d%H%M")
                except:
                    dt = ts
                rows.append({"time": dt, "price": price, "volume": vol})
            df = pd.DataFrame(rows)
            if not df.empty:
                df["price"] = pd.to_numeric(df["price"], errors="coerce")
                df["volume"] = pd.to_numeric(df["volume"], errors="coerce")
                # Filter to latest trading day only
                if "time" in df.columns and len(df) > 0:
                    latest_date = pd.to_datetime(df["time"]).dt.date.max()
                    df = df[pd.to_datetime(df["time"]).dt.date == latest_date]
                # 均线
                if len(df) > 0:
                    df["avg_price"] = (df["price"] * df["volume"]).cumsum() / df["volume"].cumsum().replace(0, 1)
            log(f"  分时: {len(df)} 条")
            return df
        except Exception as e:
            log(f"  分时获取失败: {e}")
            return pd.DataFrame()

    @staticmethod
    def stock_realtime(code):
        """获取实时行情快照"""
        code = code.zfill(6)
        market = "sh" if code.startswith(("6","9")) else "sz"
        symbol = f"{market}{code}"
        url = f"http://qt.gtimg.cn/q={symbol}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            r = urllib.request.urlopen(req, timeout=10)
            raw = r.read().decode("gbk")
            # 格式: v_sz002530="1~002530~名称~现价~..."
            for line in raw.split("\n"):
                if "~" in line:
                    parts = line.split("~")
                    if len(parts) >= 30:
                        return {
                            "name": parts[1],
                            "code": parts[2],
                            "price": float(parts[3]) if parts[3] else 0,
                            "prev_close": float(parts[4]) if parts[4] else 0,
                            "open": float(parts[5]) if parts[5] else 0,
                            "volume": float(parts[6]) if parts[6] else 0,
                            "high": float(parts[33]) if len(parts) > 33 and parts[33] else 0,
                            "low": float(parts[34]) if len(parts) > 34 and parts[34] else 0,
                            "change_pct": float(parts[32]) if len(parts) > 32 and parts[32] else 0,
                        }
        except Exception as e:
            log(f"  实时行情获取失败: {e}")
        return {}