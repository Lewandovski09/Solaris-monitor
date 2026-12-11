"""Отправка выгрузки бота в Solaris CRM (https://solaris-crm.pages.dev/api/sync).
Запускается шагом GitHub Actions, если задан секрет CRM_SYNC_KEY. Ничего не ломает: любые ошибки только печатаются."""
import json, os, sys, urllib.request

def main():
    key = os.environ.get("CRM_SYNC_KEY", "").strip()
    url = os.environ.get("CRM_URL", "https://solaris-crm.pages.dev").rstrip("/") + "/api/sync"
    path = sys.argv[1]
    if not key or not os.path.exists(path):
        print("CRM: нечего отправлять"); return
    d = json.load(open(path, encoding="utf-8"))
    ops = []
    for s in d.get("stations", []):
        s = dict(s); s.pop("fw", None); s["syncedAt"] = d.get("at")
        ops.append({"col": "stations", "id": "st_" + str(s["sid"]), "data": s, "merge": True})
    for e in d.get("events", [])[-400:]:
        ops.append({"col": "botevents", "id": "e_" + str(e["id"]), "data": e, "merge": True})
    for q in d.get("questions", [])[-200:]:
        ops.append({"col": "botq", "id": "q_" + str(q["id"]), "data": q, "merge": True})
    for i in range(0, len(ops), 200):
        req = urllib.request.Request(url, data=json.dumps({"ops": ops[i:i + 200]}, ensure_ascii=False, default=str).encode(),
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + key, "User-Agent": "solaris-monitor"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print("CRM:", r.status, r.read()[:120])

try:
    main()
except Exception as ex:
    print("CRM: не отправилось:", ex)
