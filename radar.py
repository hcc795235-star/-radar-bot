import requests

# ⚠️ 注意：这里填你刚才拿到的“新机器人”的 Token，确保在一行内！
TOKEN = "8960453574:AAFTFyAqCidx5tO5tjIQ5Gdjzz14hi0_tkQ" 
CHAT_ID = "6293141270"  # 你的 ID 没变

def send_tg(msg):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": msg})

def scan_market():
    try:
        res = requests.get("https://www.okx.com/api/v5/market/tickers?instType=SWAP").json()
        active_coins = []
        for t in res.get("data", []):
            if t.get("instId", "").endswith("USDT-SWAP"):
                try:
                    last_price = float(t.get("last", 0))
                    vol_24h = float(t.get("volCcy24h", 0))
                    # 门槛：24小时成交额 > 1000万 U
                    if last_price * vol_24h > 10000000:
                        active_coins.append(t["instId"])
                except: pass
        
        alerts_sent = 0
        for symbol in active_coins:
            k_res = requests.get(f"https://www.okx.com/api/v5/market/candles?instId={symbol}&bar=5m&limit=20").json()
            if k_res.get("code") != "0" or not k_res.get("data"): continue
                
            candles = [{"high": float(c[2]), "low": float(c[3]), "close": float(c[4]), "open": float(c[1]), "vol": float(c[6])} for c in k_res["data"]]
            curr = candles[0] 
            prev_candles = candles[1:]
            
            avg_vol = sum([c["vol"] for c in prev_candles]) / len(prev_candles)
            price_change = (curr["close"] - curr["open"]) / curr["open"] * 100
            
            body = abs(curr["close"] - curr["open"])
            total_len = curr["high"] - curr["low"]
            if total_len == 0: continue
            
            # 妖币雷达逻辑：爆量3倍 + 涨幅 > 3% + 实体饱满
            if curr["vol"] > avg_vol * 3 and price_change > 3 and body > total_len * 0.6:
                msg = (
                    f"🏆 【妖币雷达】发现异动!\n"
                    f"币种: {symbol}\n"
                    f"涨幅: +{price_change:.2f}%\n"
                    f"成交额爆量: {curr['vol']/avg_vol:.1f} 倍\n"
                    f"当前价格: {curr['close']}"
                )
                send_tg(msg)
                alerts_sent += 1
                if alerts_sent >= 3: break 

    except Exception as e:
        print(f"雷达出错: {e}")

if __name__ == "__main__":
    scan_market()
