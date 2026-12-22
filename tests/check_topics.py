import os,sys,tempfile
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.environ.update(TELEGRAM_TOKEN="1:t",TELEGRAM_CHAT_ID="-1002/7")
import monitor as M
log=[];deny=set()
class R:
    def __init__(s,j,c=200): s.j,s.status_code,s.ok,s.text,s.content=j,c,c<400,str(j),b"x"
    def json(s): return s.j
def post(url,json=None,**k):
    m=url.split("/")[-1]; log.append((m,json))
    if json and json.get("message_thread_id") in deny: return R({"ok":False,"description":"message thread not found"},400)
    return R({"ok":True,"result":{"message_id":500+len(log)}})
M.requests.post=post
assert M.staff_target("-100")==("-100",None,None) and M.staff_target("-100/7/9")==("-100",7,9)
def st(): return {"stations":{"1":{"name":"ПБС","clients":["55"],"code":"c"}},"ask":{"40":{"chat":"55","who":"Иван","at":M.now().isoformat()}},"tg":{"bot":"b"},"log":[],"staff_chat":"-1001"}
S=st(); tg=M.Telegram(); M.staff_moved(tg,S); b=log[0][1]
assert b["chat_id"]=="-1002" and b["message_thread_id"]==7 and "Иван" in b["text"] and S["ask"]=={} and S["staff_chat"]=="-1002"
n=len(log); M.staff_moved(tg,S); assert len(log)==n
up=lambda th,t,**k:{"update_id":1,"message":{"message_id":9,"chat":{"id":-1002,"type":"supergroup"},"from":{"first_name":"G"},"text":t,"message_thread_id":th,"is_topic_message":True,"reply_to_message":{"message_id":th},**k}}
tg.staff_msg("💼 предложить"); assert log[-1][1]["message_thread_id"]==7
n=len(log); M.handle_update(tg,S,up(3,"/health")); assert len(log)==n        # чужой раздел
M.handle_update(tg,S,up(33,"/prodazhi")); assert S["th_sales"]==33 and log[-1][1]["message_thread_id"]==33
tg=M.Telegram(); M.staff_moved(tg,S); tg.staff_msg("💼 x"); assert log[-1][1]["message_thread_id"]==33
tg.staff_msg("🛠 ошибка"); assert log[-1][1]["message_thread_id"]==7
M.handle_update(tg,S,up(33,"/stations")); assert log[-1][1]["message_thread_id"]==33; tg.staff_msg("🛠"); assert log[-1][1]["message_thread_id"]==7
n=len(log); M.handle_update(tg,S,up(7,"обычная переписка")); assert len(log)==n
M.ask_forward(tg,S,"55",{"message_id":3},"Когда ТО?","Иван"); q=[x for x in log if x[0]=="sendMessage" and "Вопрос" in x[1]["text"]][-1][1]; assert q["message_thread_id"]==7
k=list(S["ask"])[0]; M.handle_update(tg,S,up(7,"Завтра",reply_to_message={"message_id":int(k)})); a=[x for x in log if x[0]=="sendMessage" and "Відповідь" in x[1]["text"]][-1][1]; assert a["chat_id"]=="55" and "message_thread_id" not in a
deny.add(7); assert tg.staff_msg("🛠 z") and "message_thread_id" not in log[-1][1]
os.environ["TELEGRAM_CHAT_ID"]="-1001"; tg=M.Telegram(); S=st(); S.pop("staff_chat"); n=len(log); M.staff_moved(tg,S); assert len(log)==n and S["ask"]; tg.staff_msg("a"); assert "message_thread_id" not in log[-1][1]
print("monitor ok")
