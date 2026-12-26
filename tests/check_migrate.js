// Приёмник со старым айди группы узнаёт новую группу из снимка бота.
const c=require("crypto");Object.assign(process.env,{TELEGRAM_CHAT_ID:"-55",TELEGRAM_TOKEN:"11:t",INBOX_KEY:"k",GITHUB_TOKEN:"g"});
const log=[];const snap={at:Date.now()/1000,staff:["-1009","7",""],known:["5"],chats:{"-1009":{t:{"/menu":["меню",null]},cb:{},kb:null}},clear:[]};
const iv=c.randomBytes(16),e=c.createCipheriv("aes-256-cbc",c.createHash("sha256").update("k").digest(),iv),sn=iv.toString("hex")+"\n"+Buffer.concat([e.update(JSON.stringify(snap)),e.final()]).toString("base64");
globalThis.fetch=async(u,o={})=>{log.push([u,o.body&&JSON.parse(o.body)]);const b=o.body&&JSON.parse(o.body);if(b&&String(b.chat_id)==="-55")return new Response(JSON.stringify({ok:false,parameters:{migrate_to_chat_id:-1009}}),{status:400});return new Response(u.includes("snapshot.enc")?sn:"{}")};
const h=require("../webhook/api/tg.js"),t=require("../webhook/api/tick.js"),A=require("assert");
const go=async b=>{log.length=0;const r={};const res={status:s=>(r.s=s,res),send:x=>(r.b=x,res),json:x=>(r.b=x,res)};await h({method:"POST",headers:{"x-telegram-bot-api-secret-token":c.createHash("sha256").update("tg:k").digest("hex")},body:b},res);return{r,sent:log.filter(x=>x[0].includes("sendMessage")).map(x=>x[1]),put:log.some(x=>x[0].includes("/inbox/"))}};
const m=(id,th,text,x={})=>({update_id:5,message:{message_id:1,chat:{id,type:"supergroup"},from:{id:9},text,message_thread_id:th,is_topic_message:true,...x}});
(async()=>{let x=await go(m(-777,7,"/menu"));A(!x.put&&!x.sent.length); // чужая группа
x=await go(m(-1009,7,"/menu"));A.equal(x.sent[0].message_thread_id,7);A.equal(String(x.sent[0].chat_id),"-1009");
x=await go(m(-1009,7,"ответ",{reply_to_message:{message_id:50,from:{id:11,is_bot:true}}}));A(x.put);
log.length=0;await t.alert("x",true);A.equal(log.at(-1)[1].chat_id,-1009);console.log("webhook migrate ok")})().catch(e=>{console.error(e);process.exit(1)});
