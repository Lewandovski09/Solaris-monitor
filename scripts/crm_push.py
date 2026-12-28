"""Отправка выгрузки бота в Solaris CRM (https://solaris-crm.pages.dev/api/sync).
Запускается шагом GitHub Actions, если задан секрет CRM_SYNC_KEY. Ничего не ломает: любые ошибки только печатаются."""
import json, os, sys, urllib.request
from datetime import datetime, timedelta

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
    events, asks = d.get("events", [])[-400:], d.get("questions", [])[-200:]
    if not d.get("full", True):  # между полными выгрузками - только свежее; с запасом в 3 часа, если отправка не прошла
        cut = (datetime.fromisoformat(d["at"]) - timedelta(hours=3)).isoformat()
        events = [e for e in events if max(str(e.get("at") or ""), str((e.get("done") or {}).get("at") or "")) >= cut]
        asks = [q for q in asks if max(str(q.get("at") or ""), str(q.get("answered") or "")) >= cut]
    for e in events:
        ops.append({"col": "botevents", "id": "e_" + str(e["id"]), "data": e, "merge": True})
    for q in asks:
        ops.append({"col": "botq", "id": "q_" + str(q["id"]), "data": q, "merge": True})
    acts = d.get("acts") or []  # кнопки «Создать обращение» и «Беру» - с первой пачкой: CRM знает, что повтор создавать не нужно
    for i in range(0, len(ops) or 1, 200):
        req = urllib.request.Request(url, data=json.dumps({"ops": ops[i:i + 200], **({"acts": acts} if acts and not i else {})}, ensure_ascii=False, default=str).encode(),
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + key, "User-Agent": "solaris-monitor"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print("CRM:", r.status, r.read()[:120])

try:
    main()
except Exception as ex:
    print("CRM: не отправилось:", ex)
