"""Выгрузка в Solaris CRM: выработка, ошибки, пропавшая станция, полная и короткая отправка. Без сети."""
import os,sys,json,tempfile,time,runpy
from datetime import timedelta
sys.dont_write_bytecode=True
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT)
os.environ.update(TELEGRAM_TOKEN="1:t",TELEGRAM_CHAT_ID="-1002/7",STATE_FILE=os.path.join(tempfile.mkdtemp(),"st.json"))
import monitor as M
t=M.now()
class A:
    token="x"; n=0; fail=False
    def history(s,sid,gran,a,b):
        s.n+=1
        if s.fail: raise RuntimeError("deye")
        if gran==3: return [{"year":t.year,"month":t.month,"generationValue":123.44}]
        return [{"year":d.year,"month":d.month,"day":d.day,"generationValue":10+i} for i,d in ((i,t-timedelta(days=i)) for i in range(8))]
class TG:
    log=[]
    def staff_msg(s,x): s.log.append(x)
P=lambda **k:{"name":"n","code":"c","clients":[],"last":{"soc":50,"load":1200,"pv":2500,"at":t.isoformat()},**k}
st={"stations":{"1":P(has_pv=True),"2":P(),"3":P(has_pv=True,miss_n=9,no_grid=True)},"log":[],"tg":{"bot":"b"},
    "crm_ev":[{"id":"old","at":(t-timedelta(days=5)).isoformat(),"text":"a"},{"id":"new","at":t.isoformat(),"text":"b"}],
    "ask":{"7":{"chat":"5","who":"И","at":(t-timedelta(days=5)).isoformat(),"answered":t.isoformat()},"8":{"chat":"5","who":"И","at":(t-timedelta(days=5)).isoformat()}}}
M.st_ref[0]=st; p=st["stations"]["1"]; now=time.time()
al=lambda i,s,e=None,ty="INVERTER":{"alertId":i,"alertName":"F56DC_VoltLow_Fault","alertStartTime":s,"alertEndTime":e,"deviceType":ty}
M.device_alerts(TG(),p,"n",[al(1,now-600),al(2,now-7200*2,now-7200),al(3,now-300,None,"BATTERY")],t)
L=p["al_log"]; assert [a["id"] for a in L]==["2","1","3"] and [a["act"] for a in L]==[False,True,True] and L[2]["bat"] and L[0]["end"]
n=len(TG.log); M.device_alerts(TG(),p,"n",[al(1,now-600,now-60)],t); assert len(TG.log)==n             # сняли: в группу ничего нового
assert [a["act"] for a in p["al_log"]]==[False]*3 and p["al_log"][1]["end"] and p["al_log"][2]["end"] is None
M.al_log(p,[],t+timedelta(days=8)); assert p["al_log"]==[]
M.device_alerts(TG(),p,"n",[al(9,now-60)],t)
F=M.STATE+".crm"; api=A(); load=lambda:json.load(open(F,encoding="utf-8"))
M.crm_export(st,api=api); d=load(); a,b,c=d["stations"]
assert d["full"] and a["gen_today"]==10 and a["gen_yest"]==11 and a["gen_7d"]==91 and a["gen_month"]==123.4 and a["pv_kw"]==2.5 and a["gen_date"]==t.strftime("%Y-%m-%d") and a["errors"][0]["act"]
assert "gen_today" not in b and not b["missing"] and c["missing"] and "gen_today" not in c and api.n==2
os.remove(F); M.crm_export(st,api=api); assert not os.path.exists(F)                                   # чаще 5 минут не выгружаем
st["crm_at"]=(t-timedelta(minutes=6)).isoformat(); api.fail=True; M.crm_export(st,api=api); d=load(); assert not d["full"] and "gen_today" not in d["stations"][0]
got=[]
class R:
    status=200
    def __enter__(s): return s
    def __exit__(s,*a): pass
    def read(s): return b"ok"
import urllib.request as U
U.urlopen=lambda q,timeout=0:(got.extend(json.loads(q.data)["ops"]),R())[1]
os.environ["CRM_SYNC_KEY"]="k"
def push(): got.clear(); sys.argv=["x",F]; runpy.run_path(os.path.join(ROOT,"scripts","crm_push.py")); return [o["id"] for o in got]
assert push()==["st_1","st_2","st_3","e_new","q_7"]
st["crm_at"]=st["crm_full_at"]=(t-timedelta(minutes=51)).isoformat(); M.crm_export(st,api=api); assert load()["full"] and push()==["st_1","st_2","st_3","e_old","e_new","q_7","q_8"]
print("crm ok")
