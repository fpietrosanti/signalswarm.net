#!/usr/bin/env python3
"""SignalSwarm lead endpoint (issue #4). Python stdlib only.

POST /lead  (application/json) -> validates, scores, stores, files a private GitHub issue.
GET  /health

Runs on 127.0.0.1 behind Caddy (forms.signalswarm.net). Configuration by env:
  LEADS_PORT (8801), LEADS_DIR (~/.local/share/signalswarm-leads),
  LEADS_REPO (fpietrosanti/signalswarm-leads), LEADS_ORIGINS (comma list).
The GitHub token is read with `gh auth token` (the server's gh login).
"""
import hashlib, json, os, re, secrets, subprocess, threading, time, urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("LEADS_PORT", "8801"))
DIR = os.path.expanduser(os.environ.get("LEADS_DIR", "~/.local/share/signalswarm-leads"))
REPO = os.environ.get("LEADS_REPO", "fpietrosanti/signalswarm-leads")
ORIGINS = set(os.environ.get("LEADS_ORIGINS", "https://signalswarm.net,https://www.signalswarm.net").split(","))
LOG = os.path.join(DIR, "leads.jsonl")
os.makedirs(DIR, mode=0o700, exist_ok=True)
LOCK = threading.Lock()

# --------------------------------------------------------------- schema ----
ENUM = {
 "org_type": {"asset_manager":15,"hedge_fund":15,"family_office":12,"investment_fund":12,"bank_desk":12,"prop_trading":10,"quant_research":10,"platform_broker":8,"other":3},
 "aum": {"lt50m":3,"50_250m":8,"250m_1b":14,"1_5b":18,"gt5b":20,"na":4},
 "regulated": {"yes":8,"in_progress":4,"no":0},
 "budget": {"lt25k":2,"25_100k":8,"100_250k":14,"gt250k":18,"tbd":4},
 "timeline": {"now":10,"lt3m":8,"3_6m":5,"gt6m":2,"exploring":0},
 "decision_role": {"decision_maker":8,"influencer":5,"researcher":2},
 "strategy_style": {"systematic":3,"discretionary":2,"mixed":3},
 "horizon": {"intraday":2,"days":2,"weeks":2,"months":2},
 "history_years": {"none":0,"lt1":1,"1_3":4,"3_5":6,"gt5":8},
 "trades": {"none":0,"lt1k":1,"1k_10k":3,"10k_100k":5,"gt100k":6},
 "data_format": {"csv_excel":2,"fix_logs":2,"oms_export":2,"broker_statements":1,"api":2,"other":1,"none":0},
}
MULTI = {
 "services": {"data_licensing","technology_licensing","signal_production","technical_am"},
 "assets": {"equities","fx","rates","commodities","crypto","derivatives"},
 "delivery": {"api","sftp_s3","cloud_share","white_label","on_prem"},
 "infrastructure": {"oms_ems","fix","broker_api","in_house","none"},
 "security": {"nda","ddq","on_prem","gdpr","none"},
}
TEXT = {"name":120,"email":160,"company":160,"role":120,"country":80,"website":200,"regulator":160,"markets":200,"message":3000}
REQUIRED = ["name","email","company","country","org_type","aum","budget","timeline","decision_role"]
FREEMAIL = {"gmail.com","googlemail.com","yahoo.com","hotmail.com","outlook.com","live.com","icloud.com","me.com","aol.com","proton.me","protonmail.com","gmx.com","gmx.net","yandex.com","yandex.ru","mail.ru","qq.com","163.com","libero.it"}
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}$")

LABELS = {k: v for k, v in [
 ("asset_manager","Asset manager"),("hedge_fund","Hedge fund"),("family_office","Family office"),("investment_fund","Investment fund"),
 ("bank_desk","Bank / trading desk"),("prop_trading","Proprietary trading"),("quant_research","Quant research unit"),("platform_broker","Platform / broker"),
 ("lt50m","< 50M"),("50_250m","50–250M"),("250m_1b","250M–1B"),("1_5b","1–5B"),("gt5b","> 5B"),("na","n/a"),
 ("in_progress","in progress"),("lt25k","< 25k"),("25_100k","25–100k"),("100_250k","100–250k"),("gt250k","> 250k"),("tbd","to be defined"),
 ("now","immediately"),("lt3m","< 3 months"),("3_6m","3–6 months"),("gt6m","> 6 months"),("decision_maker","decision maker"),
 ("lt1","< 1 year"),("1_3","1–3 years"),("3_5","3–5 years"),("gt5","> 5 years"),("lt1k","< 1k"),("1k_10k","1k–10k"),("10k_100k","10k–100k"),("gt100k","> 100k"),
 ("data_licensing","Data licensing"),("technology_licensing","Technology licensing"),("signal_production","Signal production"),("technical_am","Technical asset management"),
]}
lab = lambda v: LABELS.get(v, v.replace("_", " ")) if isinstance(v, str) else v


class Bad(Exception):
    pass


def clean(d):
    out = {}
    for k, n in TEXT.items():
        v = d.get(k, "")
        if not isinstance(v, str): raise Bad(k)
        v = v.strip()
        if len(v) > n: raise Bad(k)
        out[k] = v
    for k, allowed in ENUM.items():
        v = d.get(k, "")
        if v in ("", None): out[k] = ""; continue
        if v not in allowed: raise Bad(k)
        out[k] = v
    for k, allowed in MULTI.items():
        v = d.get(k, [])
        if isinstance(v, str): v = [v]
        if not isinstance(v, list) or any(x not in allowed for x in v): raise Bad(k)
        out[k] = sorted(set(v))
    for k in REQUIRED:
        if not out.get(k): raise Bad(k)
    if not EMAIL_RE.match(out["email"]): raise Bad("email")
    if d.get("professional") is not True: raise Bad("professional")
    if d.get("consent") is not True: raise Bad("consent")
    out["professional"] = out["consent"] = True
    out["test"] = d.get("test") is True
    lang = d.get("lang", "en")
    out["lang"] = lang if lang in ("en", "ar") else "en"
    return out


def score(l):
    parts = []
    def add(name, pts):
        if pts: parts.append((name, pts))
    for k in ("org_type","aum","regulated","budget","timeline","decision_role","strategy_style","history_years","trades","data_format"):
        if l.get(k): add(k, ENUM[k][l[k]])
    if l.get("horizon"): add("horizon", ENUM["horizon"][l["horizon"]])
    add("services", min(6, 2 * len(l["services"])))
    if set(l["infrastructure"]) & {"oms_ems","fix","broker_api","in_house"}: add("infrastructure", 4)
    if set(l["delivery"]): add("delivery", 2)
    dom = l["email"].rsplit("@", 1)[1].lower()
    add("work_email", -5 if dom in FREEMAIL else 5)
    if l["website"]: add("website", 2)
    total = max(0, min(100, sum(p for _, p in parts)))
    tier = "A" if total >= 75 else "B" if total >= 45 else "C"
    return total, tier, parts


# ---------------------------------------------------------------- github ---
_tok = {"v": None, "t": 0}
def token():
    if not _tok["v"] or time.time() - _tok["t"] > 3600:
        _tok["v"] = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
        _tok["t"] = time.time()
    return _tok["v"]


def issue_body(l):
    rows = [("Name", l["name"]), ("Email", l["email"]), ("Company", l["company"]), ("Role", l["role"]), ("Country", l["country"]), ("Website", l["website"]),
            ("Organisation", lab(l["org_type"])), ("AUM (USD)", lab(l["aum"])), ("Regulated", lab(l["regulated"])), ("Regulator / licence", l["regulator"]),
            ("Annual budget (USD)", lab(l["budget"])), ("Timeline", lab(l["timeline"])), ("Decision role", lab(l["decision_role"])),
            ("Services", ", ".join(map(lab, l["services"]))), ("Asset classes", ", ".join(l["assets"])), ("Markets", l["markets"]),
            ("Strategy", lab(l["strategy_style"])), ("Horizon", lab(l["horizon"])), ("History available", lab(l["history_years"])),
            ("Number of trades", lab(l["trades"])), ("Data format", lab(l["data_format"])), ("Delivery", ", ".join(map(lab, l["delivery"]))),
            ("Execution infrastructure", ", ".join(map(lab, l["infrastructure"]))), ("Security requirements", ", ".join(map(lab, l["security"])))]
    esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ") or "—"
    t = "| Field | Value |\n|---|---|\n" + "\n".join(f"| {a} | {esc(b)} |" for a, b in rows)
    sb = ", ".join(f"{k} {p:+d}" for k, p in l["score_parts"])
    msg = "\n".join("> " + x for x in (l["message"] or "—").splitlines())
    return (f"**Class {l['tier']} · score {l['score']}/100** · ref `{l['ref']}` · {l['received']} · page {l['lang'].upper()}\n\n"
            f"{t}\n\n**Message**\n\n{msg}\n\n<details><summary>Score breakdown</summary>\n\n{sb}\n</details>\n\n"
            f"Professional investor confirmed: yes · Privacy consent: yes")


def file_issue(l):
    labels = [f"classe-{l['tier']}", f"lingua-{l['lang']}"] + (["test"] if l["test"] else [])
    title = f"[{l['tier']} {l['score']}] {l['company']} · {lab(l['org_type'])} · {lab(l['aum'])}" + (" · TEST" if l["test"] else "")
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/issues", method="POST",
        data=json.dumps({"title": title[:250], "body": issue_body(l), "labels": labels}).encode(),
        headers={"Authorization": f"Bearer {token()}", "Accept": "application/vnd.github+json", "User-Agent": "signalswarm-leads"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["html_url"]


def append(rec):
    with LOCK, open(LOG, "a", encoding="utf-8") as f:
        os.chmod(LOG, 0o600)
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def deliver(l):
    try:
        url = file_issue(l)
        append({"ref": l["ref"], "event": "issue", "url": url, "at": now()})
    except Exception as e:  # kept in the log; retried by the loop below
        append({"ref": l["ref"], "event": "issue_failed", "error": str(e)[:300], "at": now()})


def retry_loop():
    while True:
        time.sleep(600)
        try:
            leads, done = {}, set()
            with open(LOG, encoding="utf-8") as f:
                for line in f:
                    r = json.loads(line)
                    if r.get("event") == "lead": leads[r["ref"]] = r["lead"]
                    elif r.get("event") == "issue": done.add(r["ref"])
            for ref, l in leads.items():
                if ref not in done: deliver(l)
        except FileNotFoundError:
            pass
        except Exception:
            pass


now = lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# ------------------------------------------------------------ rate limit ---
HITS = {}
def limited(ip):
    t = time.time()
    h = [x for x in HITS.get(ip, []) if t - x < 3600]
    h.append(t); HITS[ip] = h
    return len(h) > 6


class H(BaseHTTPRequestHandler):
    server_version = "signalswarm-leads"
    def log_message(self, *a): pass

    def cors(self):
        o = self.headers.get("Origin", "")
        if o in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", o)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Max-Age", "86400")

    def reply(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.cors()
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)

    def do_OPTIONS(self):
        self.send_response(204); self.cors(); self.end_headers()

    def do_GET(self):
        if self.path == "/health": return self.reply(200, {"ok": True})
        self.reply(404, {"ok": False})

    def do_POST(self):
        if self.path != "/lead": return self.reply(404, {"ok": False})
        if self.headers.get("Origin", "") not in ORIGINS: return self.reply(403, {"ok": False, "error": "origin"})
        ip = (self.headers.get("X-Forwarded-For", "").split(",")[0].strip() or self.client_address[0])
        if limited(ip): return self.reply(429, {"ok": False, "error": "rate"})
        n = int(self.headers.get("Content-Length", "0") or 0)
        if n <= 0 or n > 20000: return self.reply(413, {"ok": False, "error": "size"})
        try:
            d = json.loads(self.rfile.read(n))
            if not isinstance(d, dict): raise Bad("json")
        except Exception:
            return self.reply(400, {"ok": False, "error": "json"})
        # bots: honeypot filled or form submitted implausibly fast -> pretend success, store nothing
        if d.get("hp") or not isinstance(d.get("elapsed"), (int, float)) or d["elapsed"] < 4000:
            return self.reply(200, {"ok": True, "ref": "SSW-" + secrets.token_hex(3).upper()})
        try:
            l = clean(d)
        except Bad as e:
            return self.reply(422, {"ok": False, "error": "field", "field": str(e)})
        l["ref"] = "SSW-" + datetime.now(timezone.utc).strftime("%y%m%d") + "-" + secrets.token_hex(2).upper()
        l["received"] = now()
        l["score"], l["tier"], l["score_parts"] = score(l)
        ip_h = hashlib.sha256(("ssw:" + ip).encode()).hexdigest()[:16]
        append({"ref": l["ref"], "event": "lead", "at": l["received"], "ip_hash": ip_h, "ua": self.headers.get("User-Agent", "")[:200], "lead": l})
        threading.Thread(target=deliver, args=(l,), daemon=True).start()
        self.reply(200, {"ok": True, "ref": l["ref"]})


if __name__ == "__main__":
    threading.Thread(target=retry_loop, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
