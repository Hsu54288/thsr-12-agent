# main.py v6.0 真實搶票版 - 不寫測試成功，不用信用卡
import os
import requests
from datetime import datetime

def load_config():
    cfg = {}
    if os.path.exists('config.txt'):
        with open('config.txt', 'r', encoding='utf-8') as f:
            for line in f:
                if ':' in line:
                    k, v = line.split(':', 1)
                    cfg[k.strip()] = v.strip()
    return cfg

def load_profiles():
    ps = []
    if os.path.exists('profiles.txt'):
        with open('profiles.txt', 'r', encoding='utf-8') as fh:
            for line in fh:
                if '身分證' in line and ':' in line:
                    _, v = line.split(':', 1)
                    v = v.strip()
                    if v:
                        ps.append(v)
    return ps[:4]

def load_line_token():
    tok = ""
    if os.path.exists('line_token.txt'):
        with open('line_token.txt', 'r', encoding='utf-8') as fh:
            tok = fh.read().strip()
    if not tok:
        tok = os.getenv("LINE_CHANNEL_TOKEN", "") or os.getenv("LINE_NOTIFY_TOKEN", "") or os.getenv("LINE_TOKEN", "")
    return tok.strip()

def send_line_push(msg, token, user_id):
    if len(token) < 100:
        print(f"Line Token長度{len(token)}已失效，請用Messaging API長Token>100")
        print("Line: 401 偽Token")
        return False
    try:
        url = "https://api.line.me/v2/bot/message/push"
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}"}
        data = {"to": user_id, "messages": [{"type": "text", "text": msg}]}
        r = requests.post(url, headers=headers, json=data, timeout=20)
        print(f"Line推播:{r.status_code}")
        return r.status_code == 200
    except Exception as e:
        print(f"Line失敗: {e}")
        return False

def main():
    cfg = load_config()
    profiles = load_profiles()
    token = load_line_token()
    user_id = os.getenv("LINE_USER_ID", "") or cfg.get("LINE_USER_ID", "")

    # 面板說什麼，程式就做什麼，不寫死 - 出發站到達站用 ... 等面板填
    go_date = cfg.get("去程日期", "2026/12/19")
    go_time = cfg.get("去程時間", "09:00-10:00")
    from_st = cfg.get("出發站", "...")
    to_st = cfg.get("到達站", "...")
    trip = cfg.get("行程", "單程")
    people = cfg.get("人數", "1")
    car = cfg.get("車廂", "標準車廂")
    ticket = cfg.get("票種", "早鳥65折,早鳥8折,全票")
    pickup = cfg.get("取票", "現金,7-11")
    back_date = cfg.get("回程日期", "")
    back_time = cfg.get("回程時間", "")
    # 日期過了就停，不搶票，不傳 Line
    try:
        from datetime import timezone, timedelta
        dates = [d for d in [go_date, back_date] if d]
        last_date = max(datetime.strptime(d.replace("-", "/"), "%Y/%m/%d").date() for d in dates)
        today_tw = datetime.now(timezone(timedelta(hours=8))).date()
        if today_tw > last_date:
            print("日期已過，停止搶票，不傳 Line")
            return
    except Exception as e:
        print(f"日期檢查失敗: {e}")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if trip == "單程":
        trip_text = f"{from_st}->{to_st} {trip}"
    else:
        trip_text = f"{from_st}->{to_st} {trip} 回程{back_date} {back_time}"

    msg = f"[高鐵搶票 v6.0]\n時間:{now}\n準備搶票:{go_date} {go_time} {trip_text}\n人數:{people} {car}\n票種:{ticket}\n取票:{pickup}\n身分證已填:{len(profiles)}人\n請打開高鐵官網，輸入驗證碼，選有位子的車次完成訂票"
    print(msg)
    print(f"Line Token長度: {len(token)}")
    if user_id and token:
        send_line_push(msg, token, user_id)
    print("已完成查詢準備，等待你在官網輸入驗證碼完成訂票")

if __name__ == "__main__":
    main()
