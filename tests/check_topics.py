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
# раздел «Станции»: неисправности и настройки - туда и с кнопкой CRM, остальное - в «Сервис»
deny.clear(); os.environ.update(TELEGRAM_CHAT_ID="-1002/7",STATION_TOPIC="29"); tg=M.Telegram(); S=st(); S["staff_chat"]="-1002"; M.staff_moved(tg,S)
for t in ("🛠 <b>ПБС</b>: ошибка","⚙️ <b>.Tysha</b>: батарея","ℹ️ <b>X</b>: ёмкость","⚠️ <b>X</b>: света нет","🔴 <b>X</b>: не на связи","🟢 <b>X</b>: снова","✅ <b>X</b>: данные","🧩 <b>Прошивки не совпадают</b>"):
    n=len(log); tg.staff_msg(t); assert len(log)==n+1 and log[-1][1]["message_thread_id"]==29 and "Открыть в CRM" in str(log[-1][1]["reply_markup"]),t
for t in ("💡 <b>ПБС</b>: стоит предложить клиенту увеличить резерв","💼 <b>Кому</b>","👍 <b>X</b>","📣 <b>Ц</b>","👤 И подключился к <b>X</b>","🐞 <b>Ошибка в программе</b>","⏸ <b>Проверки</b>","⚠️ <b>Deye Cloud не отвечает</b>","✅ <b>Deye Cloud снова отвечает</b>","⚠️ Графики ДТЭК","❓ <b>Вопрос от клиента</b>"):
    tg.staff_msg(t); assert log[-1][1]["message_thread_id"]==7 and ("reply_markup" in log[-1][1])==(t[0] in "💡💼"),t
n=len(log); tg.staff_msg("🛠 <b>X</b>: "+"слово "*1200); assert len(log)>n+1 and all(x[1]["message_thread_id"]==29 for x in log[n:]) and "reply_markup" in log[-1][1]
M.handle_update(tg,S,up(29,"/stations")); assert log[-1][1]["message_thread_id"]==29
M.handle_update(tg,S,up(7,"/stations ПБС")); assert log[-1][1]["message_thread_id"]==7
deny.add(29); assert tg.staff_msg("🛠 <b>X</b>") and "message_thread_id" not in log[-1][1]
os.environ["TELEGRAM_CHAT_ID"]="-1001"; tg=M.Telegram(); tg.staff_msg("🛠 <b>X</b>"); assert "message_thread_id" not in log[-1][1] and "reply_markup" not in log[-1][1]
# кнопки: обращение, «разобрались», задача
os.environ["TELEGRAM_CHAT_ID"]="-1002/7"; deny.clear(); tg=M.Telegram(); S=st(); S["staff_chat"]="-1002"; S["stations"]["5"]={"name":". Dynamica","clients":[]}; tg.sid_fn=lambda n:M.station_by_name(S,n); M.staff_moved(tg,S)
kb=lambda:[b.get("callback_data") for r in log[-1][1].get("reply_markup",{}).get("inline_keyboard",[]) for b in r if b.get("callback_data")]
tg.staff_msg("🛠 <b>ПБС</b>: ошибка F56\nЧто это: АКБ\n\nКак посчитано: так"); assert kb()==["kc:1","ks:1"]; tg.staff_msg("⚙️ <b>. Dynamica</b>: ёмкость"); assert kb()==["kc:5","ks:5"]
tg.staff_msg("🟢 <b>ПБС</b>: снова на связи"); assert kb()==[]; tg.staff_msg("🧩 <b>Прошивки не совпадают</b>"); assert kb()==[]; tg.staff_msg("💡 <b>ПБС</b>: увеличить резерв"); assert kb()==["kt:1"]; tg.staff_msg("💼 <b>Кому что предложить</b>"); assert kb()==["kt:"]; tg.staff_msg("👤 И подключился к <b>ПБС</b>"); assert kb()==[]
tx="🛠 ПБС: ошибка F56\nЧто это: АКБ\n\nКак посчитано: так"; S["crm_ev"]=[{"id":"e","at":M.now().isoformat(),"text":tx}]; S["crm_at"]="x"
press=lambda d,mid,th=29,t=tx:M.handle_update(tg,S,{"callback_query":{"id":"1","from":{"id":9,"first_name":"Г"},"data":d,"message":{"message_id":mid,"message_thread_id":th,"is_topic_message":True,"chat":{"id":-1002,"type":"supergroup"},"text":t,"reply_markup":{"inline_keyboard":[[{"text":"a","callback_data":"kc:1"}],[{"text":"b","callback_data":"ks:1"}],[{"text":"c","url":"u"}]]}}}})
press("kc:1",70); a=S["crm_acts"]["bc70"]; assert a["text"]=="Ошибка F56\nЧто это: АКБ" and a["sid"]=="1" and a["tg"]=="9" and "crm_at" not in S; assert log[-1][0]=="editMessageText" and "Обращение создаёт Г" in log[-1][1]["text"] and [r[0].get("callback_data") for r in log[-1][1]["reply_markup"]["inline_keyboard"]]==["ks:1",None]
n=len(log); press("kc:1",70); assert len(log)==n; press("ks:1",70); assert S["crm_ev"][0]["done"]["by"]=="Г"; press("kt:1",71,7,"💡 ПБС: стоит увеличить резерв"); assert S["crm_acts"]["bt71"]["k"]=="todo" and "резерв" in S["crm_acts"]["bt71"]["text"]
n=len(log); M.handle_update(tg,S,{"callback_query":{"id":"1","from":{"id":9},"data":"kc:1","message":{"message_id":5,"text":"x","chat":{"id":55,"type":"private"}}}}); assert len(log)==n and "bc5" not in S["crm_acts"]
S["crm_acts"]["old"]={"k":"srv","id":"old","at":"2020"}; press("ks:1",72); assert "old" not in S["crm_acts"]
print("monitor ok")
