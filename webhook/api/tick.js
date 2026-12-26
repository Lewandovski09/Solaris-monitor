// Timer endpoint for the Solaris monitor: an external scheduler (cron-job.org) opens this URL,
// and it starts one station check on GitHub. A check is skipped when one ran less than 100 seconds ago or is still running.
// A run that hung or never got a runner from GitHub is cancelled after a few minutes and replaced (see QUEUE_MAX_MIN).
// Access: when TICK_KEY is set in Vercel, the URL must carry ?k=<TICK_KEY> (or the Vercel Cron header with CRON_SECRET).
// Without it anyone who knows the public URL could spend the GitHub token's hourly API limit and stop the checks.
const crypto = require("crypto");
const REPO = process.env.GITHUB_REPO || "Lewandovski09/Solaris-monitor";

function same(a, b) {
  const x = Buffer.from(String(a)), y = Buffer.from(String(b));
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}
// need: which env var turns the check on for this endpoint ("TICK_KEY" for /api/tick, "CRON_SECRET" for /api/watchdog).
// Not set - the endpoint stays open as before (with a warning in the Vercel log), so nothing breaks before it is configured.
function authorized(req, need) {
  const key = process.env.TICK_KEY || "", cron = process.env.CRON_SECRET || "";
  if (!process.env[need]) {
    console.warn(need + " is not set: " + (req.url || "endpoint") + " is open to anyone");
    return true;
  }
  const q = String((req.query && req.query.k) || ""), h = String((req.headers && req.headers.authorization) || "");
  return (!!key && same(q, key)) || (!!cron && same(h, "Bearer " + cron));
}

function gh(path, method, body) {
  return fetch("https://api.github.com/repos/" + REPO + path, {
    method,
    headers: {
      Authorization: "Bearer " + process.env.GITHUB_TOKEN,
      Accept: "application/vnd.github+json",
      "Content-Type": "application/json",
      "User-Agent": "solaris-webhook",
    },
    body: body ? JSON.stringify(body) : undefined,
  });
}

// Alert to the staff Telegram group straight from Vercel, without GitHub: for the case when the bot itself is down.
// Needs TELEGRAM_TOKEN and TELEGRAM_CHAT_ID in Vercel env. At most about once per 30 minutes (the timer calls every 2 min).
async function alert(text, force) {
  if (!process.env.TELEGRAM_TOKEN || !process.env.TELEGRAM_CHAT_ID) return;
  if (!force && new Date().getUTCMinutes() % 30 >= 2) return;
  const [chat, th] = String(process.env.TELEGRAM_CHAT_ID).split("/");
  const post = (id) => fetch("https://api.telegram.org/bot" + process.env.TELEGRAM_TOKEN + "/sendMessage", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chat_id: id, ...(Number(th) ? { message_thread_id: Number(th) } : {}), text, parse_mode: "HTML" }),
  });
  try {
    const r = await post(chat.trim());
    // group was upgraded to a supergroup: Telegram names the new id
    const to = r.ok ? 0 : (((await r.json()) || {}).parameters || {}).migrate_to_chat_id;
    if (to) await post(to);
  } catch (e) {}
}
async function handler(req, res) {
  if (!authorized(req, "TICK_KEY")) return res.status(401).send("unauthorized");
  if (!process.env.GITHUB_TOKEN) return res.status(500).send("not configured");
  const r = await gh("/actions/workflows/monitor.yml/runs?per_page=10", "GET");
  if (!r.ok) {
    await alert(r.status === 401 || r.status === 403
      ? "🆘 <b>Бот Solaris остановлен: токен GitHub не работает</b> (истёк или отозван). Проверки и команды не идут.\n" +
        "Что сделать: GitHub → Settings → Developer settings → Fine-grained tokens → solaris-webhook → Regenerate, " +
        "вставить в Vercel (solaris-webhook → Environment Variables → GITHUB_TOKEN) и нажать Redeploy."
      : "⚠️ <b>Бот Solaris: GitHub не отвечает</b> (код " + r.status + "). Проверки сейчас не запускаются. Обычно это сбой GitHub и проходит сам.");
    return res.status(502).send("github " + r.status);
  }
  const runs = ((await r.json()).workflow_runs || []);
  // Stuck runs. A check is limited to 6 minutes (timeout-minutes in monitor.yml), so:
  // - a run that is running longer than RUN_MAX_MIN has hung;
  // - a run that has not started (no runner from GitHub) for longer than QUEUE_MAX_MIN is stuck in the queue,
  //   unless a healthy run is going right now (then it simply waits its turn in the concurrency group).
  // Stuck runs are cancelled and a new check starts at once, instead of waiting 15 minutes as before.
  const QUEUE_MAX_MIN = 5, RUN_MAX_MIN = 9;
  const now0 = Date.now();
  const ageMin = (t) => (now0 - Date.parse(t)) / 60000;
  const open = runs.filter((x) => x.status !== "completed");
  const running = open.filter((x) => x.status === "in_progress");
  const healthy = running.filter((x) => ageMin(x.run_started_at || x.created_at) < RUN_MAX_MIN);
  const stuck = open.filter((x) =>
    x.status === "in_progress" ? ageMin(x.run_started_at || x.created_at) >= RUN_MAX_MIN
                               : !healthy.length && ageMin(x.created_at) >= QUEUE_MAX_MIN);
  for (const x of stuck) {
    try {
      let c = await gh("/actions/runs/" + x.id + "/cancel", "POST");
      // 409: GitHub cannot cancel it the usual way (e.g. it never got a runner) - force-cancel
      if (c.status === 409) c = await gh("/actions/runs/" + x.id + "/force-cancel", "POST");
      console.warn("cancelled stuck run " + x.id + " (" + x.status + ", " + Math.round(ageMin(x.created_at)) + " min): " + c.status);
    } catch (e) { console.warn("cancel failed for run " + x.id + ": " + e); }
  }
  // a stuck run that GitHub still lists as not completed must not block checks forever (old 15-minute rule kept as a backstop)
  const busy = open.some((x) => !stuck.includes(x) && now0 - Date.parse(x.created_at) < 15 * 60 * 1000);
  const last = runs.length ? Date.parse(runs[0].created_at) : 0;
  // Health signal for cron-job.org: when no run has succeeded for 15 minutes, answer HTTP 500,
  // so cron-job.org marks the job as failed and e-mails the owner ("notify on failure").
  let ok = runs.filter((x) => x.conclusion === "success").map((x) => Date.parse(x.created_at));
  if (!ok.length) {
    // the last 10 runs can all be cancelled (busy buttons) - then ask GitHub for the last successful run directly,
    // otherwise "no successful checks for 29 million minutes" goes to the staff group
    const r2 = await gh("/actions/workflows/monitor.yml/runs?status=success&per_page=1", "GET");
    if (r2.ok) ok = ((await r2.json()).workflow_runs || []).map((x) => Date.parse(x.created_at));
  }
  const staleMin = Math.round((Date.now() - (ok.length ? Math.max(...ok) : last || Date.now())) / 60000);
  const stale = staleMin > 15;
  if (stale) {
    const failed = runs.slice(0, 3).filter((x) => x.conclusion === "failure").length;
    await alert("🆘 <b>Бот Solaris: " + staleMin + " мин нет успешных проверок.</b> Сообщения о свете клиентам не уходят.\n" +
      (failed >= 2 ? "Запуски падают с ошибкой: GitHub → репозиторий Solaris-monitor → Actions → последний красный запуск. Перешлите Claude, что там написано."
                   : "Запуски не стартуют или зависли: GitHub → Actions. Если там пусто — проверьте GitHub Status (githubstatus.com)."));
  }
  if (busy || Date.now() - last < 100 * 1000) return res.status(stale ? 500 : 200).send(stale ? "STALE: no successful check for " + staleMin + " min" : "skip");

  let mode = "check";
  // the token's expiry date comes back in a response header; warn two weeks ahead, once a day
  const exp = Date.parse((r.headers.get("github-authentication-token-expiration") || "").replace(" UTC", "Z").replace(" ", "T"));
  const now = new Date();
  if (exp && exp - Date.now() < 14 * 86400 * 1000 && now.getUTCHours() === 8 && now.getUTCMinutes() < 6) mode = "tokenwarn";

  const run = await gh("/actions/workflows/monitor.yml/dispatches", "POST", { ref: "main", inputs: { mode } });
  if (stale) return res.status(500).send("STALE: no successful check for " + staleMin + " min; started " + mode);
  if (!run.ok) await alert("⚠️ <b>Бот Solaris</b>: не получилось запустить проверку на GitHub (код " + run.status + "). Если повторяется — проверьте токен GitHub в Vercel.");
  return res.status(run.ok ? 200 : 502).send(run.ok ? "started " + mode : "dispatch failed " + run.status);
}
module.exports = handler;
module.exports.alert = alert;
module.exports.gh = gh;
module.exports.authorized = authorized;
module.exports.gh = gh;
module.exports.authorized = authorized;
