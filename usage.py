#!/usr/bin/env python3
import base64
import calendar
import json
import os
import secrets
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

D = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(D, "data")
CONF = os.path.join(D, "config.json")
OUT = os.path.join(DATA, "usage.json")
CX = os.path.join(DATA, "codex_auth.json")
CL = os.path.join(DATA, "claude_credentials.json")
BILL = os.path.join(DATA, "billing_cache.json")

CX_USAGE = "https://chatgpt.com/backend-api/wham/usage"
CX_SUB = "https://chatgpt.com/backend-api/subscriptions?account_id={}"
CX_TOKEN = "https://auth.openai.com/oauth/token"
CX_ID = "app_EMoamEEZ73f0CkXaXp7hrann"
CL_USAGE = "https://api.anthropic.com/api/oauth/usage"
CL_PROFILE = "https://api.anthropic.com/api/oauth/profile"
CL_TOKEN = ["https://platform.claude.com/v1/oauth/token", "https://console.anthropic.com/v1/oauth/token"]
CL_ID = "9d1c250a-e61b-44d9-88ed-5944d1962f5e"
UTC = timezone.utc


class Err(Exception):
    pass


class AuthErr(Err):
    pass


def rj(p, d=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return d


def wj(p, o, priv=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    t = p + ".tmp"
    with open(t, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=2)
    if priv:
        os.chmod(t, 0o600)
    os.replace(t, p)


def conf():
    c = {"tz_offset_hours": 9, "port": 8787, "secret": None}
    c.update(rj(CONF, {}) or {})
    return c


def q(s):
    return str(s).replace("\\", "\\\\").replace('"', '\\"')


def http(m, url, h=None, body=None):
    cfg = [f'url = "{q(url)}"', f'request = "{m}"', "silent", "show-error", "compressed", "max-time = 25",
           'write-out = "\\n%{http_code}"', 'header = "Accept: application/json"']
    cfg += [f'header = "{q(k)}: {q(v)}"' for k, v in (h or {}).items()]
    if body is not None:
        cfg += ['header = "Content-Type: application/json"', f'data-raw = "{q(json.dumps(body))}"']
    try:
        r = subprocess.run(["curl", "-K", "-"], input="\n".join(cfg) + "\n",
                           capture_output=True, text=True, encoding="utf-8", timeout=40)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Err(f"curl エラー: {e}")
    if r.returncode:
        raise Err(f"通信エラー: {r.stderr.strip()[:200]}")
    txt, _, code = r.stdout.rpartition("\n")
    try:
        d = json.loads(txt) if txt.strip() else None
    except ValueError:
        d = None
    return int(code) if code.strip().isdigit() else 0, d, " ".join(txt.split())


def jwt(t):
    try:
        p = t.split(".")[1]
        return json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4)))
    except Exception:
        return {}


def iso(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None
    except (AttributeError, ValueError):
        return None


def tz(c):
    return timezone(timedelta(hours=float(c["tz_offset_hours"])))


def rtext(dt, c):
    if not dt:
        return None
    l, n = dt.astimezone(tz(c)), datetime.now(tz(c))
    d, hm = (l.date() - n.date()).days, f"{l:%H:%M}"
    return f"今日 {hm}" if d == 0 else f"明日 {hm}" if d == 1 else f"{l:%m/%d} {hm}"


def win(key, label, used, dt, c):
    used = max(0, min(100, round(float(used or 0))))
    return {"key": key, "label": label, "left_pct": 100 - used,
            "resets_at": dt.isoformat() if dt else None, "reset_text": rtext(dt, c)}


def wlabel(s):
    if s == 18000:
        return "5時間"
    if s == 604800:
        return "週間"
    return f"{s // 86400}日" if s and s % 86400 == 0 else f"{round((s or 0) / 3600)}時間"


def monthly(start, c):
    s, n = start.astimezone(tz(c)), datetime.now(tz(c))
    y, m = n.year, n.month
    for _ in range(3):
        d = s.replace(year=y, month=m, day=min(s.day, calendar.monthrange(y, m)[1]))
        if d > n:
            return d
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def renewal(b, c):
    if not b:
        return {}
    est = False
    if b.get("ends_at"):
        dt, lab = iso(b["ends_at"]), "終了"
    elif b.get("renews_at"):
        dt, lab = iso(b["renews_at"]), "次回請求"
        if dt and dt < datetime.now(UTC):
            dt, est = monthly(dt, c), True
    elif b.get("sub_start"):
        s = iso(b["sub_start"])
        dt, lab, est = (monthly(s, c) if s else None), "次回請求", True
    else:
        return {}
    if not dt:
        return {}
    return {"renewal_label": lab, "renewal_text": f"{dt.astimezone(tz(c)):%m-%d}", "renewal_estimated": est}


def billing(name, fetch):
    cache = rj(BILL, {}) or {}
    old = cache.get(name)
    if old and time.time() - old.get("ts", 0) < 6 * 3600:
        return old
    try:
        new = fetch()
    except Err:
        new = None
    if not new:
        return old
    cache[name] = dict(new, ts=time.time())
    wj(BILL, cache)
    return cache[name]


def cx_h(a):
    t = a["tokens"]
    h = {"Authorization": f"Bearer {t['access_token']}", "User-Agent": "codex_cli_rs"}
    if t.get("account_id"):
        h["ChatGPT-Account-Id"] = t["account_id"]
    return h


def cx_refresh(a):
    code, d, txt = http("POST", CX_TOKEN, body={
        "client_id": CX_ID, "grant_type": "refresh_token",
        "refresh_token": a["tokens"]["refresh_token"], "scope": "openid profile email"})
    if code != 200 or not d or not d.get("access_token"):
        raise (AuthErr if code in (400, 401) else Err)(f"codex 更新失敗: HTTP {code} {txt[:150]}")
    for k in ("access_token", "refresh_token", "id_token"):
        if d.get(k):
            a["tokens"][k] = d[k]
    a["last_refresh"] = datetime.now(UTC).isoformat()
    wj(CX, a, True)


def cx_bill(a):
    code, d, _ = http("GET", CX_SUB.format(a["tokens"].get("account_id", "")), cx_h(a))
    if code == 200 and isinstance(d, dict):
        e = d.get("entitlement") or {}
        end = e.get("cancels_at") or (e.get("expires_at") if d.get("will_renew") is False else None)
        return {"renews_at": None if end else e.get("renews_at"), "ends_at": end}
    auth = jwt(a["tokens"].get("id_token", "")).get("https://api.openai.com/auth") or {}
    u = auth.get("chatgpt_subscription_active_until")
    return {"renews_at": u, "ends_at": None} if u else None


def codex(c):
    a = rj(CX)
    if not a:
        return None
    if jwt(a["tokens"]["access_token"]).get("exp", 0) - time.time() < 2 * 86400:
        cx_refresh(a)
    code, d, txt = http("GET", CX_USAGE, cx_h(a))
    if code == 401:
        cx_refresh(a)
        code, d, txt = http("GET", CX_USAGE, cx_h(a))
    if code != 200 or not isinstance(d, dict):
        raise (AuthErr if code == 401 else Err)(f"HTTP {code} {txt[:150]}")
    ws = []
    for k in ("primary_window", "secondary_window"):
        w = (d.get("rate_limit") or {}).get(k)
        if isinstance(w, dict) and w.get("used_percent") is not None:
            dt = datetime.fromtimestamp(w["reset_at"], UTC) if w.get("reset_at") else None
            ws.append(win(k, wlabel(w.get("limit_window_seconds")), w["used_percent"], dt, c))
    return {**renewal(billing("codex", lambda: cx_bill(a)), c), "windows": ws}


def cl_h(cr):
    return {"Authorization": f"Bearer {cr['claudeAiOauth']['accessToken']}",
            "anthropic-beta": "oauth-2025-04-20", "User-Agent": "claude-code"}


def cl_refresh(cr):
    wait = cr.get("_aiu_refresh_after", 0) - time.time()
    if wait > 0:
        raise Err(f"更新一時停止（あと{int(wait // 60)}分）")
    o, last = cr["claudeAiOauth"], ""
    for url in CL_TOKEN:
        code, d, txt = http("POST", url, {"User-Agent": "claude-cli/2.1.0 (external, cli)"}, {
            "grant_type": "refresh_token", "refresh_token": o["refreshToken"], "client_id": CL_ID})
        if code == 200 and d and d.get("access_token"):
            o["accessToken"] = d["access_token"]
            o["refreshToken"] = d.get("refresh_token") or o["refreshToken"]
            o["expiresAt"] = int((time.time() + int(d.get("expires_in", 3600))) * 1000)
            cr.pop("_aiu_refresh_after", None)
            wj(CL, cr, True)
            return
        last = f"HTTP {code} {txt[:150]}"
        if code in (400, 401):
            raise AuthErr(f"claude 更新失敗: {last}")
        if code == 429:
            break
    cr["_aiu_refresh_after"] = time.time() + 1800
    wj(CL, cr, True)
    raise Err(f"claude 更新失敗: {last}")


def cl_bill(cr):
    code, d, _ = http("GET", CL_PROFILE, cl_h(cr))
    if code == 200 and isinstance(d, dict):
        return {"sub_start": (d.get("organization") or {}).get("subscription_created_at")}


def claude(c):
    cr = rj(CL)
    if not cr or "claudeAiOauth" not in cr:
        return None
    left = cr["claudeAiOauth"].get("expiresAt", 0) / 1000 - time.time()
    if left < 3600:
        try:
            cl_refresh(cr)
        except AuthErr:
            raise
        except Err:
            if left <= 0:
                raise
    code, d, txt = http("GET", CL_USAGE, cl_h(cr))
    if code == 401:
        cl_refresh(cr)
        code, d, txt = http("GET", CL_USAGE, cl_h(cr))
    if code != 200 or not isinstance(d, dict):
        raise (AuthErr if code == 401 else Err)(f"HTTP {code} {txt[:150]}")
    names = {"session": "5時間", "weekly_all": "週間"}
    ws = []
    for x in d.get("limits") or []:
        if not isinstance(x, dict) or x.get("scope"):
            continue
        k = str(x.get("kind") or "limit")
        try:
            ws.append(win(k, names.get(k, k.replace("_", " ")), x.get("percent"), iso(x.get("resets_at")), c))
        except (TypeError, ValueError) as e:
            print(f"スキップ {k}: {e}")
    out = {**renewal(billing("claude", lambda: cl_bill(cr)), c), "windows": ws}
    at = cr.get("_aiu_login_at")
    if at:
        days = 30 - (time.time() - at) / 86400
        if days <= 5:
            out["relogin_text"] = f"再ログインまで{max(0, int(days))}日"
    return out


STATUS = {"ok": "OK", "stale": "旧データ", "error": "エラー", "auth_error": "要再ログイン", "not_configured": "未設定"}
KEEP = ("windows", "fetched_at", "fetched_text", "renewal_label", "renewal_text", "renewal_estimated")


def collect():
    c = conf()
    prev = (rj(OUT, {}) or {}).get("providers", {})
    now = datetime.now(UTC)
    hm = f"{now.astimezone(tz(c)):%H:%M}"
    res = {}
    for k, name, fn in (("codex", "Codex", codex), ("claude", "Claude", claude)):
        err = ""
        try:
            p = fn(c)
            if p is None:
                p = {"status": "not_configured", "note": "ログイン未設定", "windows": []}
            else:
                p.update(status="ok", fetched_at=now.isoformat(), fetched_text=hm)
        except Exception as e:
            o = prev.get(k) or {}
            p = {x: o[x] for x in KEEP if x in o}
            p.setdefault("windows", [])
            if isinstance(e, AuthErr):
                p.update(status="auth_error", note="再ログインが必要")
            else:
                p.update(status="stale" if p["windows"] else "error", note="取得失敗")
            err = str(e)[:200]
        p["name"] = name
        res[k] = p
        print(f"{name:7s} {STATUS.get(p['status'], p['status'])} {err}".rstrip())
    wj(OUT, {"version": 2, "updated_at": now.isoformat(), "updated_text": hm, "providers": res})


def serve():
    c = conf()
    if not c.get("secret"):
        sys.exit("先に init を実行")
    path = f"/{c['secret']}/usage.json"

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.split("?")[0] != path:
                self.send_response(404)
                self.end_headers()
                return
            try:
                with open(OUT, "rb") as f:
                    b = f.read()
            except OSError:
                b = b'{"error":"no data yet"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def log_message(self, *a):
            pass

    print(f"配信中: 127.0.0.1:{c['port']}{path}")
    HTTPServer(("127.0.0.1", int(c["port"])), H).serve_forever()


def init():
    c = conf()
    c["secret"] = c.get("secret") or secrets.token_urlsafe(18)
    wj(CONF, c, True)
    os.makedirs(DATA, exist_ok=True)
    os.chmod(DATA, 0o700)
    print(f"URLパス: /{c['secret']}/usage.json (ポート {c['port']})")


def imp(src, dst, ok):
    d = rj(src)
    if not d or not ok(d):
        sys.exit(f"不正なログインファイル: {src}")
    if dst == CL:
        d["_aiu_login_at"] = time.time()
        wj(dst, d, True)
    else:
        os.makedirs(DATA, exist_ok=True)
        shutil.copyfile(src, dst)
        os.chmod(dst, 0o600)
    print(f"インポート完了: {src}")


def main():
    cmd, arg = (sys.argv[1:] + [None, None])[:2]
    cmd = cmd or "collect"
    if cmd == "init":
        init()
    elif cmd == "import-codex":
        imp(arg or "/tmp/codex-usage-test/.codex/auth.json", CX,
            lambda d: bool((d.get("tokens") or {}).get("refresh_token")))
    elif cmd == "import-claude":
        imp(arg or "/tmp/claude-usage-test/.claude/.credentials.json", CL,
            lambda d: bool((d.get("claudeAiOauth") or {}).get("refreshToken")))
    elif cmd == "collect":
        collect()
    elif cmd == "serve":
        serve()
    elif cmd == "test-refresh":
        for n, p, f in (("Codex", CX, cx_refresh), ("Claude", CL, cl_refresh)):
            d = rj(p)
            if not d:
                print(f"{n}: 未ログイン")
                continue
            try:
                f(d)
                print(f"{n}: OK")
            except Err as e:
                print(f"{n}: 失敗 {e}")
    elif cmd == "show":
        print(json.dumps(rj(OUT, {}), ensure_ascii=False, indent=2))
    else:
        sys.exit("使い方: usage.py init|import-codex|import-claude|collect|serve|test-refresh|show")


if __name__ == "__main__":
    main()
