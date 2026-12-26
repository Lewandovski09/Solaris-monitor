"""Группу преобразовали: бот сам находит новый айди, пишет в «Сервис», помнит его и не теряет сообщения."""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.environ.update(TELEGRAM_TOKEN="1:t",TELEGRAM_CHAT_ID="-55",STAFF_TOPIC="7")
import monitor as M
log=[]
class R:
    def __init__(s,j,c=200): s.j,s.status_code,s.ok,s.text,s.content=j,c,c<400,str(j),b"x"
    def json(s): return s.j
def post(url,json=None,**k):
    m=url.split("/")[-1]; log.append((m,json))
    if json and str(json.get("chat_id"))=="-55": return R({"ok":False,"description":"Bad Request: group chat was upgraded to a supergroup chat","parameters":{"migrate_to_chat_id":-1009}},400)
    return R({"ok":True,"result":{"message_id":len(log)}})
M.requests.post=post
def boot(S):
    tg=M.Telegram(); M.staff_follow(tg,S); M.staff_moved(tg,S); return tg
S={"stations":{},"ask":{},"staff_chat":"-55"}
tg=boot(S); a=log[-2][1]
assert S["staff_to"]=={"from":"-55","to":"-1009"} and S["staff_chat"]=="-1009" and a["chat_id"]=="-1009" and a["message_thread_id"]==7 and "работает здесь" in a["text"]
n=len(log); tg=boot(S); assert len(log)==n          # второй запуск: ни приветствия, ни лишних запросов
assert tg.staff_msg("🛠 ошибка") and log[-1][1]["chat_id"]=="-1009" and log[-1][1]["message_thread_id"]==7 and tg.staff_log==["🛠 ошибка"]
tg=M.Telegram(); assert tg.staff_msg("⚠️ x") and tg.new_staff=="-1009" and log[-1][1]["chat_id"]=="-1009" and tg.staff_log   # миграция посреди работы
os.environ["TELEGRAM_CHAT_ID"]="-1009/7"; tg=boot(S); assert "staff_to" not in S and tg.staff=="-1009"
print("migrate ok")
