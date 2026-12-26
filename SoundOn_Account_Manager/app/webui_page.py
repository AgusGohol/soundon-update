"""Halaman tampilan web baru (HTML/CSS/JS dalam satu string; disajikan oleh webui.py).

Satu file .py (bukan .html/.css/.js terpisah) agar ikut terpasang oleh updater, yang hanya
memasang *.py di folder app/. Tidak memuat apa pun dari internet: font sistem, ikon & grafik SVG.
"""

PAGE = r'''<!doctype html>
<html lang="id" data-theme-pref="__THEME__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<script>
(function () {
  var pref = document.documentElement.getAttribute('data-theme-pref');
  if (pref !== 'dark' && pref !== 'light' && pref !== 'system') pref = 'light';
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  var dark = pref === 'dark' || (pref === 'system' && mq && mq.matches);
  document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
})();
</script>
<title>Dashboard Distributor</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg width=%2240%22 height=%2240%22 viewBox=%220 0 40 40%22 aria-hidden=%22true%22%3E%3Cdefs%3E%3ClinearGradient id=%22lgo%22 x1=%220%22 y1=%220%22 x2=%221%22 y2=%221%22%3E%3Cstop offset=%220%22 stop-color=%22%238f9cff%22/%3E%3Cstop offset=%22.55%22 stop-color=%22%235a5ff0%22/%3E%3Cstop offset=%221%22 stop-color=%22%2317b7a6%22/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width=%2240%22 height=%2240%22 rx=%2212%22 fill=%22url%28%23lgo%29%22/%3E%3Cpath d=%22M0 12A12 12 0 0 1 12 0h16a12 12 0 0 1 12 12v5H0z%22 fill=%22%23fff%22 opacity=%22.16%22/%3E%3Cg fill=%22%23fff%22%3E%3Crect x=%228.5%22 y=%2216.5%22 width=%223.2%22 height=%227%22 rx=%221.6%22/%3E%3Crect x=%2213.9%22 y=%2212.5%22 width=%223.2%22 height=%2215%22 rx=%221.6%22/%3E%3Crect x=%2219.3%22 y=%228.5%22 width=%223.2%22 height=%2223%22 rx=%221.6%22/%3E%3Crect x=%2224.7%22 y=%2213.5%22 width=%223.2%22 height=%2213%22 rx=%221.6%22/%3E%3Crect x=%2230.1%22 y=%2217.5%22 width=%223.2%22 height=%225%22 rx=%221.6%22/%3E%3C/g%3E%3C/svg%3E">
<style>
:root{
  --bg:#eef0f8; --panel:#ffffff; --soft:#f5f6fc; --soft2:#eceef8; --line:#e3e6f3; --line2:#eef0f7;
  --ink:#141a33; --ink2:#3a4166; --dim:#5b6283; --muted:#9298b5;
  --accent:#4f5fe6; --accent2:#6f7ff0; --accent-soft:#e8ebfd; --accent-ink:#2c37b8;
  --green:#16a368; --green-soft:#e1f5ec; --red:#e5484d; --red-soft:#fde8e9; --amber:#e39a1f; --amber-soft:#fdf1dc;
  --blue:#3b82f6; --teal:#14b8a6; --amber-ink:#a86a06; --red-ink:#b4232a; --red-ink2:#9b1c22;
  --side:#1d2760; --side2:#26327a; --side-ink:#f1f3ff; --side-dim:#aab3df; --side-muted:#7480b8;
  --shadow:0 1px 2px rgba(22,28,66,.05), 0 8px 24px -12px rgba(22,28,66,.16);
  --shadow-hi:0 2px 4px rgba(22,28,66,.06), 0 18px 36px -16px rgba(22,28,66,.28);
  --r:20px; --r-sm:14px;
  --font: "Segoe UI Variable Text","Segoe UI",Inter,system-ui,-apple-system,Roboto,"Helvetica Neue",Arial,sans-serif;
  --serif: Georgia,"Times New Roman",serif;
}
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{background:var(--bg);color:var(--ink);font-family:var(--font);font-size:14px;line-height:1.45;
  -webkit-font-smoothing:antialiased;overflow:hidden}
button{font:inherit;color:inherit;cursor:pointer;border:0;background:none}
select{font:inherit}
.app{display:flex;height:100vh;gap:20px;padding:16px}

/* ---------- sidebar */
.side{width:248px;flex:none;background:linear-gradient(180deg,#212c6b 0%,var(--side) 55%,#19224f 100%);
  border-radius:26px;color:var(--side-ink);display:flex;flex-direction:column;padding:22px 14px 16px;
  box-shadow:0 20px 40px -24px rgba(20,26,70,.6);overflow:hidden}
.brand{display:flex;align-items:center;gap:12px;padding:0 8px 22px}
.logo{width:40px;height:40px;border-radius:12px;display:grid;place-items:center;
  background:linear-gradient(135deg,#7d8bff,#4f5fe6);box-shadow:0 6px 14px -6px rgba(79,95,230,.9)}
.brand b{display:block;font-size:15px;letter-spacing:.1px}
.brand small{display:block;color:var(--side-dim);font-size:12px;margin-top:1px}
.navlabel{font-size:11px;letter-spacing:1.2px;text-transform:uppercase;color:var(--side-muted);
  padding:14px 12px 6px;font-weight:600}
.nav{display:flex;flex-direction:column;gap:2px}
.nav button{display:flex;align-items:center;gap:12px;width:100%;padding:7px 10px 7px 7px;border-radius:999px;
  color:var(--side-dim);font-size:14px;text-align:left;transition:background .15s,color .15s}
.nav button .ic{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;flex:none}
.nav button:hover{background:rgba(255,255,255,.07);color:var(--side-ink)}
.nav button.on{background:#fff;color:var(--side);font-weight:650;box-shadow:0 8px 18px -10px rgba(0,0,0,.5)}
.nav button.on .ic{background:var(--accent);color:#fff}
.nav .soon{margin-left:auto;font-size:10px;font-weight:600;letter-spacing:.3px;color:var(--side-muted);
  border:1px solid rgba(255,255,255,.12);border-radius:999px;padding:1px 7px}
.side-foot{margin-top:auto;padding:14px 6px 0}
.sidecard{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.08);border-radius:18px;padding:14px}
.sidecard .row{display:flex;justify-content:space-between;gap:10px}
.sidecard b{font-size:18px;display:block}
.sidecard small{color:var(--side-dim);font-size:12px}
.sidecard .ok{color:#6fe3a8}
.ver{color:var(--side-muted);font-size:11.5px;padding:12px 8px 0;display:flex;justify-content:space-between}

/* ---------- main */
.main{flex:1;min-width:0;overflow-y:auto;overflow-x:hidden;padding:4px 8px 40px 4px;scroll-behavior:smooth}
.main::-webkit-scrollbar{width:10px}
.main::-webkit-scrollbar-thumb{background:#cfd3e8;border-radius:10px;border:3px solid var(--bg)}
.topbar{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:4px 0 22px}
.crumb{display:flex;align-items:center;gap:8px;background:var(--panel);border-radius:999px;padding:8px 16px;
  box-shadow:var(--shadow);font-size:13px;color:var(--dim)}
.crumb b{color:var(--ink);font-weight:650}
.live{display:flex;align-items:center;gap:8px;color:var(--dim);font-size:13px}
.dot{width:8px;height:8px;border-radius:50%;background:var(--green);box-shadow:0 0 0 4px var(--green-soft)}
.spacer{flex:1}
.ctl{display:flex;align-items:center;gap:8px;background:var(--panel);border-radius:999px;padding:4px 6px 4px 14px;
  box-shadow:var(--shadow);font-size:13px;color:var(--dim)}
.ctl select{border:0;background:var(--soft);border-radius:999px;padding:6px 12px;color:var(--ink);font-weight:600;outline:none;cursor:pointer}
.btn{display:inline-flex;align-items:center;gap:8px;height:38px;padding:0 16px;border-radius:999px;font-weight:600;
  background:var(--panel);box-shadow:var(--shadow);font-size:13px;transition:transform .12s,box-shadow .12s}
.btn:hover{box-shadow:var(--shadow-hi);transform:translateY(-1px)}
.btn.primary{background:var(--accent);color:#fff;box-shadow:0 10px 22px -12px rgba(79,95,230,.9)}

.hero{display:flex;align-items:flex-end;justify-content:space-between;gap:20px;flex-wrap:wrap;margin-bottom:22px}
h1{margin:0;font-size:40px;line-height:1.05;letter-spacing:-.8px;font-weight:750}
h1 em{font-family:var(--serif);font-style:italic;font-weight:400;color:var(--accent);letter-spacing:-.3px}
.sub{color:var(--dim);margin-top:8px;font-size:14px}
.chip{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:650;border-radius:999px;padding:4px 10px}
.chip.up{background:var(--green-soft);color:var(--green)}
.chip.down{background:var(--red-soft);color:var(--red)}
.chip.neutral{background:var(--soft2);color:var(--dim)}
.chip.warn{background:var(--amber-soft);color:var(--amber-ink)}

.grid{display:grid;gap:18px}
.kpis{grid-template-columns:repeat(4,minmax(0,1fr));margin-bottom:28px}
.card{background:var(--panel);border-radius:var(--r);box-shadow:var(--shadow);position:relative}
.kpi{padding:18px 18px 16px;min-height:150px;display:flex;flex-direction:column;overflow:hidden}
.kpi .head{display:flex;align-items:center;gap:10px;color:var(--dim);font-size:13px;font-weight:600}
.badge{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;flex:none}
.kpi .val{font-size:30px;font-weight:750;letter-spacing:-.6px;margin-top:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi .foot{display:flex;align-items:center;gap:8px;margin-top:auto;padding-top:8px;color:var(--muted);font-size:12px;min-height:24px}
.kpi .spark{position:absolute;right:14px;top:18px;opacity:.95}
.kpi.na .val{color:var(--muted);font-size:20px;font-weight:600;margin-top:20px}

.sechead{display:flex;align-items:flex-end;justify-content:space-between;gap:12px;margin:6px 0 14px}
.sechead h2{margin:0;font-size:22px;font-weight:720;letter-spacing:-.3px}
.sechead h2 em{font-family:var(--serif);font-style:italic;font-weight:400;color:var(--accent)}
.sechead p{margin:3px 0 0;color:var(--muted);font-size:13px}
.link{color:var(--accent);font-weight:650;font-size:13px}
.link:hover{text-decoration:underline}

/* account cards */
.accs{grid-template-columns:repeat(auto-fill,minmax(250px,1fr));margin-bottom:12px}
.acc{padding:18px;cursor:pointer;transition:transform .15s,box-shadow .15s;display:flex;flex-direction:column}
.acc:hover{transform:translateY(-3px);box-shadow:var(--shadow-hi)}
.acc .top{display:flex;align-items:center;gap:12px}
.avatar{width:42px;height:42px;border-radius:13px;display:grid;place-items:center;color:#fff;font-weight:700;font-size:17px;flex:none}
.acc .nm{min-width:0;flex:1}
.acc .nm b{display:block;font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.acc .nm small{color:var(--muted);font-size:12px}
.acc .mid{display:flex;align-items:center;gap:16px;margin:16px 0 12px}
.ring{position:relative;width:96px;height:96px;flex:none}
.ring .c{position:absolute;inset:0;display:grid;place-items:center;text-align:center}
.ring .c b{font-size:19px;display:block;letter-spacing:-.3px;line-height:1.1}
.ring .c small{font-size:11px;color:var(--muted)}
.stats{flex:1;min-width:0;display:flex;flex-direction:column;gap:9px}
.stat{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--dim)}
.stat svg{flex:none;color:var(--muted)}
.stat span{flex:1;min-width:0}
.stat b{color:var(--ink);font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:110px}
.acc .bot{display:flex;align-items:center;justify-content:space-between;gap:8px;border-top:1px solid var(--line2);padding-top:12px;margin-top:auto}
.acc .bot small{color:var(--muted);font-size:12px}
.more{display:flex;justify-content:center;margin:6px 0 30px}

/* panels */
.two{grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);margin-bottom:28px}
.halves{grid-template-columns:repeat(2,minmax(0,1fr));margin-bottom:28px}
.panel{padding:20px 22px}
.panel h3{margin:0;font-size:16px;font-weight:700}
.panel .ph{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;margin-bottom:14px}
.panel .ph small{color:var(--muted);font-size:12.5px;display:block;margin-top:2px}
.big{font-size:26px;font-weight:750;letter-spacing:-.5px}
.legend{display:flex;gap:14px;font-size:12px;color:var(--dim);flex-wrap:wrap}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.chart{width:100%;height:230px;display:block}
.tip{position:fixed;pointer-events:none;background:#141a33;color:#fff;font-size:12px;border-radius:10px;padding:8px 10px;
  box-shadow:0 10px 24px -10px rgba(0,0,0,.5);opacity:0;transition:opacity .1s;z-index:50;white-space:nowrap}
.rows{display:flex;flex-direction:column;gap:12px}
.rowi{display:grid;grid-template-columns:28px minmax(0,1fr) auto;align-items:center;gap:12px}
.rank{width:28px;height:28px;border-radius:9px;background:var(--soft);display:grid;place-items:center;font-size:12px;font-weight:700;color:var(--dim)}
.rowi .t{min-width:0}
.rowi .t b{display:block;font-size:13.5px;font-weight:620;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rowi .t small{color:var(--muted);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.rowi .v{text-align:right;font-weight:650;font-size:13.5px}
.rowi .v small{display:block;color:var(--muted);font-weight:500;font-size:11.5px}
.bar{height:6px;border-radius:6px;background:var(--soft2);margin-top:6px;overflow:hidden}
.bar i{display:block;height:100%;border-radius:6px;background:var(--accent)}
.storewrap{display:flex;gap:18px;align-items:center}
.minis{grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.mini{background:var(--soft);border-radius:var(--r-sm);padding:14px}
.mini small{color:var(--dim);font-size:12px;font-weight:600;display:flex;align-items:center;gap:6px}
.mini b{display:block;font-size:22px;margin-top:8px;letter-spacing:-.4px}
.mini .na{color:var(--muted);font-size:13px;font-weight:600}
.empty{color:var(--muted);font-size:13px;padding:22px 6px;text-align:center;line-height:1.6}
.empty b{display:block;color:var(--dim);font-size:14px;margin-bottom:2px}

/* modal + toast */
.veil{position:fixed;inset:0;background:rgba(20,26,51,.38);backdrop-filter:blur(4px);display:none;align-items:center;justify-content:center;z-index:40;padding:20px}
.veil.show{display:flex}
.modal{width:min(640px,100%);max-height:90vh;overflow:auto;padding:24px}
.modal .x{position:absolute;right:16px;top:16px;width:34px;height:34px;border-radius:50%;background:var(--soft);display:grid;place-items:center}
.toast{position:fixed;left:50%;bottom:26px;transform:translate(-50%,20px);background:#141a33;color:#fff;border-radius:999px;
  padding:11px 18px;font-size:13px;opacity:0;transition:all .2s;z-index:60;box-shadow:0 16px 30px -14px rgba(0,0,0,.6)}
.toast.show{opacity:1;transform:translate(-50%,0)}
.skel{background:linear-gradient(90deg,var(--soft) 0%,var(--soft2) 50%,var(--soft) 100%);background-size:200% 100%;animation:sk 1.2s infinite;border-radius:10px}
@keyframes sk{to{background-position:-200% 0}}
.err{background:var(--red-soft);color:var(--red-ink2);border-radius:14px;padding:12px 16px;margin-bottom:18px;display:none}
.fade{animation:fade .35s ease both}
@keyframes fade{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}

.page[hidden]{display:none}
.tablecard{padding:6px 6px 10px;margin-bottom:28px}
.toolbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding:12px 12px 14px}
.search{display:flex;align-items:center;gap:8px;background:var(--soft);border-radius:999px;padding:0 14px;height:38px;flex:0 1 300px;min-width:200px;color:var(--muted)}
.search input{border:0;background:none;outline:none;font:inherit;color:var(--ink);width:100%}
.search:focus-within{box-shadow:0 0 0 2px var(--accent-soft) inset, 0 0 0 1px var(--accent)}
.seg{display:flex;gap:2px;background:var(--soft);border-radius:999px;padding:4px;flex-wrap:wrap}
.seg button{padding:6px 13px;border-radius:999px;font-size:13px;color:var(--dim);font-weight:600}
.seg button:hover{color:var(--ink)}
.seg button.on{background:#fff;color:var(--ink);box-shadow:0 1px 2px rgba(22,28,66,.08),0 4px 10px -6px rgba(22,28,66,.25)}
.ctl.flat{box-shadow:none;background:var(--soft)}
.ctl.flat select{background:#fff}
.tr{display:grid;align-items:center;gap:12px;padding:11px 14px}
.tr.h{color:var(--muted);font-size:11px;font-weight:700;letter-spacing:.7px;text-transform:uppercase;padding:6px 14px 8px;border-bottom:1px solid var(--line)}
.tr.h .sortable{cursor:pointer}
.tr.h .sortable:hover,.tr.h .sorted{color:var(--accent)}
.tr.r{border-bottom:1px solid var(--line2);transition:background .12s}
.tr.r:last-child{border-bottom:0}
.tr.r.click{cursor:pointer}
.tr.r:hover{background:#f8f9fe}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.num b{font-weight:650}
.num small{display:block;color:var(--muted);font-size:11.5px}
.who{display:flex;align-items:center;gap:12px;min-width:0}
.who .av{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;color:#fff;font-weight:700;flex:none;font-size:15px}
.who div{min-width:0}
.who b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-weight:640}
.who small{display:block;color:var(--muted);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cover{width:46px;height:46px;border-radius:11px;object-fit:cover;flex:none;background:var(--soft2);display:grid;place-items:center;color:#fff;font-weight:700}
.mbar{height:5px;border-radius:5px;background:var(--soft2);margin-top:6px;overflow:hidden;margin-left:auto;max-width:150px}
.mbar i{display:block;height:100%;border-radius:5px;background:var(--accent)}
.muted{color:var(--muted)}
.tfoot{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;padding:14px 16px 4px;color:var(--dim);font-size:13px}
.tfoot b{color:var(--ink)}
.ver2{font-size:11px;font-weight:650;color:var(--accent-ink);background:var(--accent-soft);border-radius:6px;padding:1px 6px;margin-left:6px;vertical-align:1px}
.ak-grid{grid-template-columns:30px 30px minmax(190px,2.3fr) 110px minmax(116px,1.3fr) 92px 56px 56px 48px minmax(118px,1.25fr) 92px}
.lg-grid{grid-template-columns:minmax(250px,3fr) 112px minmax(130px,1.4fr) 120px 96px}
.ry-d{grid-template-columns:minmax(220px,2.6fr) minmax(130px,1.3fr) 70px 110px 90px}
.ry-m{grid-template-columns:minmax(0,1fr) 90px 120px}
.ck{display:flex;align-items:center;justify-content:center;cursor:pointer;height:100%}
.ck input{appearance:none;-webkit-appearance:none;width:18px;height:18px;margin:0;border-radius:6px;border:1.6px solid color-mix(in srgb,var(--ink) 30%,transparent);background:rgba(255,255,255,.7);cursor:pointer;display:grid;place-items:center;transition:background .15s,border-color .15s}
.ck input:checked,.ck input:indeterminate{background:var(--accent);border-color:var(--accent)}
.ck input:checked::after{content:'';width:5px;height:9px;border:solid #fff;border-width:0 2px 2px 0;transform:translateY(-1px) rotate(45deg)}
.ck input:indeterminate::after{content:'';width:9px;height:2px;background:#fff;border-radius:2px}
.tr.r.sel{background:color-mix(in srgb,var(--accent) 9%,transparent)}
.selbar{position:fixed;left:50%;bottom:22px;transform:translate(-50%,140%);opacity:0;z-index:40;display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:center;
  padding:10px 12px 10px 18px;border-radius:20px;background:rgba(255,255,255,.72);backdrop-filter:blur(22px) saturate(1.6);-webkit-backdrop-filter:blur(22px) saturate(1.6);
  border:1px solid rgba(255,255,255,.85);box-shadow:0 18px 50px -18px rgba(30,40,90,.45);transition:transform .32s cubic-bezier(.2,.9,.25,1.15),opacity .2s;width:max-content;max-width:calc(100vw - 32px)}
.selbar .btn{white-space:nowrap}
#pg-akun:has(.selbar.show) .tfoot{margin-bottom:76px}
.selbar.show{transform:translate(-50%,0);opacity:1}
.selbar b{font-size:14px;margin-right:6px;white-space:nowrap}
html[data-theme=dark] .selbar{background:rgba(22,26,52,.78);border-color:rgba(255,255,255,.12)}
html[data-theme=dark] .ck input{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.28)}
.dellist{max-height:180px;overflow:auto;margin:4px 0 6px;padding:0;list-style:none}
.dellist li{padding:6px 2px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:10px;font-size:13.5px}
.dellist li small{color:var(--muted)}
.ry-p{grid-template-columns:minmax(200px,2.2fr) 110px 120px minmax(150px,1.3fr) 110px}
.ry-p .rate{font-weight:700;color:var(--ink)}
#ryPs{margin-bottom:28px}
@media (max-width:1120px){.ry-p{grid-template-columns:minmax(160px,2fr) 100px minmax(130px,1.3fr) 100px}.ry-p .c-roy{display:none}}
.ry-d .who b{font-weight:600}
.albums{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:18px;margin-bottom:18px}
.alb{padding:12px 12px 14px;cursor:pointer;transition:transform .15s,box-shadow .15s;display:flex;flex-direction:column;min-width:0}
.alb:hover{transform:translateY(-3px);box-shadow:var(--shadow-hi)}
.alb .art{position:relative;aspect-ratio:1;border-radius:14px;overflow:hidden;margin-bottom:12px;background:var(--soft2)}
.alb .art img,.alb .art span{width:100%;height:100%;object-fit:cover;display:grid;place-items:center;color:#fff;font-size:44px;font-weight:700}
.alb .art em{position:absolute;left:8px;bottom:8px;font-style:normal;font-size:11px;font-weight:700;background:rgba(20,26,51,.72);color:#fff;border-radius:999px;padding:3px 9px;backdrop-filter:blur(4px)}
.alb>b{font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.alb>small{color:var(--dim);font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.alb .meta{display:flex;justify-content:space-between;align-items:center;margin-top:10px;font-size:12px;color:var(--muted)}
.alb .meta b{color:var(--ink);font-size:13px}
.alb .acct{margin-top:8px;font-size:11.5px;color:var(--accent-ink);background:var(--accent-soft);border-radius:999px;padding:2px 9px;align-self:flex-start;max-width:100%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media (max-width:1120px){.ry-d{grid-template-columns:minmax(180px,2fr) minmax(120px,1.3fr) 64px 100px}.c-dl{display:none}}
@media (max-width:1380px){.ak-grid{grid-template-columns:30px 34px minmax(200px,2.3fr) 118px minmax(120px,1.3fr) 96px 64px minmax(120px,1.25fr) 96px}.c-art,.c-hp{display:none}}
@media (max-width:1120px){.ak-grid{grid-template-columns:30px minmax(190px,2fr) 112px minmax(110px,1.2fr) minmax(110px,1.2fr)}.c-no,.c-lis,.c-song,.c-spark{display:none}
  .lg-grid{grid-template-columns:minmax(220px,3fr) minmax(120px,1.4fr) 110px 90px}.c-rel{display:none}}
@media (max-width:1240px){#reload{padding:0 11px}#reload .lbl{display:none}}
@media (max-width:1180px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.two{grid-template-columns:1fr}}
@media (max-width:860px){
  body{overflow:auto}.app{flex-direction:column;height:auto;padding:12px;gap:14px}
  .side{width:auto;border-radius:20px;padding:14px}.nav{flex-direction:row;overflow-x:auto}.nav button{width:auto;white-space:nowrap}
  .navlabel,.side-foot,.nav .soon{display:none}.brand{padding-bottom:10px}
  .main{overflow:visible;padding:0}.halves{grid-template-columns:1fr}.minis{grid-template-columns:1fr 1fr 1fr}
  h1{font-size:30px}
}
@media (max-width:520px){.kpis{grid-template-columns:1fr}.minis{grid-template-columns:1fr}}

.nt{display:grid;grid-template-columns:12px 40px minmax(0,1fr) 130px;align-items:start;gap:12px;padding:14px 16px;border-bottom:1px solid var(--line2);cursor:pointer;transition:background .12s}
.nt:last-child{border-bottom:0}
.nt:hover{background:#f8f9fe}
.nt .ud{width:9px;height:9px;border-radius:50%;background:var(--accent);margin-top:15px;box-shadow:0 0 0 4px var(--accent-soft)}
.nt.read .ud{background:transparent;box-shadow:none}
.nt .av{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;color:#fff;font-weight:700}
.nt b{display:block;font-weight:680;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.nt.read b{font-weight:560;color:var(--ink2)}
.nt p{margin:3px 0 0;color:var(--dim);font-size:13px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.nt small{color:var(--muted);font-size:12px}
.nt .when{text-align:right;color:var(--muted);font-size:12px;white-space:nowrap;padding-top:2px}
.cp-grid{grid-template-columns:30px minmax(200px,2.2fr) minmax(130px,1.4fr) 64px 110px 96px 104px}
.legend.wrap{flex-wrap:wrap;row-gap:6px}
.setgrid{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:18px;margin-bottom:18px;align-items:start}
.sets{display:flex;flex-direction:column}
.set{display:flex;align-items:center;gap:14px;padding:13px 0;border-bottom:1px solid var(--line2)}
.set:last-child{border-bottom:0}
.set .tx{flex:1;min-width:0}
.set .tx b{display:block;font-weight:620;font-size:13.5px}
.set .tx small{display:block;color:var(--muted);font-size:12.5px;margin-top:2px}
.sw{position:relative;width:44px;height:26px;flex:none;cursor:pointer}
.sw input{position:absolute;opacity:0;width:100%;height:100%;margin:0;cursor:pointer;z-index:1}
.sw i{position:absolute;inset:0;border-radius:999px;background:#d7dbee;transition:background .18s}
.sw i:after{content:"";position:absolute;top:3px;left:3px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(20,26,51,.25);transition:transform .18s}
.sw input:checked+i{background:var(--accent)}
.sw input:checked+i:after{transform:translateX(18px)}
.sw input:focus-visible+i{outline:2px solid var(--accent);outline-offset:2px}
.set select{border:0;background:var(--soft);border-radius:999px;padding:7px 12px;font:inherit;font-weight:600;color:var(--ink);cursor:pointer;outline:none}
.kv{display:grid;grid-template-columns:auto 1fr;gap:10px 18px;font-size:13.5px}
.kv span{color:var(--muted)}
.kv b{font-weight:620;text-align:right;word-break:break-all}
.dist{display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid var(--line2)}
.dist:last-child{border-bottom:0}
.dist .tx{flex:1;min-width:0}
.dist .tx b{display:block;font-weight:620;font-size:13.5px}
.dist .tx small{display:block;color:var(--muted);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lg2{grid-template-columns:110px 112px minmax(160px,1fr) minmax(0,2fr)}
.lg2 .note{color:var(--dim);font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media (max-width:1180px){.setgrid{grid-template-columns:1fr}}
@media (max-width:1120px){.cp-grid{grid-template-columns:minmax(180px,2fr) minmax(120px,1.4fr) 100px 90px}.c-cprank,.c-cpsh,.c-cpsp{display:none}
  .lg2{grid-template-columns:100px 104px minmax(0,1fr)}.lg2 .note{display:none}}
@media (max-width:720px){.nt{grid-template-columns:12px 40px minmax(0,1fr)}.nt .when{display:none}}

/* ---------- streams harian (4.40.0) */
.hr-wrap{overflow:auto;max-height:calc(100vh - 330px);min-height:240px;margin:0 6px;border-radius:14px;border:1px solid var(--line2)}
.hr{border-collapse:separate;border-spacing:0;width:100%;font-size:13px;font-variant-numeric:tabular-nums}
.hr th,.hr td{padding:9px 14px;text-align:right;white-space:nowrap;border-bottom:1px solid var(--line2)}
.hr thead th{position:sticky;top:0;z-index:2;background:#f4f5fd;color:var(--dim);font-size:11.5px;font-weight:700;letter-spacing:.3px}
.hr thead th .sw2{display:inline-block;width:8px;height:8px;border-radius:3px;margin-right:6px;vertical-align:1px}
.hr th:first-child,.hr td:first-child{position:sticky;left:0;z-index:1;text-align:left;background:var(--panel);box-shadow:1px 0 0 var(--line2)}
.hr thead th:first-child{z-index:3;background:#f4f5fd}
.hr td.na{color:#c3c7dc}
.hr td.tot,.hr th.tot{font-weight:700;background:#fafbff}
.hr tbody tr:hover td{background:#f7f8ff}
.hr tbody tr.we td:first-child{color:var(--accent-ink)}
.hr tfoot td{position:sticky;bottom:0;background:#eef0fb;font-weight:750;border-bottom:0;z-index:1}
.hr tfoot td:first-child{z-index:2;background:#eef0fb}
.hr .lbl-art{max-width:180px;overflow:hidden;text-overflow:ellipsis;display:inline-block;vertical-align:bottom}

/* ---------- aksi (4.39.0): sinkron, unggah, tambah/edit akun */
.btn.ghost{background:var(--soft);box-shadow:none}
.btn.ghost:hover{background:var(--soft2);box-shadow:none}
.btn.danger{background:var(--red-soft);color:var(--red-ink);box-shadow:none}
.btn:disabled{opacity:.55;pointer-events:none}
.btn .spin{animation:spin 1s linear infinite;display:inline-flex}
@keyframes spin{to{transform:rotate(360deg)}}
.syncbar{display:none;align-items:center;gap:16px;padding:14px 18px;margin:-8px 0 22px;flex-wrap:wrap}
.syncbar.show{display:flex}
.syncbar .sbic{width:40px;height:40px;border-radius:13px;display:grid;place-items:center;flex:none;background:var(--accent-soft);color:var(--accent)}
.syncbar.done .sbic{background:var(--green-soft);color:var(--green)}
.syncbar.warn .sbic{background:var(--amber-soft);color:var(--amber-ink)}
.syncbar .sbt{flex:1;min-width:220px}
.syncbar .sbt b{display:block;font-size:14px}
.syncbar .sbt small{color:var(--muted);font-size:12.5px}
.pbar{height:6px;border-radius:6px;background:var(--soft2);overflow:hidden;margin-top:8px}
.pbar i{display:block;height:100%;border-radius:6px;background:linear-gradient(90deg,var(--accent2),var(--accent));transition:width .6s}
.pbar.ind i{width:30%!important;animation:ind 1.4s ease-in-out infinite}
@keyframes ind{0%{transform:translateX(-100%)}100%{transform:translateX(340%)}}
.mh{display:flex;align-items:center;gap:12px;margin-bottom:6px;padding-right:40px}
.mh h3{margin:0;font-size:19px}
.mh p{margin:2px 0 0;color:var(--muted);font-size:13px}
.form{display:grid;gap:14px;margin-top:16px}
.form .g2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.form .g3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.fld{display:flex;flex-direction:column;gap:6px;font-size:12.5px;font-weight:620;color:var(--dim);min-width:0}
.fld input,.fld select{height:42px;border:1px solid var(--line);border-radius:12px;padding:0 12px;font:inherit;font-size:14px;
  font-weight:500;color:var(--ink);background:var(--panel);outline:none;width:100%;transition:border-color .12s,box-shadow .12s}
.fld input:focus,.fld select:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
.fld small{font-weight:500;color:var(--muted);font-size:12px}
.ferr{color:var(--red);font-size:13px;min-height:18px;margin-top:10px}
.rsopts{display:grid;gap:10px;margin-top:16px}
.rsopt{display:flex;gap:12px;align-items:flex-start;padding:14px 16px;border:1.5px solid var(--line);border-radius:14px;cursor:pointer;transition:border-color .2s,background .2s}
.rsopt input{margin-top:3px;accent-color:#d23a3a}.rsopt b{display:block;font-size:14px}
.rsopt small{display:block;color:var(--dim);font-size:12.5px;line-height:1.45;margin-top:3px}
.rsopt em{display:inline-block;margin-top:6px;font-style:normal;font-size:12px;font-weight:600;color:var(--red-ink)}
.rsopt.on{border-color:#e48888;background:var(--red-soft)}
.mact{display:flex;justify-content:flex-end;align-items:center;gap:10px;margin-top:8px;flex-wrap:wrap}
.mact .spacer{flex:1}
.facts{display:grid;gap:8px;margin-top:16px;background:var(--soft);border-radius:14px;padding:14px 16px;font-size:13px;color:var(--ink2)}
.facts div{display:flex;gap:10px;align-items:flex-start}
.facts span{color:var(--accent);flex:none;margin-top:1px}
.acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px;padding-top:16px;border-top:1px solid var(--line2)}
@media (max-width:1240px){#upBtn .lbl{display:none}#upBtn{padding:0 11px}}
@media (max-width:620px){.form .g2,.form .g3{grid-template-columns:1fr}}

/* ---------- 4.41.0: tampilan kaca (liquid glass) + animasi */
:root{--glass:rgba(255,255,255,.56);--glass2:rgba(255,255,255,.72);--glass-line:rgba(255,255,255,.78);
  --glass-blur:saturate(185%) blur(24px);--ease:cubic-bezier(.2,.8,.2,1);--spring:cubic-bezier(.3,1.3,.45,1)}
body{background:#e8ebf7}
.bgfx{position:fixed;inset:0;z-index:0;overflow:hidden;pointer-events:none}
.bgfx i{position:absolute;border-radius:50%;filter:blur(80px);opacity:.6}
.bgfx i:nth-child(1){width:52vw;height:52vw;left:-12vw;top:-18vw;background:#a4afff}
.bgfx i:nth-child(2){width:40vw;height:40vw;right:-12vw;top:8vh;background:#8fe6da}
.bgfx i:nth-child(3){width:38vw;height:38vw;left:28vw;bottom:-20vw;background:#ffd0b5}
.bgfx i:nth-child(4){width:26vw;height:26vw;right:18vw;bottom:-6vw;background:#e7b8ff;opacity:.4}
.app{position:relative;z-index:1}
.card,.crumb,.ctl:not(.flat),.btn:not(.primary):not(.danger){background:var(--glass);
  -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur);border:1px solid var(--glass-line);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.9),inset 0 -1px 0 rgba(255,255,255,.25),0 1px 2px rgba(22,28,66,.04),0 14px 34px -18px rgba(22,28,66,.26)}
.card{border-radius:24px;transition:transform .25s var(--ease),box-shadow .25s var(--ease)}
.card::before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;z-index:-1;
  background:linear-gradient(160deg,rgba(255,255,255,.55) 0%,rgba(255,255,255,0) 38%)}
.side{background:linear-gradient(180deg,rgba(38,50,124,.84) 0%,rgba(27,36,92,.88) 60%,rgba(22,30,76,.92) 100%);
  -webkit-backdrop-filter:saturate(170%) blur(30px);backdrop-filter:saturate(170%) blur(30px);
  border:1px solid rgba(255,255,255,.16);box-shadow:inset 0 1px 0 rgba(255,255,255,.18),0 24px 48px -26px rgba(20,26,70,.7)}
.seg,.search,.ctl.flat{background:rgba(255,255,255,.46);border:1px solid rgba(255,255,255,.62)}
.ctl.flat select,.ctl select{background:rgba(255,255,255,.8)}
.seg{position:relative}
.seg button{transition:background .25s var(--ease),color .2s,box-shadow .25s var(--ease),transform .15s}
.seg button.on{background:rgba(255,255,255,.96)}
.tr.r:hover{background:rgba(255,255,255,.6)}
.tr.h{border-bottom-color:rgba(20,26,70,.08)}
.tr.r{border-bottom-color:rgba(20,26,70,.05)}
.veil{background:rgba(20,26,51,.22);-webkit-backdrop-filter:blur(12px) saturate(140%);backdrop-filter:blur(12px) saturate(140%)}
.modal{background:rgba(255,255,255,.8)}
.toast{background:rgba(20,26,51,.82);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px)}
.tip{background:rgba(20,26,51,.88);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.main::-webkit-scrollbar-thumb{background:rgba(120,130,180,.35);border-color:transparent;background-clip:padding-box}
.btn:active,.seg button:active,.nav button:active,.pagetabs a:active{transform:scale(.96)}
.acc:hover,.og:hover,.dcard:hover{transform:translateY(-3px)}
/* animasi */
@keyframes rise{from{opacity:0;transform:translateY(16px) scale(.985)}to{opacity:1;transform:none}}
@keyframes pop{from{opacity:0;transform:scale(.93) translateY(12px)}to{opacity:1;transform:none}}
@keyframes fadein{from{opacity:0}to{opacity:1}}
@keyframes newrow{0%,60%{background:color-mix(in srgb,var(--accent) 22%,transparent)}100%{background:transparent}}
.tr.r.newrow{animation:newrow 4s ease-out;box-shadow:inset 3px 0 0 var(--accent)}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.page.enter .hero,.page.enter .card{animation:rise .55s var(--ease) both;animation-delay:calc(var(--d,0) * 40ms)}
.veil.show{animation:fadein .22s ease both}
.veil.show .modal{animation:pop .36s var(--spring) both}
.mbar i,.bar i,.hbar i{transform-origin:left;animation:grow .7s var(--ease) both}
.nav{position:relative}
.nav .pill{position:absolute;left:0;right:0;top:0;border-radius:999px;background:#fff;
  box-shadow:0 8px 18px -10px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.9);opacity:0;pointer-events:none;
  transition:transform .45s var(--spring),height .3s var(--ease),opacity .25s}
.nav button{position:relative;z-index:1}
.nav button.on{background:transparent;box-shadow:none}
.nav button .ic{transition:background .3s,color .3s}
.navlabel{padding-top:16px}
.side{overflow-y:auto;scrollbar-width:none}
.side::-webkit-scrollbar{display:none}
.brand{padding-bottom:14px}
.navlabel{padding:12px 12px 4px}
.nav button{padding:4px 10px 4px 6px;font-size:13.5px;gap:11px}
.nav button .ic{width:30px;height:30px}
.sidecard{padding:10px 14px}
.sidecard b{font-size:16px}
.side-foot{padding-top:12px}
.og .mets b{font-size:13px}
.an-grid>.num:last-child{display:flex;flex-wrap:wrap;gap:4px;justify-content:flex-end;white-space:normal}
/* tab Katalog (Lagu | Rilisan) */
.pagetabs{display:inline-flex;gap:2px;padding:4px;border-radius:999px;background:rgba(255,255,255,.5);border:1px solid rgba(255,255,255,.7);
  -webkit-backdrop-filter:var(--glass-blur);backdrop-filter:var(--glass-blur);margin-bottom:14px}
.pagetabs a{padding:7px 18px;border-radius:999px;font-weight:650;font-size:13.5px;color:var(--dim);text-decoration:none;transition:all .25s var(--ease)}
.pagetabs a.on{background:#fff;color:var(--ink);box-shadow:0 4px 12px -6px rgba(22,28,66,.3)}
/* halaman kelola */
.hbar{height:8px;border-radius:8px;background:rgba(20,26,70,.07);overflow:hidden;display:flex}
.hbar i{display:block;height:100%}
.legend2{display:flex;flex-wrap:wrap;gap:8px 16px;margin-top:12px;font-size:12.5px;color:var(--dim)}
.legend2 span{display:inline-flex;align-items:center;gap:6px}
.legend2 i{width:9px;height:9px;border-radius:3px;display:inline-block}
.pct{display:flex;align-items:center;gap:8px;justify-content:flex-end}
.pct .hbar{width:70px;height:6px}
.an-grid{grid-template-columns:minmax(200px,2fr) 128px 128px minmax(160px,1.6fr) 120px}
.an-acc{display:flex;align-items:center;gap:12px;padding:14px 14px 8px;border-top:1px solid rgba(20,26,70,.07)}
.an-acc:first-of-type{border-top:0}
.an-acc b{font-size:14.5px}
.an-acc small{color:var(--muted);font-size:12px}
.inv-grid{grid-template-columns:minmax(220px,2.2fr) 110px 90px 90px 96px}
.cat-grid{grid-template-columns:minmax(200px,2fr) 90px 120px 80px minmax(140px,1.4fr) 150px}
.dist-grid{grid-template-columns:minmax(200px,1.6fr) 90px 80px minmax(200px,2fr) 210px}
.stepper{display:flex;align-items:center;gap:8px}
.stepper button{width:34px;height:34px;border-radius:12px;background:rgba(255,255,255,.75);font-size:18px;font-weight:700;box-shadow:0 1px 2px rgba(22,28,66,.08)}
.stepper input{width:100%;min-width:0;height:38px;border-radius:12px;border:1px solid var(--line);background:rgba(255,255,255,.85);
  text-align:center;font:inherit;font-size:18px;font-weight:700;color:var(--ink);outline:none}
.stepper input:focus{border-color:var(--accent)}
.invbox{padding:14px;border-radius:18px;background:rgba(255,255,255,.45);border:1px solid rgba(255,255,255,.7)}
.invbox b{display:flex;align-items:center;gap:8px;font-size:14px}
.invbox small{display:block;color:var(--muted);font-size:12px;margin:2px 0 10px}
.dot2{width:9px;height:9px;border-radius:50%;display:inline-block;flex:none}
.owners{grid-template-columns:repeat(auto-fill,minmax(320px,1fr));margin-bottom:28px}
.og{padding:18px;display:flex;flex-direction:column;gap:12px}
.og .top{display:flex;align-items:center;gap:12px}
.og .top .nm{flex:1;min-width:0}
.og .top .nm b{display:block;font-size:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.og .top .nm small{color:var(--muted);font-size:12px}
.og .mets{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.1fr) minmax(0,1.1fr);gap:8px}
.og .mets .ml b{font-size:12.5px;letter-spacing:-.2px}
.og .mets .ml b+b{margin-top:1px}
.og .mets div{background:rgba(255,255,255,.45);border:1px solid rgba(255,255,255,.65);border-radius:14px;padding:9px 10px;min-width:0}
.og .mets small{display:block;color:var(--muted);font-size:11px;font-weight:650;letter-spacing:.4px;text-transform:uppercase}
.og .mets b{display:block;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:2px}
.og .list{display:flex;flex-direction:column;gap:2px;max-height:220px;overflow:auto}
.og .li{display:flex;align-items:center;gap:10px;padding:6px 6px;border-radius:10px;font-size:13px}
.og .li:hover{background:rgba(255,255,255,.55)}
.og .li span{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.og .li small{color:var(--muted)}
.og .li.open{cursor:pointer}
.og .li .amt{flex:none;display:flex;flex-direction:column;align-items:flex-end;line-height:1.2;text-align:right}
.og .li .amt b{font-size:12.5px;font-weight:650;white-space:nowrap}
.og .li .amt b.na{color:var(--muted);font-weight:500}
.og .li .amt small{font-size:11px;white-space:nowrap}
.og .li .balbtn{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:5px;border-radius:8px;padding:1px 5px;margin-right:-5px;font-size:12.5px;font-weight:650;white-space:nowrap}
.og .li .balbtn.na{color:var(--muted);font-weight:500}
.og .li .balbtn i{display:flex;opacity:0;color:var(--accent);transition:opacity .15s}
.og .li .balbtn:hover,.og .li .balbtn:focus-visible{background:color-mix(in srgb,var(--accent) 14%,transparent)}
.og .li .balbtn:hover i,.og .li .balbtn:focus-visible i{opacity:1}
.og .li .go{opacity:0;color:var(--accent);display:flex;transition:opacity .15s}
.og .li.open:hover .go{opacity:1}
.iconbtn{width:30px;height:30px;border-radius:10px;display:inline-grid;place-items:center;color:var(--dim);flex:none}
.iconbtn:hover{background:rgba(255,255,255,.75);color:var(--ink)}
.iconbtn.del:hover{color:var(--red)}
.tagx{display:inline-flex;align-items:center;gap:4px;font-size:11.5px;font-weight:650;border-radius:999px;padding:2px 9px;background:var(--accent-soft);color:var(--accent-ink)}
.tagx.green{background:var(--green-soft);color:var(--green)}
.tagx.gray{background:var(--soft2);color:var(--dim)}
.checklist{display:flex;flex-direction:column;gap:2px;max-height:320px;overflow:auto;border:1px solid var(--line);border-radius:14px;padding:6px;background:rgba(255,255,255,.6)}
.checklist label{display:flex;align-items:center;gap:10px;padding:7px 8px;border-radius:10px;cursor:pointer;font-size:13.5px}
.checklist label:hover{background:var(--soft)}
.checklist small{color:var(--muted);margin-left:auto;font-size:12px}
.incgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:14px}
.inctile{padding:14px 16px;border-radius:18px;background:rgba(255,255,255,.5);border:1px solid rgba(255,255,255,.75)}
.inctile small{display:block;color:var(--muted);font-size:12px;font-weight:600}
.inctile b{display:block;font-size:22px;letter-spacing:-.4px;margin-top:4px}
.inctile span{display:block;color:var(--dim);font-size:12px;margin-top:2px}
@media (max-width:1180px){.an-grid{grid-template-columns:minmax(170px,2fr) 110px 110px 110px}.c-top{display:none}
  .cat-grid{grid-template-columns:minmax(170px,2fr) 80px 110px minmax(120px,1.4fr) 140px}.c-hp2{display:none}
  .dist-grid{grid-template-columns:minmax(170px,1.6fr) 80px minmax(160px,2fr) 200px}.c-hp3{display:none}}
/* ---------- 4.42.0: kaca lebih terasa, animasi grafik, ikon duotone */
:root{--glass:rgba(255,255,255,.40);--glass-line:rgba(255,255,255,.72);--glass-blur:saturate(210%) blur(30px)}
body{background:#e2e6f6}
.bgfx i{opacity:.78}
.bgfx i:nth-child(1){background:#97a3ff}
.bgfx i:nth-child(2){background:#79dccf}
.bgfx i:nth-child(3){background:#ffc29f}
.bgfx i:nth-child(4){background:#d7a3ff;opacity:.55}
.bgfx i:nth-child(5){width:34vw;height:34vw;left:34vw;top:14vh;background:#b9c8ff;opacity:.42}
.card,.crumb,.ctl:not(.flat),.btn:not(.primary):not(.danger){
  box-shadow:inset 0 1px 0 rgba(255,255,255,.95),inset 0 -1px 1px rgba(255,255,255,.35),inset 0 0 22px rgba(255,255,255,.18),
    0 1px 2px rgba(22,28,66,.05),0 22px 44px -24px rgba(30,40,110,.38)}
.card::before{background:radial-gradient(560px circle at var(--mx,18%) var(--my,-12%),rgba(255,255,255,.62),rgba(255,255,255,0) 44%),
  linear-gradient(160deg,rgba(255,255,255,.46) 0%,rgba(255,255,255,0) 34%)}
.card::after{content:"";position:absolute;inset:0;border-radius:inherit;padding:1.2px;pointer-events:none;
  background:linear-gradient(140deg,rgba(255,255,255,1),rgba(255,255,255,.25) 28%,rgba(255,255,255,0) 52%,rgba(255,255,255,.2) 78%,rgba(255,255,255,.8));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.card:hover{box-shadow:inset 0 1px 0 rgba(255,255,255,1),inset 0 -1px 1px rgba(255,255,255,.4),inset 0 0 26px rgba(255,255,255,.24),
  0 1px 2px rgba(22,28,66,.05),0 28px 52px -24px rgba(30,40,110,.45)}
.modal{background:rgba(255,255,255,.72)}
.btn.primary{background:linear-gradient(180deg,#7180f5 0%,#4f5fe6 55%,#4352d6 100%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.5),inset 0 -2px 6px rgba(25,25,110,.25),0 12px 24px -12px rgba(79,95,230,.85);
  transition:filter .2s,transform .15s,box-shadow .2s}
.btn.primary:hover{filter:brightness(1.07) saturate(1.05);box-shadow:inset 0 1px 0 rgba(255,255,255,.55),inset 0 -2px 6px rgba(25,25,110,.25),0 16px 30px -12px rgba(79,95,230,.95)}
.side{background:radial-gradient(130% 55% at 0% 0%,rgba(150,165,255,.26),rgba(150,165,255,0) 62%),
  radial-gradient(90% 40% at 100% 100%,rgba(20,184,166,.18),rgba(20,184,166,0) 60%),
  linear-gradient(180deg,rgba(38,50,124,.82) 0%,rgba(27,36,92,.86) 60%,rgba(22,30,76,.9) 100%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.22),inset 0 0 0 1px rgba(255,255,255,.06),0 26px 52px -26px rgba(20,26,70,.75)}
.nav .pill{background:linear-gradient(180deg,#fff,rgba(255,255,255,.9));box-shadow:0 10px 22px -10px rgba(0,0,0,.6),inset 0 1px 0 #fff,inset 0 -1px 0 rgba(79,95,230,.12)}
.nav button.on .ic{background:linear-gradient(140deg,#7d8bff,#4f5fe6);box-shadow:0 6px 12px -6px rgba(79,95,230,.9),inset 0 1px 0 rgba(255,255,255,.4)}
.badge{box-shadow:inset 0 1px 0 rgba(255,255,255,.85),inset 0 -1px 0 rgba(0,0,0,.03)}
.logo{background:none!important;box-shadow:0 8px 18px -8px rgba(79,95,230,.95);border-radius:12px;overflow:hidden}
.logo svg .w{transform-box:fill-box;transform-origin:center;animation:eqb 2.4s ease-in-out infinite}
.logo svg .w:nth-child(2){animation-delay:-.4s}.logo svg .w:nth-child(3){animation-delay:-.8s}.logo svg .w:nth-child(4){animation-delay:-1.2s}.logo svg .w:nth-child(5){animation-delay:-1.6s}
@keyframes eqb{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.55)}}
svg .duo{fill:currentColor;fill-opacity:.2;stroke:none}
/* animasi grafik */
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes areaIn{from{opacity:0;transform:scaleY(.4)}to{opacity:1;transform:none}}
@keyframes growY{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes ptIn{from{opacity:0;transform:scale(0)}to{opacity:1;transform:scale(1)}}
@keyframes sweep{from{stroke-dasharray:0 2000}}
svg.anim .ln{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.3s var(--ease) .1s forwards}
svg.anim .ar{transform-box:fill-box;transform-origin:bottom;animation:areaIn 1s var(--ease) .15s both}
svg .col{transform-box:view-box}
svg.anim .col{animation:growY .8s var(--spring) both;animation-delay:calc(var(--i,0) * 22ms)}
svg.anim .pt{transform-box:fill-box;transform-origin:center;animation:ptIn .45s var(--spring) both;animation-delay:calc(.75s + var(--i,0) * 35ms)}
svg.anim .arc{animation:sweep 1.2s var(--ease) both;animation-delay:calc(var(--i,0) * 90ms)}
svg .ln.glow{filter:drop-shadow(0 4px 6px color-mix(in srgb,var(--c) 45%,transparent))}
.vbar{transform-origin:bottom;animation:growY .7s var(--spring) both;animation-delay:calc(var(--i,0) * 30ms)}
.chart .hit:hover{fill:rgba(79,95,230,.05)}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
/* ---------- Studio unggah (4.42.0) */
.heroact{display:flex;gap:10px;flex-wrap:wrap}
.upnow{display:flex;align-items:center;gap:16px;padding:16px 18px;margin-bottom:18px;overflow:hidden}
.upnow .unic{width:48px;height:48px;border-radius:16px;display:grid;place-items:center;flex:none;background:var(--accent-soft);color:var(--accent)}
.upnow.busy .unic{background:linear-gradient(135deg,var(--accent),#8b5cf6);color:#fff;box-shadow:0 10px 24px -10px rgba(79,95,230,.8)}
.upnow.paused .unic{background:var(--amber-soft);color:var(--amber-ink)}
.upnow .unt{flex:1;min-width:0}
.upnow .unt b{display:block;font-size:15.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.upnow .unt small{display:block;color:var(--muted);font-size:12.5px;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.upnow .wave{display:flex;align-items:flex-end;gap:3px;height:22px;margin-left:4px}
.upnow .wave i{width:4px;border-radius:3px;background:var(--accent);animation:eq 1s ease-in-out infinite;opacity:.85}
.upnow .wave i:nth-child(2){animation-delay:-.2s}.upnow .wave i:nth-child(3){animation-delay:-.45s}.upnow .wave i:nth-child(4){animation-delay:-.7s}.upnow .wave i:nth-child(5){animation-delay:-.1s}
@keyframes eq{0%,100%{height:5px}50%{height:22px}}
.up-main{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(300px,1fr);gap:18px;align-items:start;margin-bottom:28px}
.up-main .tablecard{margin-bottom:0}
.up-side{display:flex;flex-direction:column;gap:18px;min-width:0}
.uq{display:grid;grid-template-columns:46px minmax(0,1fr) auto auto;gap:14px;align-items:center;padding:12px 14px;border-bottom:1px solid rgba(20,26,70,.05);transition:background .15s}
.uq:last-child{border-bottom:0}
.uq:hover{background:rgba(255,255,255,.55)}
.uq.cur{background:linear-gradient(90deg,rgba(79,95,230,.10),rgba(79,95,230,0) 70%)}
.uq .art{width:46px;height:46px;border-radius:14px;display:grid;place-items:center;color:#fff;position:relative;box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 6px 14px -8px rgba(20,26,70,.6)}
.uq .art .src{position:absolute;right:-5px;bottom:-5px;width:19px;height:19px;border-radius:7px;background:#fff;color:var(--dim);display:grid;place-items:center;box-shadow:0 2px 6px rgba(20,26,70,.18)}
.uq .tt{min-width:0}
.uq .tt b{display:block;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.uq .tt small{display:block;color:var(--muted);font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}
.uq .ua{display:flex;gap:4px;align-items:center}
.uq .umore{grid-column:2 / -1;font-size:12.5px;color:var(--dim)}
.uq .rep{white-space:pre-wrap;background:rgba(255,255,255,.55);border:1px solid rgba(255,255,255,.75);border-radius:12px;padding:10px 12px;max-height:180px;overflow:auto;font-size:12.5px;line-height:1.5;margin-bottom:8px}
.uq .facts2{display:flex;flex-wrap:wrap;gap:6px 14px;margin-bottom:10px;color:var(--muted)}
.uq .facts2 b{color:var(--ink);font-weight:620}
.st{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:680;border-radius:999px;padding:4px 10px;white-space:nowrap}
.st.wait{background:#e9f1fe;color:#2563c9}
.st.busy{background:var(--accent-soft);color:var(--accent-ink)}
.st.review{background:var(--green-soft);color:var(--green)}
.st.sent{background:#dcf5f1;color:#0f8a7c}
.st.attention{background:var(--amber-soft);color:var(--amber-ink)}
.st.other{background:var(--soft2);color:var(--dim)}
.iconbtn.play{color:var(--accent)}
.iconbtn.play:hover{background:var(--accent);color:#fff}
.logbox{max-height:300px;overflow:auto;font-size:12.5px;line-height:1.5;display:flex;flex-direction:column;gap:2px;margin:0 -4px}
.logbox .ln{display:grid;grid-template-columns:56px minmax(0,1fr);gap:8px;padding:3px 6px;border-radius:8px;animation:rise .35s var(--ease) both}
.logbox .ln span{color:var(--muted);font-variant-numeric:tabular-nums}
.logbox .ln p{margin:0;word-break:break-word}
.logbox .ln.go p{font-weight:650;color:var(--accent-ink)}
.logbox .ln.bad p{color:var(--amber-ink)}
.logbox .ln.ok p{color:var(--green)}
.up-log .ph{display:flex;align-items:flex-start;justify-content:space-between}
.set .num2{width:74px;height:34px;border:1px solid var(--line);border-radius:10px;text-align:center;font:inherit;font-weight:650;background:rgba(255,255,255,.85)}
.modal.wide{width:min(880px,100%)}
.hacts{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.lk{display:inline-flex;align-items:center;gap:4px;font-size:11.5px;font-weight:620;color:var(--accent);margin-top:4px}
.lk.bad{color:var(--red)}
.lbox{display:flex;align-items:center;gap:12px;margin-top:16px;padding:12px 14px;border-radius:14px;background:var(--soft)}
.lbox .lic{width:34px;height:34px;border-radius:11px;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent);flex:none}
.lbox.bad .lic{background:var(--red-soft);color:var(--red)}
.lbox .tx{flex:1;min-width:0}.lbox .tx b{display:block;font-size:13.5px}
.lbox .tx small{display:block;color:var(--muted);font-size:12px;overflow:hidden;text-overflow:ellipsis}
.pwrow{display:flex;gap:8px}.pwrow input{flex:1}
.lp-grid{display:grid;grid-template-columns:46px minmax(0,1.2fr) minmax(0,1.3fr);gap:12px;align-items:center}
.lp-grid .nm{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.lp-grid .nm small{display:block;color:var(--muted);font-size:11.5px;font-weight:500}
.lp-grid .err{color:var(--red);font-size:12.5px;font-weight:600}.lp-grid.bad b{color:var(--muted)}
#liPrev .tr{padding:9px 12px}
#liPrev{max-height:min(240px,30vh);overflow:auto;margin-top:14px;border:1px solid var(--line);border-radius:14px}
.lirow{display:flex;gap:10px;align-items:center;margin-top:10px;flex-wrap:wrap}
@media (max-width:700px){.lp-grid{grid-template-columns:30px minmax(0,1fr) minmax(0,1fr)}}
.ed-tabs{margin:14px 0 4px}
.ed-pane{display:none}
.ed-pane.on{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 16px;margin-top:14px;animation:fadein .25s ease both}
.ed-pane .full{grid-column:1 / -1}
.filepick{display:flex;gap:8px}
.filepick input{flex:1;min-width:0}
.filepick .btn{height:42px;flex:none}
.fld textarea{border:1px solid var(--line);border-radius:12px;padding:10px 12px;font:inherit;font-size:14px;resize:vertical;background:rgba(255,255,255,.85);outline:none}
.fld textarea:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-soft)}
.note2{font-size:12.5px;color:var(--dim);background:rgba(79,95,230,.06);border:1px solid rgba(79,95,230,.12);border-radius:14px;padding:10px 12px;line-height:1.5}
@media (max-width:1180px){.up-main{grid-template-columns:1fr}}
@media (max-width:720px){.ed-pane.on{grid-template-columns:1fr}.uq{grid-template-columns:40px minmax(0,1fr) auto}.uq .stc{display:none}}
.st .spin{animation:spin 1s linear infinite;display:inline-flex}
/* ---------- 4.48.0: mode gelap */
:root{color-scheme:light}
html[data-theme=dark]{color-scheme:dark;
  --bg:#0b0e1c; --panel:#161a30; --soft:#1b2040; --soft2:#232948; --line:#2b3156; --line2:#232846;
  --ink:#eef0ff; --ink2:#cdd1ee; --dim:#a7add0; --muted:#7f86ab;
  --accent:#8794ff; --accent2:#a1acff; --accent-soft:rgba(135,148,255,.17); --accent-ink:#c0c7ff;
  --green:#3fd394; --green-soft:rgba(63,211,148,.15); --red:#ff6d72; --red-soft:rgba(255,109,114,.15);
  --amber:#f3b648; --amber-soft:rgba(243,182,72,.16); --amber-ink:#f6c46b; --red-ink:#ff9195; --red-ink2:#ffb0b3;
  --shadow:0 1px 2px rgba(0,0,0,.35), 0 8px 24px -12px rgba(0,0,0,.6);
  --shadow-hi:0 2px 4px rgba(0,0,0,.4), 0 18px 36px -16px rgba(0,0,0,.7);
  --glass:rgba(26,31,60,.55); --glass2:rgba(30,36,70,.72); --glass-line:rgba(255,255,255,.09)}
html[data-theme=dark] body{background:#0a0d1a}
html[data-theme=dark] .bgfx i{opacity:.34}
html[data-theme=dark] .bgfx i:nth-child(1){background:#3c47c9}
html[data-theme=dark] .bgfx i:nth-child(2){background:#0f7f76}
html[data-theme=dark] .bgfx i:nth-child(3){background:#7a3a64}
html[data-theme=dark] .bgfx i:nth-child(4){background:#5b2c9e}
html[data-theme=dark] .bgfx i:nth-child(5){background:#24358f}
html[data-theme=dark] .card,html[data-theme=dark] .crumb,html[data-theme=dark] .ctl:not(.flat),html[data-theme=dark] .btn:not(.primary):not(.danger){
  box-shadow:inset 0 1px 0 rgba(255,255,255,.08),inset 0 0 22px rgba(255,255,255,.02),0 1px 2px rgba(0,0,0,.3),0 22px 44px -24px rgba(0,0,0,.75)}
html[data-theme=dark] .card:hover{box-shadow:inset 0 1px 0 rgba(255,255,255,.11),0 1px 2px rgba(0,0,0,.3),0 28px 52px -24px rgba(0,0,0,.85)}
html[data-theme=dark] .card::before{background:radial-gradient(560px circle at var(--mx,18%) var(--my,-12%),rgba(150,165,255,.10),rgba(150,165,255,0) 44%),
  linear-gradient(160deg,rgba(255,255,255,.05) 0%,rgba(255,255,255,0) 34%)}
html[data-theme=dark] .card::after{background:linear-gradient(140deg,rgba(255,255,255,.22),rgba(255,255,255,.04) 28%,rgba(255,255,255,0) 52%,rgba(255,255,255,.03) 78%,rgba(255,255,255,.14))}
html[data-theme=dark] .side{background:radial-gradient(130% 55% at 0% 0%,rgba(120,135,255,.20),rgba(120,135,255,0) 62%),
  radial-gradient(90% 40% at 100% 100%,rgba(20,184,166,.12),rgba(20,184,166,0) 60%),
  linear-gradient(180deg,rgba(22,27,58,.92) 0%,rgba(16,20,44,.94) 60%,rgba(12,15,34,.96) 100%);
  border-color:rgba(255,255,255,.07)}
html[data-theme=dark] .nav .pill{background:linear-gradient(180deg,rgba(135,148,255,.32),rgba(135,148,255,.2));box-shadow:inset 0 1px 0 rgba(255,255,255,.16),0 10px 22px -12px rgba(0,0,0,.8)}
html[data-theme=dark] .nav button.on{color:#fff}
html[data-theme=dark] .seg,html[data-theme=dark] .search,html[data-theme=dark] .ctl.flat,html[data-theme=dark] .pagetabs{background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.08)}
html[data-theme=dark] .seg button.on,html[data-theme=dark] .pagetabs a.on{background:rgba(135,148,255,.24);color:var(--ink);box-shadow:inset 0 1px 0 rgba(255,255,255,.1)}
html[data-theme=dark] .ctl.flat select,html[data-theme=dark] .ctl select,html[data-theme=dark] .fld input,html[data-theme=dark] .fld select,
html[data-theme=dark] .fld textarea,html[data-theme=dark] .stepper input,html[data-theme=dark] .set .num2{background:rgba(9,12,28,.55);color:var(--ink);border-color:var(--line)}
html[data-theme=dark] select option{background:#161a30;color:var(--ink)}
html[data-theme=dark] .stepper button{background:rgba(255,255,255,.08)}
html[data-theme=dark] .tr.r:hover,html[data-theme=dark] .nt:hover,html[data-theme=dark] .og .li:hover,html[data-theme=dark] .uq:hover{background:rgba(255,255,255,.05)}
html[data-theme=dark] .tr.h{border-bottom-color:rgba(255,255,255,.08)}
html[data-theme=dark] .tr.r,html[data-theme=dark] .uq{border-bottom-color:rgba(255,255,255,.05)}
html[data-theme=dark] .iconbtn:hover{background:rgba(255,255,255,.09)}
html[data-theme=dark] .invbox,html[data-theme=dark] .og .mets div,html[data-theme=dark] .inctile,html[data-theme=dark] .uq .rep,html[data-theme=dark] .checklist{background:rgba(255,255,255,.04);border-color:rgba(255,255,255,.08)}
html[data-theme=dark] .uq .art .src{background:#232948}
html[data-theme=dark] .modal{background:rgba(22,26,48,.86);border-color:rgba(255,255,255,.08)}
html[data-theme=dark] .veil{background:rgba(2,4,12,.5)}
html[data-theme=dark] .toast,html[data-theme=dark] .tip{background:rgba(40,46,84,.94);border:1px solid rgba(255,255,255,.08)}
html[data-theme=dark] .hr thead th,html[data-theme=dark] .hr thead th:first-child{background:#1b2040}
html[data-theme=dark] .hr td.tot,html[data-theme=dark] .hr th.tot{background:rgba(255,255,255,.03)}
html[data-theme=dark] .hr tbody tr:hover td{background:rgba(255,255,255,.05)}
html[data-theme=dark] .hr tfoot td,html[data-theme=dark] .hr tfoot td:first-child{background:#20264a}
html[data-theme=dark] .hr td.na{color:#4a5178}
html[data-theme=dark] .sw i{background:#343b63}
html[data-theme=dark] .hbar{background:rgba(255,255,255,.07)}
html[data-theme=dark] .main::-webkit-scrollbar-thumb{background:rgba(160,170,220,.25)}
html[data-theme=dark] .st.wait{background:rgba(59,130,246,.16);color:#8db8ff}
html[data-theme=dark] .st.sent{background:rgba(20,184,166,.16);color:#5fe0cf}
html[data-theme=dark] .note2{background:rgba(135,148,255,.08);border-color:rgba(135,148,255,.16)}
html[data-theme=dark] .badge{box-shadow:inset 0 1px 0 rgba(255,255,255,.08);background:color-mix(in srgb,currentColor 18%,transparent)!important}
html[data-theme=dark] .skel{background:linear-gradient(90deg,rgba(255,255,255,.04),rgba(255,255,255,.09),rgba(255,255,255,.04));background-size:200% 100%}
html[data-theme=dark] svg [stroke="#eef0f7"],html[data-theme=dark] svg [stroke="#eceef8"]{stroke:rgba(255,255,255,.08)}
html[data-theme=dark] svg [stroke="#c9cee6"]{stroke:rgba(255,255,255,.25)}
html[data-theme=dark] svg [fill="#9298b5"]{fill:var(--muted)}
html[data-theme=dark] svg circle[fill="#fff"]{fill:var(--panel)}
html[data-theme=dark] .chart .hit:hover{fill:rgba(135,148,255,.08)}
/* tombol tema */
#themeBtn{width:40px;padding:0;justify-content:center}
#themeBtn svg{transition:transform .5s var(--spring)}
#themeBtn:hover svg{transform:rotate(-20deg) scale(1.08)}
html.theming,html.theming *,html.theming *::before,html.theming *::after{transition:background-color .35s ease,color .35s ease,border-color .35s ease,fill .35s ease,stroke .35s ease!important}
.thopts{display:inline-flex}
.anwhy{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:14px 18px;margin:-12px 0 22px}
.anwhy>span{display:flex;flex-wrap:wrap;gap:6px;flex:1;min-width:0}
.anwhy .btn{height:34px}
/* 4.48.0: KPI 5 kolom (saldo Rupiah + Dolar) */
.kpis.k5{grid-template-columns:repeat(5,minmax(0,1fr))}
.acc{container-type:inline-size}
.ring svg{width:100%;height:100%}
.stat span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@container (max-width:290px){.acc .mid{gap:12px}.acc .ring{width:78px;height:78px}.acc .ring .c b{font-size:16px}.acc .stat{font-size:12.5px;gap:6px}.acc .stat b{max-width:96px}}
@media (max-width:1380px){.kpis.k5{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:820px){.kpis.k5{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:520px){.kpis.k5{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="bgfx"><i></i><i></i><i></i><i></i><i></i></div>
<div class="app">
  <aside class="side">
    <div class="brand">
      <div class="logo" id="logo"></div>
      <div><b>Dashboard Distributor</b><small id="distName">SoundOn</small></div>
    </div>
    <div class="navlabel">Menu</div>
    <nav class="nav" id="nav"></nav>
    <div class="navlabel">Kelola</div>
    <nav class="nav" id="nav3"></nav>
    <div class="navlabel">Lainnya</div>
    <nav class="nav" id="nav2"></nav>
    <div class="side-foot">
      <div class="sidecard">
        <div class="row">
          <div><b id="sAcc">—</b><small>Akun</small></div>
          <div style="text-align:right"><b class="ok" id="sSync">—</b><small>Tersinkron</small></div>
        </div>
      </div>
      <div class="ver"><span>Dashboard Distributor</span><span id="ver"></span></div>
    </div>
  </aside>

  <main class="main" id="main">
    <div class="topbar">
      <div class="crumb"><span id="crumbDist">SoundOn</span><span>›</span><b id="crumbPage">Ringkasan</b></div>
      <div class="live"><span class="dot"></span><span id="liveText">Memuat data…</span></div>
      <div class="spacer"></div>
      <label class="ctl" id="monthCtl">Bulan <select id="month"></select></label>
      <button class="btn" id="themeBtn" title="Ganti mode terang / gelap" aria-label="Ganti mode terang / gelap"></button>
      <button class="btn" id="reload" title="Muat ulang data"></button>
      <button class="btn" id="upBtn" title="Buka Studio unggah"></button>
      <button class="btn primary" id="syncBtn" title="Sinkron data dari SoundOn"></button>
    </div>

    <div class="card syncbar" id="syncbar"></div>
    <div class="err" id="err"></div>

    <div class="page" id="pg-ringkasan">
    <section class="hero">
      <div>
        <h1 id="title">Akun SoundOn <em>sekilas</em></h1>
        <div class="sub" id="sub">&nbsp;</div>
      </div>
      <div id="heroChips" style="display:flex;gap:8px;flex-wrap:wrap"></div>
    </section>

    <section class="grid kpis k5" id="kpis"></section>

    <div class="sechead">
      <div><h2>Akun <em>Anda</em></h2><p id="accSub">&nbsp;</p></div>
      <button class="link" id="ovAdd">＋ Tambah akun</button>
    </div>
    <section class="grid accs" id="accs"></section>
    <div class="more" id="more"></div>

    <section class="grid two">
      <div class="card panel">
        <div class="ph">
          <div><h3>Tren streams</h3><small>6 bulan terakhir · total per bulan</small></div>
          <div class="legend" id="trendLegend"></div>
        </div>
        <div class="big" id="trendBig">—</div>
        <svg class="chart" id="trend"></svg>
      </div>
      <div class="card panel">
        <div class="ph"><div><h3>Per toko</h3><small id="storeSub">&nbsp;</small></div></div>
        <div id="stores"></div>
      </div>
    </section>

    <section class="grid halves">
      <div class="card panel">
        <div class="ph"><div><h3>TikTok</h3><small>Bulan yang dipilih</small></div></div>
        <div class="grid minis" id="tiktok"></div>
      </div>
      <div class="card panel">
        <div class="ph"><div><h3>Penghasilan</h3><small id="earnSub">&nbsp;</small></div></div>
        <div class="grid minis" id="earn" style="grid-template-columns:repeat(2,minmax(0,1fr))"></div>
      </div>
    </section>

    <section class="grid halves">
      <div class="card panel">
        <div class="ph"><div><h3>Lagu teratas</h3><small id="songSub">&nbsp;</small></div></div>
        <div class="rows" id="songs"></div>
      </div>
      <div class="card panel">
        <div class="ph"><div><h3>Negara teratas</h3><small id="ctySub">&nbsp;</small></div></div>
        <div class="rows" id="countries"></div>
      </div>
    </section>
    </div>

    <div class="page" id="pg-akun" hidden>
      <section class="hero">
        <div><h1>Akun <em>Anda</em></h1><div class="sub" id="akSub">&nbsp;</div></div>
        <div class="hacts"><button class="btn ghost" id="akLogin"></button><button class="btn" id="akLoginAll"></button>
          <button class="btn primary" id="akAdd"></button></div>
      </section>
      <section class="grid kpis k5" id="akKpis"></section>
      <div class="card tablecard">
        <div class="toolbar">
          <label class="search"><span id="akQi"></span><input id="akQ" placeholder="Cari nama atau ID akun…" autocomplete="off"></label>
          <div class="seg" id="akCats"></div>
          <label class="ctl flat" id="akOwnerCtl" style="display:none">Pemilik <select id="akOwner"></select></label>
          <div class="spacer"></div>
          <label class="ctl flat">Urutkan <select id="akSort">
            <option value="streams">Streams terbanyak</option><option value="streams_asc">Streams tersedikit</option>
            <option value="listeners">Pendengar terbanyak</option><option value="balance">Saldo terbesar</option>
            <option value="status">Perlu perhatian dulu</option><option value="name">Nama A–Z</option></select></label>
        </div>
        <div id="akTable"></div>
        <div class="selbar" id="akSel"><b id="akSelN"></b>
          <button class="btn" id="akSelSync"></button><button class="btn ghost" id="akSelLogin"></button>
          <button class="btn danger" id="akSelDel"></button><button class="btn ghost" id="akSelClear"></button></div>
        <div class="tfoot" id="akFoot"></div>
      </div>
    </div>

    <div class="page" id="pg-royalti" hidden>
      <section class="hero">
        <div><h1>Rincian <em>royalti</em></h1><div class="sub" id="rySub">&nbsp;</div></div>
        <div class="seg" id="ryCur" style="display:none"></div>
      </section>
      <section class="grid kpis" id="ryKpis"></section>
      <div id="ryBody">
        <section class="grid two">
          <div class="card panel">
            <div class="ph">
              <div><h3>Royalti per bulan</h3><small id="ryChartSub">12 bulan terakhir · arahkan kursor untuk rincian</small></div>
              <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end">
                <div class="seg" id="ryRange"><button data-r="12">12 bulan</button><button data-r="all">Semua</button></div>
                <div class="seg" id="ryMode"><button data-m="akun">Per akun</button><button data-m="toko">Per toko</button></div>
              </div>
            </div>
            <div class="big" id="ryBig">—</div>
            <svg class="chart" id="ryChart" style="height:250px"></svg>
            <div class="legend" id="ryLegend" style="margin-top:6px"></div>
          </div>
          <div class="card panel">
            <div class="ph"><div><h3>Saldo per akun</h3><small id="ryBalSub">&nbsp;</small></div></div>
            <div class="rows" id="ryBal" style="max-height:330px;overflow:auto;padding-right:4px"></div>
          </div>
        </section>
        <div class="card tablecard" id="ryPs">
          <div class="toolbar">
            <div><h3 style="margin:0 6px 0 4px;font-size:16px">Pendapatan per stream</h3><small class="muted" id="ryPsSub" style="margin-left:4px"></small></div>
            <div class="seg" id="ryPsTabs"><button data-t="akun">Per akun</button><button data-t="toko">Per toko</button><button data-t="negara">Per negara</button><button data-t="artis">Per artis</button><button data-t="bulan">Per bulan</button></div>
            <div class="spacer"></div>
            <label class="ctl flat" id="ryPsMonL">Periode <select id="ryPsMon"></select></label>
            <label class="ctl flat" id="ryPsAccL">Akun <select id="ryPsAcc"></select></label>
          </div>
          <div class="incgrid" id="ryPsTiles" style="padding:0 16px"></div>
          <div id="ryPsTable"></div>
          <p class="muted" id="ryPsNote" style="font-size:12.5px;margin:10px 16px 14px"></p>
        </div>
        <div class="card panel" id="ryIncome" style="margin-bottom:28px">
          <div class="ph">
            <div><h3>Pendapatan masuk · semua riwayat</h3><small id="ryInSub">dari Riwayat Transaksi SoundOn · IDR dan USD dihitung terpisah</small></div>
            <div class="seg" id="ryInCur"></div>
          </div>
          <div class="incgrid" id="ryInTiles"></div>
          <svg class="chart" id="ryInChart" style="height:250px"></svg>
          <div id="ryInAcc" style="margin-top:10px"></div>
        </div>
        <div class="card tablecard">
          <div class="toolbar">
            <div><h3 style="margin:0 6px 0 4px;font-size:16px">Rincian</h3><small class="muted" id="ryDetailSub" style="margin-left:4px"></small></div>
            <div class="seg" id="ryTabs"></div>
            <div class="spacer"></div>
            <label class="search"><span id="ryQi"></span><input id="ryQ" placeholder="Cari rincian…" autocomplete="off"></label>
          </div>
          <div id="ryDetail"></div>
        </div>
        <div class="card tablecard">
          <div class="toolbar"><h3 style="margin:0 4px;font-size:16px">Laporan bulanan</h3><small class="muted">total per bulan · 3 akun teratas</small></div>
          <div id="ryMonthly"></div>
        </div>
        <p class="muted" style="font-size:12.5px;margin:-12px 4px 24px">Royalti adalah nilai kotor sebelum potongan, sesuai laporan Royalti SoundOn. Data dibaca saat Sinkron dengan "Baca juga Saldo" aktif.</p>
      </div>
    </div>

    <div class="page" id="pg-rilisan" hidden>
      <nav class="pagetabs"><a href="#lagu">Lagu</a><a href="#rilisan" class="on">Rilisan</a></nav>
      <section class="hero">
        <div><h1>Semua <em>rilisan</em></h1><div class="sub" id="rlSub">&nbsp;</div></div>
      </section>
      <section class="grid kpis" id="rlKpis"></section>
      <div class="toolbar card" style="margin-bottom:18px">
        <div class="seg" id="rlTabs"><button data-t="album">Album &amp; single</button><button data-t="lagu">Semua lagu</button></div>
        <label class="search"><span id="rlQi"></span><input id="rlQ" placeholder="Cari judul, artis, atau akun…" autocomplete="off"></label>
        <div class="spacer"></div>
        <label class="ctl flat">Akun <select id="rlAcc"></select></label>
      </div>
      <div id="rlBody"></div>
      <div class="more" id="rlFoot"></div>
    </div>

    <div class="page" id="pg-harian" hidden>
      <section class="hero">
        <div><h1>Streams <em>harian</em></h1><div class="sub" id="hrSub">&nbsp;</div></div>
        <button class="btn" id="hrCsv"></button>
      </section>
      <section class="grid kpis" id="hrKpis"></section>
      <div class="card tablecard">
        <div class="toolbar">
          <label class="ctl flat">Akun <select id="hrAcc"></select></label>
          <div class="seg" id="hrDays"><button data-d="7">7 hari</button><button data-d="14">14 hari</button><button data-d="30">30 hari</button>
            <button data-d="60">60 hari</button><button data-d="90">90 hari</button><button data-d="180">180 hari</button></div>
          <div class="spacer"></div>
          <small class="muted" id="hrNote" style="padding-right:6px"></small>
        </div>
        <div class="hr-wrap" id="hrTable"></div>
        <div class="tfoot" id="hrFoot"></div>
      </div>
    </div>

    <div class="page" id="pg-lagu" hidden>
      <nav class="pagetabs"><a href="#lagu" class="on">Lagu</a><a href="#rilisan">Rilisan</a></nav>
      <section class="hero">
        <div><h1>Katalog <em>lagu</em></h1><div class="sub" id="lgSub">&nbsp;</div></div>
      </section>
      <section class="grid kpis" id="lgKpis"></section>
      <div class="card tablecard">
        <div class="toolbar">
          <label class="search"><span id="lgQi"></span><input id="lgQ" placeholder="Cari judul, artis, atau akun…" autocomplete="off"></label>
          <label class="ctl flat">Akun <select id="lgAcc"></select></label>
          <div class="spacer"></div>
          <label class="ctl flat">Urutkan <select id="lgSort">
            <option value="streams">Streams terbanyak</option><option value="tiktok">TikTok terbanyak</option>
            <option value="saves">Disimpan terbanyak</option><option value="release">Rilis terbaru</option>
            <option value="title">Judul A–Z</option></select></label>
        </div>
        <div id="lgTable"></div>
        <div class="tfoot" id="lgFoot"></div>
      </div>
    </div>
    <div class="page" id="pg-notifikasi" hidden>
      <section class="hero">
        <div><h1>Kotak <em>masuk</em></h1><div class="sub" id="ntSub">&nbsp;</div></div>
      </section>
      <section class="grid kpis" id="ntKpis"></section>
      <div class="card tablecard">
        <div class="toolbar">
          <div class="seg" id="ntShow"><button data-s="all">Semua</button><button data-s="unread">Belum dibaca</button></div>
          <label class="ctl flat">Akun <select id="ntAcc"></select></label>
          <div class="spacer"></div>
          <label class="search"><span id="ntQi"></span><input id="ntQ" placeholder="Cari notifikasi…" autocomplete="off"></label>
        </div>
        <div id="ntList"></div>
        <div class="tfoot" id="ntFoot"></div>
      </div>
    </div>

    <div class="page" id="pg-bandingkan" hidden>
      <section class="hero">
        <div><h1>Bandingkan <em>akun</em></h1><div class="sub" id="cpSub">&nbsp;</div></div>
      </section>
      <section class="grid kpis" id="cpKpis"></section>
      <div class="card panel" style="margin-bottom:18px">
        <div class="ph">
          <div><h3>Tren streams harian</h3><small id="cpChartSub">8 akun teratas · arahkan kursor untuk rincian</small></div>
          <div class="seg" id="cpDays"><button data-d="7">7 hari</button><button data-d="28">28 hari</button><button data-d="90">90 hari</button><button data-d="180">180 hari</button></div>
        </div>
        <svg class="chart" id="cpChart" style="height:280px"></svg>
        <div class="legend wrap" id="cpLegend" style="margin-top:6px"></div>
      </div>
      <div class="card tablecard">
        <div class="toolbar">
          <label class="search"><span id="cpQi"></span><input id="cpQ" placeholder="Cari akun…" autocomplete="off"></label>
          <div class="spacer"></div>
          <label class="ctl flat">Urutkan <select id="cpSort">
            <option value="total">Streams terbanyak</option><option value="growth">Pertumbuhan tertinggi</option>
            <option value="drop">Penurunan terbesar</option><option value="name">Nama A–Z</option></select></label>
        </div>
        <div id="cpTable"></div>
      </div>
    </div>


    <div class="page" id="pg-analitik" hidden>
      <section class="hero">
        <div><h1>Analitik <em>asal streams</em></h1><div class="sub" id="anSub">&nbsp;</div></div>
      </section>
      <section class="grid kpis" id="anKpis"></section>
      <div class="card anwhy" id="anWhy" style="display:none"></div>
      <div class="card tablecard">
        <div class="toolbar">
          <label class="search"><span id="anQi"></span><input id="anQ" placeholder="Cari akun atau artis…" autocomplete="off"></label>
          <div class="seg" id="anShow"><button data-s="read" class="on">Sudah dibaca</button><button data-s="warn">Ada peringatan</button><button data-s="unread">Belum dibaca</button><button data-s="all">Semua</button></div>
          <div class="spacer"></div>
          <label class="ctl flat">Kategori <select id="anCat"></select></label>
          <label class="ctl flat" id="anOwnerCtl" style="display:none">Pemilik <select id="anOwner"></select></label>
          <label class="ctl flat">Urutkan <select id="anSort"><option value="id">Indonesia tertinggi</option><option value="us">AS tertinggi</option><option value="warn">Peringatan dulu</option><option value="name">Nama A–Z</option></select></label>
        </div>
        <div id="anTable"></div>
      </div>
      <p class="muted" style="font-size:12.5px;margin:-12px 4px 24px" id="anNote"></p>
    </div>

    <div class="page" id="pg-pemilik" hidden>
      <section class="hero">
        <div><h1>Akun per <em>pemilik</em></h1><div class="sub" id="owSub">&nbsp;</div></div>
        <div style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn" id="owAdd"></button><button class="btn primary" id="owAssign"></button></div>
      </section>
      <section class="grid kpis" id="owKpis"></section>
      <div class="toolbar" style="padding:0 0 14px"><label class="search"><span id="owQi"></span><input id="owQ" placeholder="Cari pemilik, artis, atau akun…" autocomplete="off"></label></div>
      <section class="grid owners" id="owGrid"></section>
    </div>

    <div class="page" id="pg-negara" hidden>
      <section class="hero">
        <div><h1>Negara <em>&amp; kategori</em></h1><div class="sub" id="ngSub">&nbsp;</div></div>
        <button class="btn primary" id="ngAdd"></button>
      </section>
      <section class="grid kpis" id="ngKpis"></section>
      <div class="card tablecard">
        <div class="toolbar"><h3 style="margin:0 4px;font-size:16px">Kategori negara akun</h3><small class="muted">dipakai untuk mengelompokkan akun · klik baris untuk melihat akunnya</small></div>
        <div id="ngTable"></div>
      </div>
      <div class="card panel" style="margin-bottom:28px">
        <div class="ph"><div><h3>Negara pendengar</h3><small id="ngLsSub">perkiraan dari Asal Streams per artis × Streams akun</small></div></div>
        <div class="rows" id="ngListen"></div>
      </div>
    </div>

    <div class="page" id="pg-inventaris" hidden>
      <section class="hero">
        <div><h1>Inventaris <em>HP</em></h1><div class="sub" id="ivSub">&nbsp;</div></div>
      </section>
      <section class="grid kpis" id="ivKpis"></section>
      <section class="grid two">
        <div class="card panel">
          <div class="ph"><div><h3>Ubah jumlah HP di luar akun</h3><small>HP yang dipakai akun dihitung otomatis — jangan dimasukkan ke status lain</small></div></div>
          <div class="grid" id="ivForm" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:12px"></div>
          <label class="fld" style="margin-top:14px">Catatan<textarea id="ivNote" rows="3" style="width:100%;border-radius:14px;border:1px solid var(--line);padding:10px 12px;font:inherit;resize:vertical"></textarea></label>
          <div style="display:flex;gap:10px;align-items:center;margin-top:12px"><button class="btn primary" id="ivSave"></button><small class="muted" id="ivMsg"></small></div>
        </div>
        <div class="card panel">
          <div class="ph"><div><h3>Komposisi HP</h3><small>perbandingan jumlah HP per status</small></div></div>
          <div class="big" id="ivTotal">—</div>
          <div class="hbar" id="ivBar" style="height:16px;margin-top:14px"></div>
          <div class="legend2" id="ivLegend"></div>
        </div>
      </section>
      <div class="card tablecard">
        <div class="toolbar"><h3 style="margin:0 4px;font-size:16px">HP per akun</h3><small class="muted">semua distributor · dikelompokkan per kategori</small><div class="spacer"></div>
          <label class="search"><span id="ivQi"></span><input id="ivQ" placeholder="Cari akun…" autocomplete="off"></label></div>
        <div id="ivTable"></div>
      </div>
    </div>

    <div class="page" id="pg-distributor" hidden>
      <section class="hero">
        <div><h1>Semua <em>distributor</em></h1><div class="sub" id="dsSub">&nbsp;</div></div>
        <button class="btn primary" id="dsAdd"></button>
      </section>
      <section class="grid kpis" id="dsKpis"></section>
      <div class="card tablecard">
        <div class="toolbar"><h3 style="margin:0 4px;font-size:16px">Distributor</h3><small class="muted">pilih distributor aktif · semua halaman ikut berganti</small></div>
        <div id="dsTable"></div>
      </div>
      <p class="muted" style="font-size:12.5px;margin:-12px 4px 24px">Sinkron & unggah otomatis saat ini tersedia untuk SoundOn. Distributor lain bisa dipakai untuk mencatat akun, HP, saldo, dan pemilik; sinkron otomatisnya ditambahkan bertahap.</p>
    </div>
    <div class="page" id="pg-unggah" hidden>
      <section class="hero">
        <div><h1>Studio <em>unggah</em></h1><div class="sub" id="upSub">&nbsp;</div></div>
        <div class="heroact"><button class="btn" id="upClassic" title="Buka Studio unggah versi klasik di aplikasi desktop"></button><button class="btn primary" id="upAdd"></button></div>
      </section>
      <div class="card upnow" id="upNow"></div>
      <section class="grid kpis" id="upKpis"></section>
      <section class="up-main">
        <div class="card tablecard up-queue">
          <div class="toolbar"><h3 style="margin:0 4px;font-size:16px">Antrean lagu</h3>
            <div class="seg" id="upShow"><button data-s="all" class="on">Semua</button><button data-s="wait">Menunggu</button><button data-s="attention">Perlu tindakan</button><button data-s="done">Selesai</button></div>
            <div class="spacer"></div>
            <label class="search"><span id="upQi"></span><input id="upQ" placeholder="Cari judul, artis, akun…" autocomplete="off"></label></div>
          <div id="upList"></div>
        </div>
        <div class="up-side">
          <div class="card panel">
            <div class="ph"><div><h3>Otomatisasi</h3><small>Berlaku untuk lagu berikutnya</small></div></div>
            <div class="sets" id="upSets"></div>
          </div>
          <div class="card panel up-log">
            <div class="ph"><div><h3>Aktivitas</h3><small id="upLogSub">langkah bot di Chrome akun</small></div><button class="iconbtn" id="upLogClear" title="Bersihkan aktivitas"></button></div>
            <div class="logbox" id="upLog"></div>
          </div>
        </div>
      </section>
    </div>

    <div class="page" id="pg-pengaturan" hidden>
      <section class="hero">
        <div><h1>Pengaturan <em>aplikasi</em></h1><div class="sub" id="stSub">&nbsp;</div></div>
      </section>
      <div class="setgrid">
        <div class="card panel">
          <div class="ph"><div><h3>Sinkron otomatis</h3><small>Disimpan langsung dan dipakai aplikasi pada sinkron berikutnya</small></div></div>
          <div class="sets" id="stSync"></div>
        </div>
        <div style="display:flex;flex-direction:column;gap:18px">
          <div class="card panel">
            <div class="ph"><div><h3>Aplikasi</h3><small>Versi dan pembaruan otomatis</small></div></div>
            <div class="kv" id="stApp"></div>
          </div>
          <div class="card panel">
            <div class="ph"><div><h3>Tampilan</h3><small>Tampilan baru adalah tampilan utama</small></div></div>
            <div class="sets" id="stUi"></div>
          </div>
          <div class="card panel">
            <div class="ph"><div><h3>Distributor</h3><small id="stDistSub">&nbsp;</small></div></div>
            <div id="stDist"></div>
          </div>
          <div class="card panel">
            <div class="ph"><div><h3>Hapus data</h3><small>Kosongkan dashboard menjadi 0</small></div></div>
            <div class="sets"><div class="set"><div class="tx"><b>Mulai dari nol</b><small>Hapus angka hasil sinkron, atau hapus semua akun sekaligus. Sebelum dihapus, data disalin sekali ke folder arsip.</small></div>
              <button class="btn danger" id="stReset"></button></div></div>
          </div>
        </div>
      </div>
      <div class="card tablecard">
        <div class="toolbar">
          <div><h3 style="margin:0 6px 0 4px;font-size:16px">Riwayat sinkron</h3><small class="muted" id="stLogSub" style="margin-left:4px"></small></div>
          <div class="spacer"></div>
          <div class="seg" id="stLogF"><button data-f="all">Semua</button><button data-f="ok">Berhasil</button><button data-f="bad">Perlu perhatian</button></div>
        </div>
        <div id="stLog"></div>
      </div>
      <p class="muted" style="font-size:12.5px;margin:-6px 4px 24px">Mengubah distributor, alamat situs, kata sandi, ruang disk, transfer data, dan pembaruan masih lewat tampilan klasik › Pengaturan.</p>
    </div>
  </main>
</div>

<div class="veil" id="veil"><div class="card modal" id="modal"></div></div>
<div class="tip" id="tip"></div>
<div class="toast" id="toast"></div>

<script>
const TOKEN = "__TOKEN__";
const $ = s => document.querySelector(s);
const nf = new Intl.NumberFormat('id-ID');
const num = v => (v === null || v === undefined) ? '—' : nf.format(Math.round(v));
const compact = v => {
  if (v === null || v === undefined) return '—';
  const a = Math.abs(v);
  if (a >= 1e9) return (v/1e9).toFixed(1).replace('.', ',').replace(',0','') + ' M';
  if (a >= 1e6) return (v/1e6).toFixed(1).replace('.', ',').replace(',0','') + ' jt';
  if (a >= 1e4) return (v/1e3).toFixed(1).replace('.', ',').replace(',0','') + ' rb';
  return nf.format(Math.round(v));
};
const money = (v, c) => {
  c = (c || 'IDR').toUpperCase();
  if (c === 'IDR') return 'Rp ' + nf.format(Math.round(v));
  if (c === 'USD') return '$' + new Intl.NumberFormat('en-US', {minimumFractionDigits:2, maximumFractionDigits:2}).format(v);
  return c + ' ' + nf.format(v);
};
const moneyMap = m => {
  const parts = Object.keys(m || {}).sort().filter(k => m[k]).map(k => money(m[k], k));
  return parts.length ? parts.join(' · ') : null;
};
// Satu baris per mata uang (Rp di atas, $ di bawah) agar tidak terpotong di kotak sempit.
const moneyLines = m => {
  const ks = Object.keys(m || {}).filter(k => m[k] !== null && m[k] !== undefined).sort();
  return ks.length ? ks.map(k => `<b title="${money(m[k], k)}">${money(m[k], k)}</b>`).join('') : '<b>—</b>';
};
const esc = s => String(s ?? '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const shortTime = s => {
  if (!s) return 'belum pernah';
  const m = String(s).match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/);
  return m ? `${m[3]}/${m[2]} ${m[4]}:${m[5]}` : String(s).slice(0,16);
};
const tglPanjang = s => {
  const b = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
  const m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  return m ? `${+m[3]} ${b[+m[2]-1]} ${m[1]}` : '';
};

/* ---------- icons (garis 1.8px, 24x24) */
const P = {
  key:'<circle cx="7.5" cy="15.5" r="4.5"/><path d="m10.7 12.3 9.8-9.8"/><path d="m16 7 3 3"/><path d="m18.5 4.5 2 2"/>',
  phone:'<rect x="6.5" y="2.5" width="11" height="19" rx="2.6"/><path d="M10.5 18.5h3"/>',
  pie:'<path d="M12 3a9 9 0 1 0 9 9h-9z"/><path d="M15 3.5A8 8 0 0 1 20.5 9H15z"/>',
  owner:'<circle cx="12" cy="8" r="3.6"/><path d="M4.5 20.5c.9-3.9 3.9-6 7.5-6s6.6 2.1 7.5 6"/><path d="m17.5 3.5 1 2 2 .3-1.5 1.4.4 2-1.9-1-1.9 1 .4-2-1.5-1.4 2-.3z"/>',
  layers:'<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
  trash:'<path d="M4 7h16"/><path d="M9 7V4.5h6V7"/><path d="M6 7l1 13h10l1-13"/>',
  alert:'<path d="M12 3.5 2.5 20h19z"/><path d="M12 10v4.5"/><path d="M12 17.5v.01"/>',
  home:'<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/>',
  users:'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-3.6 3.3-5.5 6.5-5.5s5.9 1.9 6.5 5.5"/><circle cx="17" cy="9" r="2.6"/><path d="M17.5 14.6c2.2.4 3.7 2 4 4.4"/>',
  music:'<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
  wallet:'<rect x="3" y="6" width="18" height="14" rx="3"/><path d="M3 10h18"/><circle cx="16.5" cy="15" r="1.2"/><path d="M6 6l9-3 1.5 3"/>',
  disc:'<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.5"/>',
  bell:'<path d="M6 9a6 6 0 1 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9"/><path d="M10 20a2 2 0 0 0 4 0"/>',
  compare:'<path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M22 20H2"/>',
  gear:'<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  headphones:'<path d="M3 18v-6a9 9 0 0 1 18 0v6"/><rect x="2.5" y="14" width="5" height="7" rx="2"/><rect x="16.5" y="14" width="5" height="7" rx="2"/>',
  bookmark:'<path d="M6 3h12v18l-6-4-6 4z"/>',
  dollar:'<circle cx="12" cy="12" r="9"/><path d="M15 9.3c-.6-1-1.7-1.5-3-1.5-1.7 0-2.9.9-2.9 2.1 0 2.9 5.9 1.6 5.9 4.4 0 1.3-1.3 2.2-3 2.2-1.4 0-2.6-.6-3.1-1.6M12 6.2v1.6M12 16.5v1.4"/>',
  moon:'<path d="M20.5 14.2A8.5 8.5 0 1 1 9.8 3.5a7 7 0 0 0 10.7 10.7z"/>',
  sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  refresh:'<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/>',
  globe:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/>',
  video:'<rect x="3" y="6" width="13" height="12" rx="3"/><path d="m16 10 5-3v10l-5-3"/>',
  eye:'<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  heart:'<path d="M20.8 8.6a5 5 0 0 0-8.8-3.2 5 5 0 0 0-8.8 3.2c0 5.4 8.8 11 8.8 11s8.8-5.6 8.8-11z"/>',
  arrowin:'<path d="M12 4v12"/><path d="m6 10 6 6 6-6"/><path d="M4 20h16"/>',
  arrowout:'<path d="M12 20V8"/><path d="m6 14 6-6 6 6"/><path d="M4 4h16"/>',
  sync:'<path d="M21 12a9 9 0 0 1-15.5 6.2"/><path d="M3 12A9 9 0 0 1 18.5 5.8"/><path d="M18 2v4h-4"/><path d="M6 22v-4h4"/>',
  x:'<path d="M6 6l12 12M18 6 6 18"/>',
  chevron:'<path d="m6 9 6 6 6-6"/>',
  flag:'<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>',
  calendar:'<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M8 14h2M12 14h2M16 14h0M8 17h2M12 17h2"/>',
  download:'<path d="M12 4v12"/><path d="m6 10 6 6 6-6"/><path d="M4 20h16"/>',
  pencil:'<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
  external:'<path d="M14 4h6v6"/><path d="M20 4 11 13"/><path d="M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5"/>',
  plus:'<path d="M12 5v14M5 12h14"/>',
  upload:'<path d="M12 16V4"/><path d="m6 10 6-6 6 6"/><path d="M4 20h16"/>',
  stop:'<rect x="6" y="6" width="12" height="12" rx="2"/>',
  check:'<path d="m5 12 4.5 4.5L19 7"/>',
  clock:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
  send:'<path d="M21 3 10 14"/><path d="m21 3-7 18-4-7-7-4z"/>',
  zap:'<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
  folder:'<path d="M3 7a2 2 0 0 1 2-2h4l2 2.5h8a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  play:'<path d="M7 4.5v15l12.5-7.5z"/>',
  pause:'<path d="M8 5v14M16 5v14"/>',
  image:'<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="2"/><path d="m21 16-5-5-9 9"/>',
  store:'<path d="M3 9 5 4h14l2 5"/><path d="M4 9v11h16V9"/><path d="M3 9h18"/><path d="M9 20v-6h6v6"/>'
};
/* ikon duotone (4.42.0): lapisan isi tipis di belakang garis */
const P_DUO = {"home": "<path class=\"duo\" d=\"M5 10.3 12 4.6l7 5.7V21H5z\"/><path d=\"M3 10.5 12 3l9 7.5\"/><path d=\"M5 9.5V21h14V9.5\"/><path d=\"M10 21v-6h4v6\"/>", "users": "<circle class=\"duo\" cx=\"9\" cy=\"8\" r=\"3.5\"/><circle class=\"duo\" cx=\"17\" cy=\"9\" r=\"2.6\"/><circle cx=\"9\" cy=\"8\" r=\"3.5\"/><path d=\"M2.5 20c.6-3.6 3.3-5.5 6.5-5.5s5.9 1.9 6.5 5.5\"/><circle cx=\"17\" cy=\"9\" r=\"2.6\"/><path d=\"M17.5 14.6c2.2.4 3.7 2 4 4.4\"/>", "calendar": "<path class=\"duo\" d=\"M3 8a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3v2H3z\"/><rect x=\"3\" y=\"5\" width=\"18\" height=\"16\" rx=\"3\"/><path d=\"M3 10h18M8 3v4M16 3v4\"/><path d=\"M8 14h2M12 14h2M8 17h2M12 17h2M16 14h.01\"/>", "music": "<circle class=\"duo\" cx=\"6\" cy=\"18\" r=\"3\"/><circle class=\"duo\" cx=\"17\" cy=\"16\" r=\"3\"/><path class=\"duo\" d=\"M9 5l11-2v4L9 9z\"/><path d=\"M9 18V5l11-2v13\"/><path d=\"M9 9l11-2\"/><circle cx=\"6\" cy=\"18\" r=\"3\"/><circle cx=\"17\" cy=\"16\" r=\"3\"/>", "upload": "<path class=\"duo\" d=\"M4 15h16v3a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z\"/><path d=\"M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3\"/><path d=\"M12 15V4\"/><path d=\"m7 9 5-5 5 5\"/>", "pie": "<path class=\"duo\" d=\"M15 3.5A8 8 0 0 1 20.5 9H15z\"/><path d=\"M12 3a9 9 0 1 0 9 9h-9z\"/><path d=\"M15 3.5A8 8 0 0 1 20.5 9H15z\"/>", "wallet": "<rect class=\"duo\" x=\"3\" y=\"6\" width=\"18\" height=\"14\" rx=\"3\"/><rect x=\"3\" y=\"6\" width=\"18\" height=\"14\" rx=\"3\"/><path d=\"M15 13h6\"/><circle cx=\"16.5\" cy=\"13\" r=\"1.1\"/><path d=\"M6 6l9-3 1.5 3\"/>", "bell": "<path class=\"duo\" d=\"M6 9a6 6 0 1 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9\"/><path d=\"M6 9a6 6 0 1 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9\"/><path d=\"M10 20a2 2 0 0 0 4 0\"/>", "compare": "<rect class=\"duo\" x=\"3.5\" y=\"10\" width=\"4\" height=\"10\" rx=\"1.2\"/><rect class=\"duo\" x=\"10\" y=\"4\" width=\"4\" height=\"16\" rx=\"1.2\"/><rect class=\"duo\" x=\"16.5\" y=\"13\" width=\"4\" height=\"7\" rx=\"1.2\"/><rect x=\"3.5\" y=\"10\" width=\"4\" height=\"10\" rx=\"1.2\"/><rect x=\"10\" y=\"4\" width=\"4\" height=\"16\" rx=\"1.2\"/><rect x=\"16.5\" y=\"13\" width=\"4\" height=\"7\" rx=\"1.2\"/>", "owner": "<circle class=\"duo\" cx=\"12\" cy=\"8\" r=\"3.6\"/><circle cx=\"12\" cy=\"8\" r=\"3.6\"/><path d=\"M4.5 20.5c.9-3.9 3.9-6 7.5-6s6.6 2.1 7.5 6\"/><path d=\"m17.5 3.5 1 2 2 .3-1.5 1.4.4 2-1.9-1-1.9 1 .4-2-1.5-1.4 2-.3z\"/>", "globe": "<circle class=\"duo\" cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M3 12h18\"/><path d=\"M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18\"/>", "phone": "<rect class=\"duo\" x=\"6.5\" y=\"2.5\" width=\"11\" height=\"19\" rx=\"2.6\"/><rect x=\"6.5\" y=\"2.5\" width=\"11\" height=\"19\" rx=\"2.6\"/><path d=\"M10.5 18.5h3\"/>", "layers": "<path class=\"duo\" d=\"m12 3 9 5-9 5-9-5z\"/><path d=\"m12 3 9 5-9 5-9-5z\"/><path d=\"m3 13 9 5 9-5\"/><path d=\"m3 17.5 9 4.5 9-4.5\" opacity=\".55\"/>", "clock": "<circle class=\"duo\" cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5l3.5 2\"/>", "alert": "<path class=\"duo\" d=\"M12 3.5 2.5 20h19z\"/><path d=\"M12 3.5 2.5 20h19z\"/><path d=\"M12 10v4.5\"/><path d=\"M12 17.5v.01\"/>", "headphones": "<rect class=\"duo\" x=\"2.5\" y=\"14\" width=\"5\" height=\"7\" rx=\"2\"/><rect class=\"duo\" x=\"16.5\" y=\"14\" width=\"5\" height=\"7\" rx=\"2\"/><path d=\"M3 18v-6a9 9 0 0 1 18 0v6\"/><rect x=\"2.5\" y=\"14\" width=\"5\" height=\"7\" rx=\"2\"/><rect x=\"16.5\" y=\"14\" width=\"5\" height=\"7\" rx=\"2\"/>", "bookmark": "<path class=\"duo\" d=\"M6 3h12v18l-6-4-6 4z\"/><path d=\"M6 3h12v18l-6-4-6 4z\"/>", "heart": "<path class=\"duo\" d=\"M20.8 8.6a5 5 0 0 0-8.8-3.2 5 5 0 0 0-8.8 3.2c0 5.4 8.8 11 8.8 11s8.8-5.6 8.8-11z\"/><path d=\"M20.8 8.6a5 5 0 0 0-8.8-3.2 5 5 0 0 0-8.8 3.2c0 5.4 8.8 11 8.8 11s8.8-5.6 8.8-11z\"/>", "eye": "<path class=\"duo\" d=\"M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z\"/><path d=\"M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z\"/><circle cx=\"12\" cy=\"12\" r=\"3\"/>", "video": "<rect class=\"duo\" x=\"3\" y=\"6\" width=\"13\" height=\"12\" rx=\"3\"/><rect x=\"3\" y=\"6\" width=\"13\" height=\"12\" rx=\"3\"/><path d=\"m16 10 5-3v10l-5-3\"/>", "disc": "<circle class=\"duo\" cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"2.5\"/><path d=\"M12 6.5a5.5 5.5 0 0 1 5.5 5.5\" opacity=\".6\"/>", "store": "<path class=\"duo\" d=\"M3 9 5 4h14l2 5z\"/><path d=\"M3 9 5 4h14l2 5\"/><path d=\"M4 9v11h16V9\"/><path d=\"M3 9h18\"/><path d=\"M9 20v-6h6v6\"/>", "folder": "<path class=\"duo\" d=\"M3 9.5h18V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z\"/><path d=\"M3 7a2 2 0 0 1 2-2h4l2 2.5h8a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z\"/>", "send": "<path class=\"duo\" d=\"m21 3-7 18-4-7-7-4z\"/><path d=\"M21 3 10 14\"/><path d=\"m21 3-7 18-4-7-7-4z\"/>", "gear": "<circle class=\"duo\" cx=\"12\" cy=\"12\" r=\"7\"/>", "image": "<rect class=\"duo\" x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"3\"/><rect x=\"3\" y=\"4\" width=\"18\" height=\"16\" rx=\"3\"/><circle cx=\"9\" cy=\"10\" r=\"2\"/><path d=\"m21 16-5-5-9 9\"/>", "flag": "<path class=\"duo\" d=\"M5 4h11l-2 4 2 4H5z\"/><path d=\"M5 21V4\"/><path d=\"M5 4h11l-2 4 2 4H5\"/>"};
Object.keys(P_DUO).forEach(k => { P[k] = k === 'gear' ? P_DUO[k] + P.gear : P_DUO[k]; });
const LOGO_SVG = "<svg width=\"40\" height=\"40\" viewBox=\"0 0 40 40\" aria-hidden=\"true\"><defs><linearGradient id=\"lgo\" x1=\"0\" y1=\"0\" x2=\"1\" y2=\"1\"><stop offset=\"0\" stop-color=\"#8f9cff\"/><stop offset=\".55\" stop-color=\"#5a5ff0\"/><stop offset=\"1\" stop-color=\"#17b7a6\"/></linearGradient></defs><rect width=\"40\" height=\"40\" rx=\"12\" fill=\"url(#lgo)\"/><path d=\"M0 12A12 12 0 0 1 12 0h16a12 12 0 0 1 12 12v5H0z\" fill=\"#fff\" opacity=\".16\"/><g fill=\"#fff\"><rect class=\"w\" x=\"8.5\" y=\"16.5\" width=\"3.2\" height=\"7\" rx=\"1.6\"/><rect class=\"w\" x=\"13.9\" y=\"12.5\" width=\"3.2\" height=\"15\" rx=\"1.6\"/><rect class=\"w\" x=\"19.3\" y=\"8.5\" width=\"3.2\" height=\"23\" rx=\"1.6\"/><rect class=\"w\" x=\"24.7\" y=\"13.5\" width=\"3.2\" height=\"13\" rx=\"1.6\"/><rect class=\"w\" x=\"30.1\" y=\"17.5\" width=\"3.2\" height=\"5\" rx=\"1.6\"/></g></svg>";
const ic = (n, s = 18, w = 1.8) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${P[n] || ''}</svg>`;

const NAV = [
  ['Ringkasan','home','ringkasan'],['Akun','users','akun'],['Harian','calendar','harian'],['Katalog','music','lagu'],['Studio unggah','upload','unggah'],
  ['Analitik','pie','analitik'],['Royalti','wallet','royalti'],['Notifikasi','bell','notifikasi'],['Bandingkan','compare','bandingkan']
];
const NAV3 = [['Pemilik','owner','pemilik'],['Negara','globe','negara'],['Inventaris HP','phone','inventaris'],['Distributor','layers','distributor']];
const NAV2 = [['Pengaturan','gear','pengaturan']];
function buildNav() {
  const mk = (items, el) => el.innerHTML = '<span class="pill"></span>' + items.map(([n, i, key]) =>
    `<button data-page="${key}"><span class="ic">${ic(i, 17)}</span>${n}</button>`).join('');
  mk(NAV, $('#nav')); mk(NAV3, $('#nav3')); mk(NAV2, $('#nav2'));
  document.querySelectorAll('.nav button').forEach(b => b.onclick = () => { location.hash = '#' + b.dataset.page; });
  $('#logo').innerHTML = LOGO_SVG;
  $('#reload').innerHTML = ic('refresh', 16, 2) + '<span class="lbl">Muat ulang</span>';
}

function toast(t) {
  const el = $('#toast'); el.textContent = t; el.classList.add('show');
  clearTimeout(toast._t); toast._t = setTimeout(() => el.classList.remove('show'), 3200);
}

/* ---------- API */
async function api(path) {
  const r = await fetch(path, {headers: {'X-Token': TOKEN}, cache: 'no-store'});
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || ('HTTP ' + r.status));
  return r.json();
}

/* ---------- SVG helpers */
const PALETTE = ['#4f5fe6','#14b8a6','#f59e0b','#ec4899','#3b82f6','#8b5cf6','#10b981','#f97316'];
const AVA = ['#4f5fe6','#0ea5a4','#e86a3a','#d946a8','#2f80ed','#7c5ce6','#16a368','#e0a21b'];
function spark(vals, color, w = 96, h = 34) {
  const v = vals.map(x => (x === null || x === undefined) ? null : +x);
  const real = v.filter(x => x !== null);
  if (real.length < 2) return '';
  const lo = Math.min(...real), hi = Math.max(...real), span = (hi - lo) || 1;
  const pts = [];
  v.forEach((x, i) => { if (x !== null) pts.push([i * (w - 4) / (v.length - 1) + 2, h - 4 - (x - lo) / span * (h - 8)]); });
  const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' ');
  const id = 'g' + Math.random().toString(36).slice(2, 8);
  return `<svg class="anim" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${color}" stop-opacity=".25"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs>
    <path class="ar" d="${d} L${pts[pts.length-1][0].toFixed(1)} ${h} L${pts[0][0].toFixed(1)} ${h} Z" fill="url(#${id})"/>
    <path class="ln" pathLength="1" d="${d}" fill="none" stroke="${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    <circle class="pt" cx="${pts[pts.length-1][0].toFixed(1)}" cy="${pts[pts.length-1][1].toFixed(1)}" r="2.6" fill="${color}" style="--i:0"/></svg>`;
}
function ring(pct, color, size = 96, stroke = 10) {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r, p = Math.max(0, Math.min(100, pct || 0));
  return `<svg class="anim" width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" style="transform:rotate(-90deg)">
    <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="#eceef8" stroke-width="${stroke}"/>
    <circle class="arc" cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="${color}" stroke-width="${stroke}" stroke-linecap="round"
      stroke-dasharray="${(c * p / 100).toFixed(2)} ${c.toFixed(2)}"/></svg>`;
}

/* ---------- render */
let DATA = null, SHOW_ALL = false;

function kpiCard(o) {
  const na = o.value === null || o.value === undefined;
  return `<div class="card kpi ${na ? 'na' : ''} fade">
    <div class="head"><span class="badge" style="background:${o.soft};color:${o.color}">${ic(o.icon, 18, 2)}</span>${o.label}</div>
    ${o.spark && !na ? `<div class="spark">${spark(o.spark, o.color)}</div>` : ''}
    <div class="val" style="${!na && String(o.value).length > 13 ? 'font-size:24px' : ''}" title="${esc(na ? '' : o.full || o.value)}">${na ? (o.naText || 'Menunggu sinkron') : o.value}</div>
    <div class="foot">${o.chip || ''}<span>${o.foot || ''}</span></div>
  </div>`;
}
// Dua kartu saldo terpisah: Rupiah (IDR) dan Dolar (USD). Mata uang lain (jarang) ikut di catatan kartu Rupiah.
function saldoCards(bal, cnt, synced) {
  bal = bal || {}; cnt = cnt || {};
  const others = Object.keys(bal).filter(c => c !== 'IDR' && c !== 'USD').sort();
  const n = c => cnt[c] ? `${cnt[c]} akun` : '';
  const when = synced ? 'sinkron ' + shortTime(synced) : '';
  const tail = (...xs) => xs.filter(Boolean).join(' · ');
  return [
    kpiCard({label:'Saldo Rupiah', icon:'wallet', color:'#16a368', soft:'#e1f5ec',
             value: 'IDR' in bal ? money(bal.IDR, 'IDR') : null, naText: 'Belum ada akun Rp',
             foot: tail(n('IDR'), others.map(c => '+ ' + money(bal[c], c)).join(' · '), 'IDR' in bal ? when : 'Akun Indonesia (Rp)')}),
    kpiCard({label:'Saldo Dolar', icon:'dollar', color:'#2f7be5', soft:'#e6f0fd',
             value: 'USD' in bal ? money(bal.USD, 'USD') : null, naText: 'Belum ada akun $',
             foot: tail(n('USD'), 'USD' in bal ? when : 'Akun Amerika Serikat ($)')})
  ];
}
function changeChip(ch, label) {
  if (ch === null || ch === undefined) return '';
  const up = ch >= 0;
  return `<span class="chip ${up ? 'up' : 'down'}">${up ? '↗' : '↘'} ${up ? '+' : ''}${String(ch).replace('.', ',')}%</span>`;
}

function render(d) {
  DATA = d;
  const k = d.kpi;
  $('#distName').textContent = d.distributor;
  $('#crumbDist').textContent = d.distributor;
  $('#title').innerHTML = `Akun ${esc(d.distributor)} <em>sekilas</em>`;
  document.title = `Ringkasan · ${d.distributor}`;
  $('#sAcc').textContent = d.account_count;
  $('#sSync').textContent = d.synced_count;
  $('#liveText').textContent = d.data_until ? `Data ${d.month_label} s.d. ${tglPanjang(d.data_until)}` : `Belum ada data ${d.month_label}`;
  $('#sub').textContent = `${d.account_count} akun · ${num(k.streams.value)} streams · Indonesia ${num(k.streams.id)} · Amerika Serikat ${num(k.streams.us)}`;
  const prevMonth = d.months[d.months.length - 2];
  $('#heroChips').innerHTML =
    (k.streams.change !== null ? `<span class="chip ${k.streams.change >= 0 ? 'up' : 'down'}">${k.streams.change >= 0 ? '↗' : '↘'} ${k.streams.change >= 0 ? '+' : ''}${String(k.streams.change).replace('.', ',')}% streams ${prevMonth}</span>` : '') +
    `<span class="chip neutral">${d.synced_count}/${d.account_count} akun ada data bulan ini</span>`;

  $('#kpis').innerHTML = [
    kpiCard({label:'Streams', icon:'music', color:'#4f5fe6', soft:'#e8ebfd', value: num(k.streams.value),
             spark: k.streams.series, chip: changeChip(k.streams.change), foot: `vs bulan sebelumnya`}),
    kpiCard({label:'Pendengar', icon:'headphones', color:'#0ea5a4', soft:'#ddf5f3', value: num(k.listeners.value),
             spark: k.listeners.series, chip: changeChip(k.listeners.change), foot: 'pendengar bulan ini'}),
    kpiCard({label:'Disimpan', icon:'bookmark', color:'#e39a1f', soft:'#fdf1dc', value: k.saves === null ? null : num(k.saves),
             foot: 'disimpan ke pustaka'}),
    ...saldoCards(k.balance, k.balance_n, k.balance_synced)
  ].join('');

  renderAccounts();
  renderTrend();
  renderStores();
  renderTikTok();
  renderEarnings();
  renderSongs();
  renderCountries();
}

function statusChip(st) {
  const map = {OK:['Berhasil','up'], LOGIN:['Perlu login','warn'], GAGAL:['Gagal','down'], LEWATI:['Dilewati','neutral']};
  const [t, c] = map[st] || ['Belum sinkron', 'neutral'];
  return `<span class="chip ${c}">${t}</span>`;
}
function renderAccounts() {
  const list = DATA.accounts;
  $('#accSub').textContent = list.length ? `${list.length} akun · diurutkan dari streams terbanyak · klik kartu untuk rincian` : '';
  if (!list.length) {
    $('#accs').innerHTML = `<div class="card empty" style="grid-column:1/-1"><b>Belum ada akun</b>Klik "＋ Tambah akun" untuk menambahkan akun pertama.</div>`;
    $('#more').innerHTML = ''; return;
  }
  const show = SHOW_ALL ? list : list.slice(0, 10);
  $('#accs').innerHTML = show.map((a, i) => {
    const col = AVA[i % AVA.length];
    const cur = a.currency || 'IDR';
    return `<div class="card acc fade" data-id="${esc(a.id)}" style="animation-delay:${Math.min(i, 8) * 30}ms">
      <div class="top">
        <div class="avatar" style="background:${col}">${esc((a.name || '?').trim().charAt(0).toUpperCase())}</div>
        <div class="nm"><b title="${esc(a.name)}">${esc(a.name)}</b><small>${esc(a.category)} · #${esc(a.id)}</small></div>
      </div>
      <div class="mid">
        <div class="ring">${ring(a.share, col)}<div class="c"><div><b>${a.streams === null ? '—' : (a.share >= 10 ? Math.round(a.share) : a.share.toFixed(1).replace('.', ','))+'%'}</b><small>porsi</small></div></div></div>
        <div class="stats">
          <div class="stat">${ic('music', 15)}<span>Streams</span><b>${a.streams === null ? '—' : num(a.streams)}</b></div>
          <div class="stat">${ic('headphones', 15)}<span>Pendengar</span><b>${a.listeners === null || a.listeners === undefined ? '—' : num(a.listeners)}</b></div>
          <div class="stat">${ic('wallet', 15)}<span>Saldo</span><b title="${a.balance === null ? '' : esc(money(a.balance, cur))}">${a.balance === null ? '—' : money(a.balance, cur)}</b></div>
        </div>
      </div>
      <div class="bot">
        <div>${statusChip(a.status)}<small style="display:block;margin-top:6px">Sinkron ${shortTime(a.last_sync)}</small></div>
        <div title="Streams 14 hari terakhir">${spark(a.spark, col, 92, 32)}</div>
      </div>
    </div>`;
  }).join('');
  document.querySelectorAll('.acc').forEach(el => el.onclick = () => openAccount(el.dataset.id));
  $('#more').innerHTML = list.length > 10
    ? `<button class="btn" id="toggleAll">${ic('chevron', 16, 2)}${SHOW_ALL ? 'Tampilkan lebih sedikit' : `Tampilkan semua ${list.length} akun`}</button>` : '';
  const t = $('#toggleAll'); if (t) t.onclick = () => { SHOW_ALL = !SHOW_ALL; renderAccounts(); };
}

function renderTrend() {
  const svg = $('#trend'), tr = DATA.trend, labels = DATA.months;
  const series = [
    {name:'Semua akun', color:'#4f5fe6', vals: tr.all, area: true},
    {name:'Indonesia', color:'#14b8a6', vals: tr.id},
    {name:'Amerika Serikat', color:'#f59e0b', vals: tr.us}
  ].filter(s => s.vals.some(v => v !== null && v > 0));
  const last = tr.all[tr.all.length - 1];
  $('#trendBig').innerHTML = last === null ? '—' : `${num(last)} <span style="font-size:13px;color:var(--muted);font-weight:600">streams ${DATA.month_label}</span>`;
  $('#trendLegend').innerHTML = series.map(s => `<span><i style="background:${s.color}"></i>${s.name}</span>`).join('');
  const W = svg.clientWidth || 600, H = 230, L = 52, R = 12, T = 16, B = 30;
  const all = series.flatMap(s => s.vals.filter(v => v !== null));
  if (!all.length) {
    svg.innerHTML = `<text x="${W/2}" y="${H/2}" text-anchor="middle" fill="#9298b5" font-size="13">Belum ada data bulanan — jalankan Sinkron.</text>`; return;
  }
  let hi = Math.max(...all) || 1; const mag = Math.pow(10, Math.floor(Math.log10(hi)));
  hi = Math.ceil(hi / mag) * mag;
  const x = i => L + i * (W - L - R) / (labels.length - 1), y = v => T + (1 - v / hi) * (H - T - B);
  let g = '';
  for (let i = 0; i <= 4; i++) {
    const v = hi * i / 4, yy = y(v);
    g += `<line x1="${L}" x2="${W - R}" y1="${yy}" y2="${yy}" stroke="#eef0f7" stroke-dasharray="${i ? '4 5' : ''}"/>
          <text x="${L - 10}" y="${yy + 4}" text-anchor="end" fill="#9298b5" font-size="11">${compact(v)}</text>`;
  }
  labels.forEach((m, i) => g += `<text x="${x(i)}" y="${H - 8}" text-anchor="middle" fill="#9298b5" font-size="11.5">${m}</text>`);
  series.forEach(s => {
    const pts = s.vals.map((v, i) => v === null ? null : [x(i), y(v)]).filter(Boolean);
    if (!pts.length) return;
    const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' ');
    if (s.area && pts.length > 1) g += `<defs><linearGradient id="ta" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s.color}" stop-opacity=".22"/><stop offset="1" stop-color="${s.color}" stop-opacity="0"/></linearGradient></defs>
      <path class="ar" d="${d} L${pts[pts.length-1][0]} ${H - B} L${pts[0][0]} ${H - B} Z" fill="url(#ta)"/>`;
    g += `<path class="ln glow" pathLength="1" d="${d}" fill="none" stroke="${s.color}" stroke-width="${s.area ? 2.6 : 2}" stroke-linecap="round" stroke-linejoin="round" style="--c:${s.color}"/>`;
    pts.forEach((p, k) => g += `<circle class="pt" style="--i:${k}" cx="${p[0]}" cy="${p[1]}" r="3.5" fill="#fff" stroke="${s.color}" stroke-width="2"/>`);
  });
  labels.forEach((m, i) => g += `<rect class="hit" data-i="${i}" x="${x(i) - (W - L - R) / (labels.length - 1) / 2}" y="${T}" width="${(W - L - R) / (labels.length - 1)}" height="${H - T - B}" fill="transparent"/>`);
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  chartAnim(svg, labels.join() + series.map(s => s.vals.join()).join('|'));
  svg.innerHTML = g;
  const tip = $('#tip');
  svg.querySelectorAll('.hit').forEach(r => {
    r.onmousemove = e => {
      const i = +r.dataset.i;
      tip.innerHTML = `<b>${DATA.month_keys[i]}</b><br>` + series.map(s => `<span style="color:${s.color}">●</span> ${s.name}: ${num(s.vals[i])}`).join('<br>');
      tip.style.left = (e.clientX + 14) + 'px'; tip.style.top = (e.clientY + 14) + 'px'; tip.style.opacity = 1;
    };
    r.onmouseleave = () => tip.style.opacity = 0;
  });
}

function renderStores() {
  const st = DATA.stores, el = $('#stores');
  $('#storeSub').textContent = st.length ? `${DATA.store_count} toko · ${num(DATA.store_total)} streams` : 'Streams per platform';
  if (!st.length) {
    el.innerHTML = `<div class="empty"><b>Belum tersedia</b>${DATA.auto ? 'Jalankan Sinkron untuk mengisi (Spotify, Apple Music, dll.).' : 'Rincian per toko baru tersedia untuk SoundOn.'}</div>`; return;
  }
  const size = 150, stroke = 18, r = (size - stroke) / 2, c = 2 * Math.PI * r;
  let off = 0, arcs = '';
  st.forEach((s, i) => {
    const len = c * s.share / 100;
    arcs += `<circle class="arc" style="--i:${i}" cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="${PALETTE[i % PALETTE.length]}" stroke-width="${stroke}"
      stroke-dasharray="${Math.max(0, len - 2).toFixed(2)} ${c.toFixed(2)}" stroke-dashoffset="${(-off).toFixed(2)}"/>`;
    off += len;
  });
  el.innerHTML = `<div class="storewrap">
    <div style="position:relative;width:${size}px;height:${size}px;flex:none">
      <svg class="anim" width="${size}" height="${size}" style="transform:rotate(-90deg)"><circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="#eceef8" stroke-width="${stroke}"/>${arcs}</svg>
      <div style="position:absolute;inset:0;display:grid;place-items:center;text-align:center"><div><b style="font-size:18px">${compact(DATA.store_total)}</b><br><small style="color:var(--muted)">streams</small></div></div>
    </div>
    <div class="rows" style="flex:1;min-width:0;gap:9px">${st.slice(0, 6).map((s, i) => `
      <div style="display:flex;align-items:center;gap:8px;font-size:13px">
        <i style="width:10px;height:10px;border-radius:3px;background:${PALETTE[i % PALETTE.length]};flex:none"></i>
        <span style="flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(s.name)}</span>
        <b>${s.share >= 1 ? Math.round(s.share) : s.share.toFixed(1).replace('.', ',')}%</b>
      </div>`).join('')}</div>
  </div>`;
}

function mini(icon, label, val, color) {
  return `<div class="mini"><small><span style="color:${color}">${ic(icon, 15, 2)}</span>${label}</small>${val === null ? '<b class="na">Menunggu sinkron</b>' : `<b>${val}</b>`}</div>`;
}
function renderTikTok() {
  const t = DATA.tiktok;
  $('#tiktok').innerHTML = mini('video', 'Video', t.tiktok_videos === null ? null : num(t.tiktok_videos), '#ec4899') +
    mini('eye', 'Tampilan', t.tiktok_views === null ? null : num(t.tiktok_views), '#4f5fe6') +
    mini('heart', 'Suka', t.tiktok_likes === null ? null : num(t.tiktok_likes), '#e5484d');
}
function renderEarnings() {
  const e = DATA.earnings;
  $('#earnSub').textContent = 'Riwayat transaksi · ' + e.month;
  $('#earn').innerHTML = mini('arrowin', 'Pendapatan', e.income === null ? null : (moneyMap(e.income) || 'Rp 0'), '#16a368') +
    mini('arrowout', 'Penarikan', e.withdraw === null ? null : (moneyMap(e.withdraw) || 'Rp 0'), '#e39a1f');
}
function renderSongs() {
  const s = DATA.songs;
  $('#songSub').textContent = s.length ? `${num(DATA.song_count)} lagu dari semua akun` : 'Katalog lagu';
  if (!s.length) { $('#songs').innerHTML = `<div class="empty"><b>Belum ada data lagu</b>${DATA.auto ? 'Sinkron akun SoundOn untuk membaca daftar lagu.' : 'Katalog lagu otomatis baru tersedia untuk SoundOn.'}</div>`; return; }
  const hi = s[0].streams || 1;
  $('#songs').innerHTML = s.slice(0, 6).map((x, i) => `<div class="rowi">
    <span class="rank">${i + 1}</span>
    <div class="t"><b title="${esc(x.title)}">${esc(x.title)}</b><small>${esc(x.artist && x.artist !== x.account ? x.artist + ' · ' + x.account : x.account)}</small>
      <div class="bar"><i style="width:${Math.max(2, x.streams / hi * 100)}%;background:${i ? '#a9b2f5' : 'var(--accent)'}"></i></div></div>
    <div class="v">${num(x.streams)}<small>streams</small></div></div>`).join('');
}
function renderCountries() {
  const c = DATA.countries;
  $('#ctySub').textContent = c.length ? `${DATA.country_count} negara · perkiraan dari Asal Streams` : 'Asal streams';
  if (!c.length) { $('#countries').innerHTML = `<div class="empty"><b>Belum ada data negara</b>${DATA.auto ? 'Aktifkan "Baca juga Asal Streams" di Pengaturan lalu Sinkron.' : 'Perkiraan negara otomatis baru tersedia untuk SoundOn.'}</div>`; return; }
  const hi = c[0].streams || 1;
  $('#countries').innerHTML = c.slice(0, 6).map((x, i) => `<div class="rowi">
    <span class="rank">${esc(x.code.slice(0, 2))}</span>
    <div class="t"><b>${esc(x.name)}</b><small>${x.share.toFixed(1).replace('.', ',')}% dari streams</small>
      <div class="bar"><i style="width:${Math.max(2, x.streams / hi * 100)}%;background:${i ? '#7dd8cf' : 'var(--teal)'}"></i></div></div>
    <div class="v">${num(x.streams)}<small>${x.revenue ? '≈ ' + money(x.revenue, 'IDR') : 'streams'}</small></div></div>`).join('');
}

// Saldo akun (+ keterangan kecil) di sisi kanan baris kartu Pemilik.
function owAmt(acc, note) {
  const has = acc && acc.balance !== null && acc.balance !== undefined;
  const txt = has ? money(acc.balance, acc.currency) : 'saldo belum dibaca';
  const bal = acc ? `<button class="balbtn${has ? '' : ' na'}" data-bal="${esc(acc.id)}" title="Atur saldo ${esc(acc.name)} secara manual">${txt}<i>${ic('pencil', 12, 2)}</i></button>` : `<b class="na">${txt}</b>`;
  return `<div class="amt">${bal}${note ? `<small>${note}</small>` : ''}</div>`;
}
// Atur saldo akun secara manual (dari kartu Pemilik). Memakai aksi account_edit yang sama dengan "Edit akun".
function openBalanceModal(acc, after) {
  if (!APP || !APP.connected) { toast('Aplikasi utama tidak terhubung. Buka tampilan ini dari aplikasi.'); return; }
  const cur = acc.currency === 'USD' ? 'USD' : 'IDR', has = acc.balance !== null && acc.balance !== undefined;
  openModal(`<div class="mh"><span class="badge" style="background:var(--green-soft);color:var(--green)">${ic('wallet', 18, 2)}</span>
      <div><h3>Atur saldo</h3><p>${esc(acc.name)} · #${esc(acc.id)}</p></div></div>
    <div class="form"><div class="g2">
      <label class="fld">Saldo tersedia<input id="blVal" inputmode="decimal" value="${esc(has ? amountText(acc.balance, cur) : '')}" placeholder="mis. 4.160.229 atau 12,50" autocomplete="off"></label>
      <label class="fld">Mata uang<select id="blCur"><option value="IDR" ${cur === 'IDR' ? 'selected' : ''}>Rp · IDR</option><option value="USD" ${cur === 'USD' ? 'selected' : ''}>$ · USD</option></select></label>
    </div></div>
    <div class="facts"><div><span>${ic('alert', 15, 2)}</span><span style="color:inherit;margin:0;flex:1;min-width:0;line-height:1.45">Sinkron berikutnya (dengan "Baca juga Saldo") akan mengganti angka ini dengan saldo terbaru dari SoundOn.</span></div></div>
    <div class="ferr" id="blErr"></div>
    <div class="mact"><button class="btn ghost" id="blCancel">Batal</button>
      <button class="btn primary" id="blGo">${ic('check', 15, 2)}Simpan saldo</button></div>`);
  const inp = $('#blVal'); inp.focus(); inp.select();
  $('#blCancel').onclick = closeModal;
  const save = async () => {
    const c = $('#blCur').value, v = parseAmount(inp.value, c);
    if (v === null) { $('#blErr').textContent = 'Isi saldo. Isi 0 bila memang kosong.'; return; }
    if (isNaN(v) || v < 0 || v > 1e12) { $('#blErr').textContent = 'Saldo harus angka. Contoh Rp: 4.160.229 · $: 12,50'; return; }
    $('#blErr').textContent = '';
    try { await doAction({action: 'account_edit', id: acc.id, balance: v, currency: c}, $('#blGo'), 'Menyimpan…'); closeModal(); STAMP = null; (after || load)(true); }
    catch (e) { $('#blErr').textContent = e.message; }
  };
  $('#blGo').onclick = save;
  inp.onkeydown = e => { if (e.key === 'Enter') save(); };
}
// Buka rincian akun dari halaman mana pun (data tabel Akun dimuat bila belum ada).
async function openAccountById(id) {
  try {
    if (!AK || !AK.rows.some(r => String(r.id) === String(id))) AK = await api('/api/accounts?month=' + encodeURIComponent($('#month').value || ''));
  } catch (e) { toast(e.message); return; }
  const r = AK.rows.find(x => String(x.id) === String(id));
  if (!r) { toast('Akun tidak ditemukan. Muat ulang halaman.'); return; }
  const order = AK.rows.slice().sort((a, b) => (b.streams ?? -1) - (a.streams ?? -1)).map(x => String(x.id));
  openAccount(r.id, Object.assign({month_label: AK.month_label, color: AVA[order.indexOf(String(r.id)) % AVA.length], auto: AK.auto}, r));
}
function openAccount(id, obj) {
  const a = obj || (DATA && DATA.accounts.find(x => String(x.id) === String(id))); if (!a) return;
  const auto = a.auto !== undefined ? a.auto : !!(DATA ? DATA.auto : true);
  const mlabel = a.month_label || (DATA && DATA.month_label) || '';
  const days = [], today = new Date();
  for (let i = 13; i >= 0; i--) { const d = new Date(today); d.setDate(d.getDate() - i); days.push(d); }
  const vals = a.spark, hi = Math.max(1, ...vals.filter(v => v !== null));
  const bars = vals.map((v, i) => `<div title="${days[i].toLocaleDateString('id-ID')}: ${v === null ? 'tidak ada data' : num(v)}" style="flex:1;display:flex;flex-direction:column;align-items:center;gap:6px">
      <div style="height:120px;width:100%;display:flex;align-items:flex-end"><div class="vbar" style="--i:${i};width:100%;border-radius:6px 6px 3px 3px;background:${v === null ? 'var(--soft2)' : 'linear-gradient(180deg,#7d8bff,#4f5fe6)'};height:${v === null ? 4 : Math.max(4, v / hi * 120)}px"></div></div>
      <small style="color:var(--muted);font-size:10.5px">${days[i].getDate()}</small></div>`).join('');
  const total14 = vals.reduce((s, v) => s + (v || 0), 0);
  $('#modal').innerHTML = `<button class="x" id="mx">${ic('x', 16, 2)}</button>
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:18px">
      <div class="avatar" style="background:${a.color || 'var(--accent)'}">${esc((a.name || '?').charAt(0).toUpperCase())}</div>
      <div><h3 style="margin:0;font-size:19px">${esc(a.name)}</h3><small style="color:var(--muted)">${esc(a.category)} · #${esc(a.id)} · ${mlabel}</small></div>
    </div>
    <div class="grid minis" style="margin-bottom:18px">
      ${mini('music', 'Streams', a.streams === null ? null : num(a.streams), '#4f5fe6')}
      ${mini('headphones', 'Pendengar', a.listeners === null || a.listeners === undefined ? null : num(a.listeners), '#0ea5a4')}
      ${mini('wallet', 'Saldo', a.balance === null ? null : money(a.balance, a.currency), '#16a368')}
    </div>
    <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px">
      <b>Streams 14 hari terakhir</b><small style="color:var(--muted)">total ${num(total14)}</small></div>
    <div style="display:flex;gap:6px">${bars}</div>
    ${auto ? loginBox(a.login) : ''}
    <div class="acts">
      <button class="btn primary" id="maEdit">${ic('pencil', 15, 2)}Edit akun</button>
      ${auto ? `<button class="btn" id="maUpload">${ic('upload', 15, 2)}Unggah lagu</button>` : ''}
      ${auto ? `<button class="btn" id="maSync">${ic('sync', 15, 2)}Sinkron akun ini</button>` : ''}
      ${auto ? `<button class="btn ghost" id="maOpen">${ic('external', 15, 2)}Buka Chrome / login</button>` : ''}
      <button class="btn ghost" id="maDaily">${ic('calendar', 15, 2)}Data per hari</button>
      <span class="spacer"></span>
      <button class="btn ghost" id="maDel" style="color:var(--red-ink)">${ic('trash', 15, 2)}Hapus akun</button>
    </div>`;
  $('#veil').classList.add('show');
  $('#mx').onclick = closeModal;
  $('#maEdit').onclick = () => openEditModal(a.id);
  $('#maDaily').onclick = () => openDaily(a.id);
  $('#maDel').onclick = () => openDeleteAccounts([a.id]);
  if (auto) {
    $('#maSync').onclick = () => openSyncModal([a.id], a.name);
    $('#maUpload').onclick = e => uploadForAccount(a.id, e.currentTarget);
    $('#maOpen').onclick = e => doAction({action: 'account_open', id: a.id}, e.currentTarget);
    $('#maLogin').onclick = () => openLoginEdit(a);
    const lr = $('#maLoginRun');
    if (lr) lr.onclick = async e => {
      if (APP && APP.running) { toast('Tunggu sinkron/login yang sedang berjalan selesai.'); return; }
      try { await doAction({action: 'login_run', ids: [a.id]}, e.currentTarget, 'Memulai…'); closeModal(); } catch (x) {}
    };
  }
}
function loginTag(l) {
  if (!l) return '';
  const bad = l.last && !l.last.ok;
  const tip = l.email + (l.last ? ' · ' + (l.last.ok ? 'berhasil' : 'gagal: ' + l.last.msg) + ' · ' + l.last.at : ' · belum pernah dipakai');
  return `<small class="lk ${bad ? 'bad' : ''}" title="${esc(tip)}">${ic('key', 12, 2.2)}${bad ? 'Login otomatis gagal' : 'Login otomatis'}</small>`;
}
function loginBox(l) {
  const bad = l && l.last && !l.last.ok;
  const sub = !l ? 'Simpan email + kata sandi SoundOn agar akun ini login sendiri saat sesinya habis.'
    : esc(l.email) + (l.last ? ' · ' + (l.last.ok ? 'terakhir berhasil' : 'gagal: ' + esc(l.last.msg)) + ' · ' + esc(l.last.at) : ' · belum pernah dipakai');
  return `<div class="lbox ${bad ? 'bad' : ''}"><span class="lic">${ic('key', 17, 2)}</span>
    <div class="tx"><b>${!l ? 'Belum ada data login' : bad ? 'Login otomatis gagal' : 'Login otomatis aktif'}</b><small title="${sub.replace(/"/g, '&quot;')}">${sub}</small></div>
    ${l ? `<button class="btn ghost" id="maLoginRun">${ic('sync', 14, 2)}Login sekarang</button>` : ''}
    <button class="btn ghost" id="maLogin">${l ? 'Ubah' : 'Atur'}</button></div>`;
}
function afterLoginChange() {
  load(true);
  pollApp();
}
function needApp() {
  if (!APP || !APP.connected) { toast('Aplikasi utama tidak terhubung. Buka tampilan ini dari aplikasi SoundOn.'); return false; }
  return true;
}
function openLoginEdit(a) {
  if (!needApp()) return;
  const has = !!a.login;
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('key', 18, 2)}</span>
      <div><h3>Data login · ${esc(a.name)}</h3><p>Dipakai untuk login otomatis ke SoundOn</p></div></div>
    <div class="form">
      <label class="fld">Email SoundOn<input id="leEmail" type="email" maxlength="254" autocomplete="off" spellcheck="false"></label>
      <label class="fld">Kata sandi<span class="pwrow"><input id="lePw" type="password" maxlength="254" autocomplete="new-password"
        placeholder="${has ? 'Ketik kata sandi (yang tersimpan tidak ditampilkan)' : ''}"><button class="btn ghost" id="leShow" type="button">${ic('eye', 15, 2)}</button></span></label>
    </div>
    <div class="facts"><div><span>${ic('check', 15, 2)}</span>Disimpan terenkripsi di PC ini (pengaman Windows) dan hanya diketik ke formulir login SoundOn di Chrome akun ini.</div></div>
    <div class="ferr" id="leErr"></div>
    <div class="mact">${has ? `<button class="btn ghost" id="leDel" style="color:var(--red)">${ic('trash', 15, 2)}Hapus data login</button><span class="spacer"></span>` : ''}
      <button class="btn ghost" id="leCancel">Batal</button><button class="btn primary" id="leSave">${ic('key', 15, 2)}Simpan & login</button></div>`);
  $('#leCancel').onclick = closeModal;
  $('#leShow').onclick = () => { const i = $('#lePw'); i.type = i.type === 'password' ? 'text' : 'password'; };
  if (has) post('/api/action', {action: 'login_get_email', id: a.id}).then(d => { if (!$('#leEmail').value) $('#leEmail').value = d.email || ''; }).catch(() => {});
  setTimeout(() => $(has ? '#lePw' : '#leEmail').focus(), 60);
  $('#leSave').onclick = async e => {
    $('#leErr').textContent = '';
    const email = $('#leEmail').value.trim(), pw = $('#lePw').value;
    if (!email) { $('#leErr').textContent = 'Isi email SoundOn.'; return; }
    if (!pw) { $('#leErr').textContent = 'Isi kata sandi.'; return; }
    try { await doAction({action: 'login_set', id: a.id, email, password: pw, login: true}, e.currentTarget, 'Menyimpan…'); closeModal(); afterLoginChange(); }
    catch (x) { $('#leErr').textContent = x.message; }
  };
  const del = $('#leDel');
  if (del) del.onclick = async e => {
    if (!del.dataset.sure) { del.dataset.sure = '1'; del.innerHTML = ic('trash', 15, 2) + 'Klik lagi untuk menghapus'; return; }
    try { await doAction({action: 'login_remove', id: a.id}, e.currentTarget, 'Menghapus…'); closeModal(); afterLoginChange(); }
    catch (x) { $('#leErr').textContent = x.message; }
  };
}
function openLoginImport() {
  if (!needApp()) return;
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('key', 18, 2)}</span>
      <div><h3>Tambah akun & login</h3><p>Isi nama akun, email, dan kata sandi SoundOn — akun langsung masuk daftar lalu login sendiri</p></div></div>
    <div class="facts">
      <div><span>${ic('check', 15, 2)}</span><p style="margin:0">Satu akun per baris: <b>nama akun</b>, <b>email</b>, <b>kata sandi</b>. Salin 3 kolom langsung dari Excel / Google Sheets, atau pisahkan dengan koma / titik koma.</p></div>
      <div><span>${ic('check', 15, 2)}</span>Nama yang belum ada dibuat sebagai akun baru; nama yang sudah ada diganti data loginnya. Kata sandi disimpan terenkripsi di PC ini.</div>
    </div>
    <label class="fld" style="margin-top:14px">Daftar akun<textarea id="liText" rows="5" spellcheck="false" autocomplete="off"
      placeholder="Jonathan Leslie Powers&#9;email@hotmail.com&#9;kata-sandi&#10;Coop John Jason, email@hotmail.com, kata-sandi"></textarea></label>
    <div class="lirow"><label class="btn ghost" style="cursor:pointer">${ic('folder', 15, 2)}Pilih berkas .csv / .txt<input type="file" id="liFile" accept=".csv,.txt,.tsv" hidden></label>
      <small class="muted" id="liInfo"></small></div>
    <div id="liPrev" style="display:none"></div>
    <div class="ferr" id="liErr"></div>
    <div class="mact"><small class="muted" id="liSum"></small><span class="spacer"></span>
      <button class="btn ghost" id="liCancel">Batal</button><button class="btn primary" id="liSave" disabled>${ic('key', 15, 2)}Tambah & login</button></div>`);
  $('#modal').classList.add('wide');
  let rows = [], seq = 0, timer = null;
  const text = () => $('#liText').value;
  const render = () => {
    const ok = rows.filter(r => !r.problem), nw = ok.filter(r => !r.account_id).length;
    if (!rows.length) { $('#liPrev').style.display = 'none'; $('#liSum').textContent = ''; }
    else {
      $('#liPrev').style.display = '';
      $('#liPrev').innerHTML = `<div class="tr h lp-grid"><span>Baris</span><span>Nama akun</span><span>Email</span></div>` +
        rows.map(r => `<div class="tr r lp-grid${r.problem ? ' bad' : ''}"><span class="muted">${r.line}</span>
          <span class="nm" title="${esc(r.name)}"><b>${esc(r.name) || '<span class="muted">—</span>'}</b>
            <small>${r.problem ? '' : r.account_id ? 'sudah ada · data login diganti' : 'akun baru'}</small></span>
          <span class="nm" title="${esc(r.problem || r.email)}">${r.problem ? `<small class="err">${esc(r.problem)}</small>` : esc(r.email)}</span></div>`).join('');
      const bad = rows.length - ok.length;
      $('#liSum').textContent = ok.length ? `${nw ? nw + ' akun baru' : ''}${nw && ok.length > nw ? ' · ' : ''}${ok.length > nw ? (ok.length - nw) + ' sudah ada' : ''}${bad ? ' · ' + bad + ' baris dilewati' : ''}` : (bad ? bad + ' baris belum lengkap' : '');
    }
    $('#liSave').disabled = !ok.length;
    $('#liSave').innerHTML = ic('key', 15, 2) + (ok.length ? `Tambah & login ${ok.length} akun` : 'Tambah & login');
  };
  const check = async () => {
    const my = ++seq, t = text();
    $('#liErr').textContent = '';
    if (!t.trim()) { rows = []; render(); return; }
    try {
      const d = await post('/api/action', {action: 'login_preview', text: t});
      if (my === seq) { rows = d.rows; render(); }
    } catch (x) { if (my === seq) { rows = []; render(); $('#liErr').textContent = x.message; } }
  };
  $('#liText').oninput = () => { clearTimeout(timer); timer = setTimeout(check, 350); };
  $('#liFile').onchange = () => {
    const f = $('#liFile').files[0]; if (!f) return;
    if (f.size > 300000) { $('#liErr').textContent = 'Berkas terlalu besar (maksimal 300 KB).'; return; }
    const rd = new FileReader();
    rd.onload = () => { $('#liText').value = String(rd.result || ''); $('#liInfo').textContent = f.name; check(); };
    rd.readAsText(f);
  };
  $('#liCancel').onclick = closeModal;
  $('#liSave').onclick = async e => {
    $('#liErr').textContent = '';
    clearTimeout(timer);
    try { await doAction({action: 'login_import', text: text()}, e.currentTarget, 'Menyimpan…'); closeModal(); STAMP = null; afterLoginChange(); }
    catch (x) { $('#liErr').textContent = x.message; }
  };
  setTimeout(() => $('#liText').focus(), 60);
}
function openLoginAllModal() {
  if (!needApp()) return;
  if (APP.running) { toast('Tunggu sinkron/login yang sedang berjalan selesai · ' + (APP.text || '')); return; }
  const n = APP.logins || 0;
  if (!n) { toast('Belum ada data login. Impor data login lebih dulu.'); openLoginImport(); return; }
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('key', 18, 2)}</span>
      <div><h3>Login otomatis semua akun</h3><p>${n} akun SoundOn dengan data login tersimpan</p></div></div>
    <div class="facts">
      <div><span>${ic('check', 15, 2)}</span>Akun yang sesinya masih aktif dilewati, tidak diisi ulang.</div>
      <div><span>${ic('check', 15, 2)}</span>Chrome akun yang tertutup dibuka diperkecil, lalu ditutup lagi.</div>
      <div><span>${ic('check', 15, 2)}</span>Bila SoundOn meminta verifikasi, jendela Chrome akun itu muncul. Selesaikan dalam 2 menit.</div>
      <div><span>${ic('check', 15, 2)}</span>Akun yang ditolak SoundOn (email/sandi salah) tidak dicoba ulang agar tidak terkunci.</div>
    </div>
    <div class="ferr" id="laErr"></div>
    <div class="mact"><button class="btn ghost" id="laCancel">Batal</button><button class="btn primary" id="laGo">${ic('key', 15, 2)}Mulai login</button></div>
    <p style="color:var(--muted);font-size:12px;margin:12px 0 0">Sinkron juga login sendiri saat menemukan akun "Perlu login" (Pengaturan › Sinkron otomatis).</p>`);
  $('#laCancel').onclick = closeModal;
  $('#laGo').onclick = async e => {
    try { await doAction({action: 'login_run'}, e.currentTarget, 'Memulai…'); closeModal(); } catch (x) { $('#laErr').textContent = x.message; }
  };
}
function fmtSize(n) {
  n = +n || 0;
  if (n >= 1073741824) return (n / 1073741824).toFixed(1).replace('.', ',') + ' GB';
  if (n >= 1048576) return Math.round(n / 1048576) + ' MB';
  if (n >= 1024) return Math.round(n / 1024) + ' KB';
  return n + ' B';
}
async function openResetModal(e) {
  if (!needApp()) return;
  const btn = e && e.currentTarget;
  let info;
  busy(btn, true, 'Membuka…');
  try { info = await post('/api/action', {action: 'data_reset_info'}); } catch (x) { toast('Hapus data: ' + x.message); return; }
  finally { busy(btn, false); }
  if (info.busy) { toast('Tunggu sinkron/login yang sedang berjalan selesai dulu.'); return; }
  let mode = 'semua';
  openModal(`<div class="mh"><span class="badge" style="background:var(--red-soft);color:var(--red-ink)">${ic('trash', 18, 2)}</span>
      <div><h3>Hapus data dashboard</h3><p>${info.accounts} akun · ${info.logins || 0} data login · ${info.profiles} profil Chrome · folder data <span id="rsTotal">menghitung…</span></p></div></div>
    <div class="rsopts">
      <label class="rsopt"><input type="radio" name="rsMode" value="semua" checked>
        <div><b>Hapus semua akun</b><small>Semua akun, data login, profil Chrome tiap akun, pemilik, inventaris HP, antrean unggah, riwayat sinkron, dan cadangan lama dihapus. Dashboard kembali kosong; tambahkan akun lagi lewat Akun › Tambah &amp; login.</small>
        <em id="rsFreeS">menghitung ruang yang dibebaskan…</em></div></label>
      <label class="rsopt"><input type="radio" name="rsMode" value="angka">
        <div><b>Nolkan angka saja</b><small>Akun, nama, kategori, dan data login tetap. Streams, saldo, royalti, lagu, notifikasi, dan riwayat sinkron dikosongkan; Sinkron mengisinya lagi.</small>
        <em id="rsFreeA">menghitung…</em></div></label>
    </div>
    ${info.chrome_running ? `<div class="facts"><div><span>${ic('alert', 15, 2)}</span>${info.chrome_running} jendela Chrome akun masih terbuka. Tutup dulu agar profilnya ikut terhapus.</div></div>` : ''}
    <label class="fld" style="margin-top:14px"><span>Ketik <b style="color:var(--red-ink)">HAPUS</b> untuk mengonfirmasi</span><input id="rsConfirm" autocomplete="off" spellcheck="false" placeholder="HAPUS"></label>
    <div class="ferr" id="rsErr"></div>
    <div class="mact"><button class="btn ghost" id="rsCancel">Batal</button><button class="btn danger" id="rsGo" disabled>${ic('trash', 15, 2)}Hapus semua akun</button></div>
    <p style="color:var(--muted);font-size:12px;margin:12px 0 0">Pengaturan aplikasi dan kata sandi aplikasi tidak dihapus. Salinan data (tanpa kata sandi SoundOn dan profil Chrome) disimpan di folder data › arsip_reset_….</p>`);
  const sync = () => {
    mode = (document.querySelector('input[name="rsMode"]:checked') || {}).value || 'semua';
    document.querySelectorAll('.rsopt').forEach(l => l.classList.toggle('on', l.querySelector('input').checked));
    $('#rsGo').innerHTML = ic('trash', 15, 2) + (mode === 'semua' ? 'Hapus semua akun' : 'Nolkan angka');
    $('#rsGo').disabled = $('#rsConfirm').value.trim().toUpperCase() !== 'HAPUS';
  };
  document.querySelectorAll('input[name="rsMode"]').forEach(r => r.onchange = sync);
  $('#rsConfirm').oninput = sync; sync();
  $('#rsCancel').onclick = closeModal;
  post('/api/action', {action: 'data_reset_info', sizes: true}).then(z => {
    if (!$('#rsTotal')) return;
    $('#rsTotal').textContent = fmtSize(z.total);
    $('#rsFreeS').textContent = '± ' + fmtSize(z.free_semua) + ' dibebaskan';
    $('#rsFreeA').textContent = '± ' + fmtSize(z.free_angka) + ' dibebaskan';
  }).catch(() => { if ($('#rsTotal')) { $('#rsTotal').textContent = '—'; $('#rsFreeS').textContent = $('#rsFreeA').textContent = ''; } });
  $('#rsGo').onclick = async e => {
    $('#rsErr').textContent = '';
    try {
      $('#rsErr').style.color = 'var(--dim)';
      $('#rsErr').textContent = 'Menghapus… dengan banyak profil Chrome ini bisa beberapa menit. Jangan tutup aplikasi.';
      $('#rsCancel').disabled = true;
      await doAction({action: 'data_reset', mode, confirm: $('#rsConfirm').value}, e.currentTarget, 'Menghapus…');
      closeModal(); STAMP = null;
      if (CUR === 'pengaturan') loadSettings(true).catch(() => {});
      load(true);
    } catch (x) { $('#rsErr').style.color = ''; $('#rsErr').textContent = x.message; $('#rsCancel').disabled = false; }
  };
  setTimeout(() => $('#rsConfirm').focus(), 60);
}
function closeModal() { $('#veil').classList.remove('show'); }
$('#veil').addEventListener('click', e => { if (e.target.id === 'veil') closeModal(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

/* ---------- halaman Akun */
let AK = null, AK_CAT = 'Semua', AK_OWNER = '', AK_NEW = null;   // AK_NEW: id akun yang baru ditambahkan (disorot sekali)
const STATUS_RANK = {GAGAL: 0, LOGIN: 1, LEWATI: 2, null: 3, undefined: 3, OK: 4};
function akKpis(rows) {
  const has = rows.filter(r => r.streams !== null);
  const sum = k => rows.reduce((s, r) => s + (r[k] || 0), 0);
  const bal = {}, cnt = {};
  rows.forEach(r => { if (r.balance !== null) { const c = String(r.currency || 'IDR').toUpperCase(); bal[c] = (bal[c] || 0) + r.balance; cnt[c] = (cnt[c] || 0) + 1; } });
  const attention = rows.filter(r => r.status === 'LOGIN' || r.status === 'GAGAL').length;
  return [
    kpiCard({label:'Streams', icon:'music', color:'#4f5fe6', soft:'#e8ebfd', value: num(sum('streams')), foot: `${has.length} akun ada data ${AK.month_label}`}),
    kpiCard({label:'Pendengar', icon:'headphones', color:'#0ea5a4', soft:'#ddf5f3', value: num(sum('listeners')), foot: 'gabungan akun yang tampil'}),
    ...saldoCards(bal, cnt, null),
    kpiCard({label:'Perlu perhatian', icon:'bell', color: attention ? '#e5484d' : '#16a368', soft: attention ? '#fde8e9' : '#e1f5ec',
             value: String(attention), foot: attention ? 'perlu login atau gagal sinkron' : 'semua akun aman'})
  ].join('');
}
function renderAkun() {
  if (!AK) return;
  const q = $('#akQ').value.trim().toLowerCase(), sort = $('#akSort').value;
  let rows = AK.rows.filter(r => (AK_CAT === 'Semua' || r.category === AK_CAT) &&
    (!AK_OWNER || (AK_OWNER === '__none' ? !(r.owners || []).length : (r.owners || []).includes(AK_OWNER))) &&
    (!q || r.name.toLowerCase().includes(q) || String(r.id).includes(q)));
  const by = {
    streams: (a, b) => (b.streams ?? -1) - (a.streams ?? -1),
    streams_asc: (a, b) => (a.streams ?? Infinity) - (b.streams ?? Infinity),
    listeners: (a, b) => (b.listeners ?? -1) - (a.listeners ?? -1),
    balance: (a, b) => a.currency.localeCompare(b.currency) || (b.balance ?? -1) - (a.balance ?? -1),
    status: (a, b) => (STATUS_RANK[a.status] - STATUS_RANK[b.status]) || (b.streams ?? -1) - (a.streams ?? -1),
    name: (a, b) => a.name.localeCompare(b.name, 'id')
  };
  rows.sort(by[sort] || by.streams);
  $('#akKpis').innerHTML = akKpis(rows);
  const hi = Math.max(1, ...rows.map(r => r.streams || 0));
  const colorOf = {}; AK.rows.slice().sort((a, b) => (b.streams ?? -1) - (a.streams ?? -1)).forEach((r, i) => colorOf[r.id] = AVA[i % AVA.length]);
  AK_SEL.forEach(id => { if (!AK.rows.some(r => String(r.id) === id)) AK_SEL.delete(id); });
  const nSelShown = rows.filter(r => AK_SEL.has(String(r.id))).length;
  const head = `<div class="tr h ak-grid"><label class="ck" title="Pilih semua yang tampil"><input type="checkbox" id="akAll" ${rows.length && nSelShown === rows.length ? 'checked' : ''}></label><span class="c-no">#</span><span>Akun</span><span>Status</span><span class="num">Streams</span>
    <span class="num c-lis">Pendengar</span><span class="num c-song">Lagu</span><span class="num c-art">Artis</span><span class="num c-hp">HP</span>
    <span class="num">Saldo</span><span class="num c-spark">14 hari</span></div>`;
  const body = rows.map((r, i) => `<div class="tr r click ak-grid${AK_SEL.has(String(r.id)) ? ' sel' : ''}" data-id="${esc(r.id)}">
    <label class="ck"><input type="checkbox" data-ck="${esc(r.id)}" ${AK_SEL.has(String(r.id)) ? 'checked' : ''}></label>
    <span class="c-no muted">${i + 1}</span>
    <div class="who"><span class="av" style="background:${colorOf[r.id]}">${esc((r.name || '?').trim().charAt(0).toUpperCase())}</span>
      <div><b title="${esc(r.name)}">${esc(r.name)}</b><small>#${esc(r.id)} · ${esc(r.category)}</small></div></div>
    <div>${statusChip(r.status)}<small class="muted" style="display:block;font-size:11.5px;margin-top:4px">${shortTime(r.last_sync)}</small>${loginTag(r.login)}</div>
    <div class="num"><b>${r.streams === null ? '<span class="muted">—</span>' : num(r.streams) + (r.approx ? ' ≈' : '')}</b>
      <div class="mbar"><i style="width:${r.streams ? Math.max(3, r.streams / hi * 100) : 0}%;background:${colorOf[r.id]}"></i></div></div>
    <span class="num c-lis">${r.listeners === null || r.listeners === undefined ? '<span class="muted">—</span>' : num(r.listeners)}</span>
    <span class="num c-song">${r.songs ? num(r.songs) : '<span class="muted">—</span>'}</span>
    <span class="num c-art">${r.artists ? num(r.artists) : '<span class="muted">—</span>'}</span>
    <span class="num c-hp">${r.phones ? num(r.phones) : '<span class="muted">—</span>'}</span>
    <span class="num">${r.balance === null ? '<span class="muted">Belum dibaca</span>' : '<b>' + money(r.balance, r.currency) + '</b>'}</span>
    <span class="num c-spark">${spark(r.spark, colorOf[r.id], 88, 30) || '<span class="muted">—</span>'}</span>
  </div>`).join('');
  $('#akTable').innerHTML = rows.length ? head + body :
    `<div class="empty"><b>Tidak ada akun yang cocok</b>Ubah kata pencarian atau kategori.</div>`;
  const tot = rows.reduce((s, r) => s + (r.streams || 0), 0);
  $('#akFoot').innerHTML = `<span><b>${rows.length}</b> dari ${AK.rows.length} akun ditampilkan · klik baris untuk rincian 14 hari</span><span>Total streams <b>${num(tot)}</b></span>`;
  document.querySelectorAll('#akTable .tr.r').forEach(el => el.onclick = e => {
    if (e.target.closest('.ck')) return;
    const r = AK.rows.find(x => String(x.id) === el.dataset.id);
    if (r) openAccount(r.id, Object.assign({month_label: AK.month_label, color: colorOf[r.id], auto: AK.auto}, r));
  });
  document.querySelectorAll('#akTable [data-ck]').forEach(cb => cb.onchange = () => {
    const id = cb.dataset.ck;
    if (cb.checked) AK_SEL.add(id); else AK_SEL.delete(id);
    cb.closest('.tr').classList.toggle('sel', cb.checked);
    syncAkAll(rows); renderAkSel();
  });
  const all = $('#akAll');
  if (all) all.onchange = () => { rows.forEach(r => all.checked ? AK_SEL.add(String(r.id)) : AK_SEL.delete(String(r.id))); renderAkun(); };
  syncAkAll(rows); renderAkSel();
  if (AK_NEW !== null) {
    const el = document.querySelector(`#akTable .tr.r[data-id="${CSS.escape(String(AK_NEW))}"]`);
    if (el) {
      AK_NEW = null;
      el.classList.add('newrow');
      requestAnimationFrame(() => el.scrollIntoView({block: 'center', behavior: 'smooth'}));
      setTimeout(() => el.classList.remove('newrow'), 4200);
    }
  }
}
let AK_SEL = new Set();
function syncAkAll(rows) {
  const all = $('#akAll'); if (!all) return;
  const n = rows.filter(r => AK_SEL.has(String(r.id))).length;
  all.checked = rows.length > 0 && n === rows.length; all.indeterminate = n > 0 && n < rows.length;
}
function renderAkSel() {
  const n = AK_SEL.size, bar = $('#akSel');
  if (bar.parentNode !== document.body) document.body.appendChild(bar);   // 'fixed' di dalam kartu kaca ikut kartu
  bar.classList.toggle('show', n > 0 && !$('#pg-akun').hidden);
  if (!n) return;
  $('#akSelN').textContent = n + ' akun dipilih';
  const auto = AK && AK.auto;
  $('#akSelSync').style.display = $('#akSelLogin').style.display = auto ? '' : 'none';
  $('#akSelSync').innerHTML = ic('sync', 15, 2) + 'Sinkron';
  $('#akSelLogin').innerHTML = ic('key', 15, 2) + 'Login';
  $('#akSelDel').innerHTML = ic('trash', 15, 2) + 'Hapus';
  $('#akSelClear').innerHTML = ic('x', 15, 2) + 'Batal pilih';
  const ids = [...AK_SEL];
  $('#akSelSync').onclick = () => openSyncModal(ids, n + ' akun terpilih');
  $('#akSelLogin').onclick = async e => {
    if (APP && APP.running) { toast('Tunggu sinkron/login yang sedang berjalan selesai.'); return; }
    try { await doAction({action: 'login_run', ids}, e.currentTarget, 'Memulai…'); } catch (x) {}
  };
  $('#akSelDel').onclick = () => openDeleteAccounts(ids);
  $('#akSelClear').onclick = () => { AK_SEL.clear(); renderAkun(); };
}
function openDeleteAccounts(ids) {
  if (!needApp()) return;
  if (APP && APP.running) { toast('Tunggu sinkron/login yang sedang berjalan selesai, lalu hapus akun.'); return; }
  const src = (AK && AK.rows) || (DATA && DATA.accounts) || [];
  const list = ids.map(id => src.find(r => String(r.id) === String(id)) || {id, name: 'Akun #' + id});
  const many = list.length > 1;
  openModal(`<div class="mh"><span class="badge" style="background:var(--red-soft);color:var(--red-ink)">${ic('trash', 18, 2)}</span>
      <div><h3>${many ? 'Hapus ' + list.length + ' akun' : 'Hapus akun'}</h3><p>Dihapus permanen dari dashboard ini</p></div></div>
    <ul class="dellist">${list.slice(0, 50).map(a => `<li><span>${esc(a.name)}</span><small>#${esc(a.id)}${a.category ? ' · ' + esc(a.category) : ''}</small></li>`).join('')}
      ${list.length > 50 ? `<li><small>…dan ${list.length - 50} akun lainnya</small></li>` : ''}</ul>
    <div class="facts">
      <div><span>${ic('alert', 15, 2)}</span>Akun, angkanya, data login (email &amp; kata sandi), dan profil Chrome-nya ikut dihapus.</div>
      <div><span>${ic('check', 15, 2)}</span>Akun di situs SoundOn tidak terpengaruh. Lagu, saldo, dan royalti di SoundOn tetap ada.</div>
      <div><span>${ic('check', 15, 2)}</span>Salinan data akun (tanpa kata sandi) disimpan di folder data › arsip_hapus_akun.</div>
    </div>
    ${many ? `<label class="fld" style="margin-top:14px"><span>Ketik <b style="color:var(--red-ink)">HAPUS</b> untuk mengonfirmasi</span><input id="daConfirm" autocomplete="off" spellcheck="false" placeholder="HAPUS"></label>` : ''}
    <div class="ferr" id="daErr"></div>
    <div class="mact"><button class="btn ghost" id="daCancel">Batal</button><button class="btn danger" id="daGo" ${many ? 'disabled' : ''}>${ic('trash', 15, 2)}${many ? 'Hapus ' + list.length + ' akun' : 'Hapus akun'}</button></div>
    <p style="color:var(--muted);font-size:12px;margin:12px 0 0">Tutup dulu jendela Chrome akun yang akan dihapus. Akun yang Chrome-nya masih terbuka dilewati.</p>`);
  $('#daCancel').onclick = closeModal;
  const cf = $('#daConfirm');
  if (cf) { cf.oninput = () => { $('#daGo').disabled = cf.value.trim().toUpperCase() !== 'HAPUS'; }; cf.focus(); }
  $('#daGo').onclick = async e => {
    $('#daErr').textContent = '';
    try {
      const d = await doAction({action: 'account_delete', ids: list.map(a => String(a.id))}, e.currentTarget, 'Menghapus…');
      if (d) (d.skipped && d.skipped.length ? ids.filter(id => !d.skipped_ids || d.skipped_ids.includes(String(id)) === false) : ids).forEach(id => AK_SEL.delete(String(id)));
      closeModal();
      STAMP = null; load(true);
    } catch (x) { $('#daErr').textContent = x.message; }
  };
}
function renderAkCats() {
  const cats = ['Semua', ...AK.categories];
  if (!cats.includes(AK_CAT)) AK_CAT = 'Semua';
  $('#akCats').innerHTML = cats.map(c => {
    const n = c === 'Semua' ? AK.rows.length : AK.rows.filter(r => r.category === c).length;
    return `<button class="${c === AK_CAT ? 'on' : ''}" data-c="${esc(c)}">${esc(c)} <span class="muted">${n}</span></button>`;
  }).join('');
  document.querySelectorAll('#akCats button').forEach(b => b.onclick = () => { AK_CAT = b.dataset.c; renderAkCats(); renderAkun(); });
}
async function loadAkun(quiet) {
  if (!quiet) $('#akTable').innerHTML = '<div style="padding:14px"><div class="skel" style="height:220px"></div></div>';
  AK = await api('/api/accounts?month=' + encodeURIComponent($('#month').value || ''));
  $('#akSub').textContent = `${AK.rows.length} akun ${AK.distributor} · angka ${AK.month_label}`;
  $('#liveText').textContent = 'Angka ' + AK.month_label;
  setSide(AK.rows.length, AK.rows.filter(r => r.streams !== null).length);
  setDist(AK.distributor);
  const own = AK.owners || [];
  if (AK_OWNER && AK_OWNER !== '__none' && !own.includes(AK_OWNER)) AK_OWNER = '';
  $('#akOwnerCtl').style.display = own.length ? '' : 'none';
  $('#akOwner').innerHTML = `<option value="">Semua</option>` + own.map(o => `<option ${o === AK_OWNER ? 'selected' : ''}>${esc(o)}</option>`).join('') +
    `<option value="__none" ${AK_OWNER === '__none' ? 'selected' : ''}>Belum ditentukan</option>`;
  $('#akLogin').style.display = $('#akLoginAll').style.display = AK.auto ? '' : 'none';
  renderAkCats(); renderAkun();
}

/* ---------- halaman Lagu */
let LG = null, LG_LIMIT = 100;
function coverHtml(s, i) {
  const col = AVA[i % AVA.length], ch = esc((s.title || '?').trim().charAt(0).toUpperCase());
  return s.cover
    ? `<img class="cover" src="${esc(s.cover)}" alt="" loading="lazy" referrerpolicy="no-referrer" data-fb="${ch}" data-col="${col}">`
    : `<span class="cover" style="background:${col}">${ch}</span>`;
}
function renderLagu() {
  if (!LG) return;
  const q = $('#lgQ').value.trim().toLowerCase(), acc = $('#lgAcc').value, sort = $('#lgSort').value;
  let list = LG.songs.filter(s => (!acc || String(s.account_id) === acc) &&
    (!q || (s.title + ' ' + s.version + ' ' + s.artist + ' ' + s.account).toLowerCase().includes(q)));
  const by = {
    streams: (a, b) => b.streams - a.streams, tiktok: (a, b) => b.tiktok_views - a.tiktok_views,
    saves: (a, b) => b.saves - a.saves, release: (a, b) => (b.release || '').localeCompare(a.release || ''),
    title: (a, b) => a.title.localeCompare(b.title, 'id')
  };
  list.sort(by[sort] || by.streams);
  const sum = k => list.reduce((s, x) => s + (x[k] || 0), 0);
  const top = list.slice().sort((a, b) => b.streams - a.streams)[0];
  $('#lgKpis').innerHTML = [
    kpiCard({label:'Lagu', icon:'music', color:'#4f5fe6', soft:'#e8ebfd', value: num(list.length), foot: `dari ${LG.accounts.length} akun`}),
    kpiCard({label:'Streams', icon:'headphones', color:'#0ea5a4', soft:'#ddf5f3', value: num(sum('streams')), foot: 'gabungan lagu yang tampil'}),
    kpiCard({label:'TikTok', icon:'video', color:'#ec4899', soft:'#fde7f3', value: num(sum('tiktok_views')), foot: `${num(sum('tiktok_likes'))} suka · ${num(sum('saves'))} disimpan`}),
    kpiCard({label:'Lagu teratas', icon:'heart', color:'#e39a1f', soft:'#fdf1dc', value: top ? esc(top.title) : null, full: top ? top.title : '',
             naText: '—', foot: top ? `${num(top.streams)} streams · ${esc(top.account)}` : ''})
  ].join('');
  const hi = Math.max(1, ...list.map(s => s.streams));
  const head = `<div class="tr h lg-grid"><span>Lagu</span><span class="c-rel">Rilis</span><span class="num">Streams</span><span class="num">TikTok</span><span class="num">Disimpan</span></div>`;
  const body = list.slice(0, LG_LIMIT).map((s, i) => `<div class="tr r lg-grid">
    <div class="who">${coverHtml(s, i)}
      <div><b title="${esc(s.title)}">${esc(s.title)}${s.version ? `<span class="ver2">${esc(s.version)}</span>` : ''}</b>
      <small>${esc(s.artist && s.artist !== s.account ? s.artist + ' · ' + s.account : s.account)}</small></div></div>
    <span class="c-rel muted">${s.release ? tglPanjang(s.release) : '—'}</span>
    <div class="num"><b>${num(s.streams)}</b><div class="mbar"><i style="width:${s.streams ? Math.max(3, s.streams / hi * 100) : 0}%"></i></div></div>
    <div class="num">${s.tiktok_views ? `<b>${num(s.tiktok_views)}</b><small>${num(s.tiktok_likes)} suka</small>` : '<span class="muted">—</span>'}</div>
    <span class="num">${s.saves ? num(s.saves) : '<span class="muted">—</span>'}</span>
  </div>`).join('');
  $('#lgTable').innerHTML = list.length ? head + body :
    `<div class="empty"><b>${LG.songs.length ? 'Tidak ada lagu yang cocok' : 'Belum ada data lagu'}</b>${LG.songs.length ? 'Ubah kata pencarian atau pilihan akun.' : (LG.auto ? 'Daftar lagu dibaca otomatis saat Sinkron akun SoundOn.' : 'Katalog lagu otomatis baru tersedia untuk SoundOn.')}</div>`;
  document.querySelectorAll('#lgTable img.cover').forEach(img => img.onerror = () => {
    const sp = document.createElement('span'); sp.className = 'cover'; sp.style.background = img.dataset.col; sp.textContent = img.dataset.fb;
    img.replaceWith(sp);
  });
  $('#lgFoot').innerHTML = `<span>Menampilkan <b>${Math.min(LG_LIMIT, list.length)}</b> dari ${list.length} lagu${LG.updated ? ' · daftar lagu diperbarui ' + shortTime(LG.updated) : ''}</span>` +
    (list.length > LG_LIMIT ? `<button class="btn" id="lgMore">${ic('chevron', 16, 2)}Tampilkan ${Math.min(100, list.length - LG_LIMIT)} lagi</button>` : '<span></span>');
  const m = $('#lgMore'); if (m) m.onclick = () => { LG_LIMIT += 100; renderLagu(); };
}
async function loadLagu(quiet) {
  if (!quiet) $('#lgTable').innerHTML = '<div style="padding:14px"><div class="skel" style="height:220px"></div></div>';
  LG = await api('/api/songs');
  const cur = $('#lgAcc').value;
  $('#lgAcc').innerHTML = '<option value="">Semua akun</option>' + LG.accounts.map(a => `<option value="${esc(a.id)}">${esc(a.name)}</option>`).join('');
  if ([...$('#lgAcc').options].some(o => o.value === cur)) $('#lgAcc').value = cur;
  $('#lgSub').textContent = `${num(LG.songs.length)} lagu dari ${LG.accounts.length} akun ${LG.distributor} · semua platform`;
  $('#liveText').textContent = LG.updated ? 'Daftar lagu diperbarui ' + shortTime(LG.updated) : 'Daftar lagu dibaca saat Sinkron';
  setDist(LG.distributor);
  renderLagu();
}

/* ---------- halaman Royalti */
let RY = null, RY_MODE = 'akun', RY_TAB = null, RY_CUR = '', RY_RANGE = '12', RY_INCUR = '';
function axisMoney(v, c) {
  if (c === 'USD') return '$' + (v >= 1000 ? (v / 1000).toFixed(1).replace('.0', '') + 'k' : Math.round(v));
  const a = Math.abs(v), t = x => x.toFixed(1).replace('.', ',').replace(',0', '');
  return (c === 'IDR' ? 'Rp ' : '') + (a >= 1e9 ? t(v / 1e9) + ' M' : a >= 1e6 ? t(v / 1e6) + ' jt' : a >= 1e3 ? t(v / 1e3) + ' rb' : Math.round(v));
}
const BLN = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
const monLabel = m => BLN[+m.slice(5, 7) - 1] + ' ' + m.slice(2, 4);
function stackedBars(svg, labels, series, fmt) {
  const W = svg.clientWidth || 640, H = 250, R = 10, T = 12, B = 30;
  const n = labels.length;
  if (!n) { svg.innerHTML = ''; return; }
  const totals = labels.map((_, i) => series.reduce((s, x) => s + (x.vals[i] || 0), 0));
  let hi = Math.max(...totals) || 1; const mag = Math.pow(10, Math.floor(Math.log10(hi)));
  hi = Math.ceil(hi / mag * 2) / 2 * mag;
  const L = Math.max(44, 16 + 6.6 * Math.max(...[0, 1, 2, 3, 4].map(i => String(fmt(hi * i / 4, true)).length)));
  const every = Math.max(1, Math.ceil(n / 14));
  const slot = (W - L - R) / n, bw = Math.min(34, slot * 0.58);
  const y = v => T + (1 - v / hi) * (H - T - B);
  let g = '';
  for (let i = 0; i <= 4; i++) {
    const v = hi * i / 4, yy = y(v);
    g += `<line x1="${L}" x2="${W - R}" y1="${yy}" y2="${yy}" stroke="#eef0f7" stroke-dasharray="${i ? '4 5' : ''}"/>
      <text x="${L - 10}" y="${yy + 4}" text-anchor="end" fill="#9298b5" font-size="11">${fmt(v, true)}</text>`;
  }
  labels.forEach((lab, i) => {
    const cx = L + slot * i + slot / 2;
    let base = H - B;
    const parts = series.map(s => ({s, v: s.vals[i] || 0})).filter(p => p.v > 0);
    g += `<g class="col" style="--i:${Math.min(i, 40)};transform-origin:0 ${H - B}px">`;
    parts.forEach((p, k) => {
      const h = (H - T - B) * p.v / hi, top = k === parts.length - 1;
      g += top
        ? `<path d="M${cx - bw / 2} ${base} V${base - h + 6} Q${cx - bw / 2} ${base - h} ${cx - bw / 2 + 6} ${base - h} H${cx + bw / 2 - 6} Q${cx + bw / 2} ${base - h} ${cx + bw / 2} ${base - h + 6} V${base} Z" fill="${p.s.color}"/>`
        : `<rect x="${cx - bw / 2}" y="${base - h}" width="${bw}" height="${h}" fill="${p.s.color}"/>`;
      base -= h;
    });
    g += '</g>';
    if ((n - 1 - i) % every === 0) g += `<text x="${cx}" y="${H - 9}" text-anchor="middle" fill="#9298b5" font-size="11">${lab}</text>`;
    g += `<rect class="hit" data-i="${i}" x="${cx - slot / 2}" y="${T}" width="${slot}" height="${H - T - B}" fill="transparent"/>`;
  });
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  chartAnim(svg, labels.join() + series.map(s => s.name + s.vals.join()).join('|'));
  svg.innerHTML = g;
  const tip = $('#tip');
  svg.querySelectorAll('.hit').forEach(r => {
    r.onmousemove = e => {
      const i = +r.dataset.i;
      const rows = series.map(s => [s, s.vals[i] || 0]).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]);
      tip.innerHTML = `<b>${labels[i]} · ${fmt(totals[i])}</b><br>` + rows.slice(0, 8).map(([s, v]) => `<span style="color:${s.color}">●</span> ${esc(s.name)}: ${fmt(v)}`).join('<br>');
      tip.style.left = Math.min(e.clientX + 14, innerWidth - 260) + 'px'; tip.style.top = (e.clientY + 14) + 'px'; tip.style.opacity = 1;
    };
    r.onmouseleave = () => tip.style.opacity = 0;
  });
}
function renderRoyalti() {
  if (!RY) return;
  const cur = RY.currency, m = v => money(v, cur);
  const short = (v, axis) => axis ? axisMoney(v, cur) : m(v);
  const lm = RY.last_month;
  $('#rySub').textContent = RY.accounts ? `${RY.accounts} dari ${RY.account_count} akun punya royalti dalam ${cur} · nilai kotor${RY.mixed ? ' · mata uang lain dihitung terpisah' : ''}` : `${RY.account_count} akun ${RY.distributor}`;
  $('#liveText').textContent = RY.full_accounts ? `Royalti sejak awal · ${RY.full_accounts}/${RY.accounts} akun riwayat penuh` : 'Royalti tahun ' + RY.year;
  const cs = RY.currencies || [];
  $('#ryCur').style.display = cs.length > 1 ? '' : 'none';
  $('#ryCur').innerHTML = cs.map(c => `<button class="${c.code === cur ? 'on' : ''}" data-c="${c.code}">${c.code} <span class="muted">${money(c.total, c.code)}</span></button>`).join('');
  document.querySelectorAll('#ryCur button').forEach(b => b.onclick = () => { RY_CUR = b.dataset.c; loadRoyalti(true).catch(e => toast(e.message)); });
  document.querySelectorAll('#ryRange button').forEach(b => b.classList.toggle('on', b.dataset.r === RY_RANGE));
  $('#ryKpis').innerHTML = [
    kpiCard({label:'Saldo semua akun', icon:'wallet', color:'#16a368', soft:'#e1f5ec', value: RY.accounts ? m(RY.balance) : null, naText:'Belum ada data', foot: `${RY.accounts} akun`}),
    kpiCard({label:'Royalti ' + RY.year, icon:'music', color:'#4f5fe6', soft:'#e8ebfd', value: RY.accounts ? m(RY.year_total) : null, naText:'Belum ada data', foot: 'tahun berjalan',
             spark: RY.trend.slice(-8)}),
    kpiCard({label:'Total sepanjang riwayat', icon:'pie', color:'#0ea5a4', soft:'#dcf5f3', value: RY.accounts ? m(RY.total) : null, naText:'Belum ada data',
             foot: RY.full_accounts >= RY.accounts ? 'sejak akun dibuat' : `${RY.full_accounts}/${RY.accounts} akun sudah riwayat penuh — Sinkron lagi`}),
    kpiCard({label:'Bulan terakhir', icon:'compare', color:'#0ea5a4', soft:'#ddf5f3', value: lm ? m(lm[1]) : null, naText:'—', foot: lm ? monLabel(lm[0]).replace(' ', ' 20') : ''}),
    kpiCard({label:'Bisa tarik dana', icon:'arrowout', color:'#e39a1f', soft:'#fdf1dc', value: RY.accounts ? `${RY.withdraw_ok} / ${RY.accounts}` : null, naText:'—', foot: 'akun memenuhi minimal penarikan'})
  ].join('');
  if (!RY.accounts) {
    $('#ryBody').innerHTML = `<div class="card empty" style="padding:40px"><b>Belum ada data royalti</b>${RY.auto ? 'Aktifkan "Baca juga Saldo" di Pengaturan aplikasi lama, lalu Sinkron akun SoundOn.' : 'Rincian royalti otomatis baru tersedia untuk SoundOn.'}</div>`;
    return;
  }
  // grafik per bulan
  renderIncome();
  const from = RY_RANGE === '12' ? Math.max(0, RY.months.length - 12) : 0;
  const R = {months: RY.months.slice(from), trend: RY.trend.slice(from)};
  $('#ryChartSub').textContent = (RY_RANGE === '12' ? '12 bulan terakhir' : `semua riwayat · ${R.months.length} bulan`) + ' · arahkan kursor untuk rincian';
  const names = RY_MODE === 'toko' ? RY.stores.slice(0, 7) : RY.per_account.slice().sort((a, b) => b.year - a.year).slice(0, 7).map(p => p.name);
  const src = RY_MODE === 'toko' ? RY.trend_stores : RY.trend_accounts;
  const series = names.map((nm, i) => ({name: nm, color: PALETTE[i % PALETTE.length], vals: R.months.map(mm => (src[mm] || {})[nm] || 0)}));
  const other = R.months.map((mm, i) => Math.max(0, R.trend[i] - series.reduce((s, x) => s + x.vals[i], 0)));
  if (other.some(v => v > 0.005)) series.push({name: 'Lainnya', color: '#c9cee6', vals: other});
  $('#ryLegend').innerHTML = series.map(s => `<span><i style="background:${s.color}"></i>${esc(s.name)}</span>`).join('');
  $('#ryBig').innerHTML = `${m(RY.year_total)} <span style="font-size:13px;color:var(--muted);font-weight:600">tahun ${RY.year}</span>`;
  document.querySelectorAll('#ryMode button').forEach(b => b.classList.toggle('on', b.dataset.m === RY_MODE));
  stackedBars($('#ryChart'), R.months.map(monLabel), series, short);
  // saldo per akun
  const bhi = Math.max(1e-9, ...RY.per_account.map(p => p.balance));
  $('#ryBal').innerHTML = RY.per_account.map((p, i) => `<div class="rowi">
      <span class="rank" style="background:${AVA[i % AVA.length]};color:#fff">${esc(p.name.trim().charAt(0).toUpperCase())}</span>
      <div class="t"><b title="${esc(p.name)}">${esc(p.name)}</b><small>${p.withdrawable ? '<span style="color:var(--green);font-weight:650">Bisa ditarik</span> · ' : ''}tahun ini ${money(p.year, p.currency)}</small>
        <div class="bar"><i style="width:${Math.max(2, p.balance / bhi * 100)}%;background:${p.withdrawable ? 'var(--green)' : '#a9b2f5'}"></i></div></div>
      <div class="v">${money(p.balance, p.currency)}<small>saldo</small></div></div>`).join('');
  $('#ryBalSub').textContent = `${RY.withdraw_ok} akun bisa ditarik · total ${m(RY.balance)}`;
  // rincian per dimensi
  if (!RY.tabs.includes(RY_TAB)) RY_TAB = RY.tabs[0] || null;
  $('#ryTabs').innerHTML = RY.tabs.map(t => `<button class="${t === RY_TAB ? 'on' : ''}" data-t="${esc(t)}">${esc(t)}</button>`).join('');
  document.querySelectorAll('#ryTabs button').forEach(b => b.onclick = () => { RY_TAB = b.dataset.t; renderRoyalti(); });
  renderRyDetail();
  renderPerStream();
  // laporan bulanan
  $('#ryMonthly').innerHTML = RY.months.slice().reverse().map((mm, k) => {
    const i = RY.months.length - 1 - k, per = Object.entries(RY.trend_accounts[mm] || {}).filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]);
    const prev = i > 0 ? RY.trend[i - 1] : null, ch = prev ? (RY.trend[i] - prev) / prev * 100 : null;
    return `<div class="tr r ry-m">
      <div><b>${BULAN_FULL[+mm.slice(5, 7) - 1]} ${mm.slice(0, 4)}</b><small class="muted" style="display:block;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${per.slice(0, 3).map(([n, v]) => esc(n) + ' ' + m(v)).join(' · ') || '—'}</small></div>
      <span class="num">${ch === null ? '' : `<span class="chip ${ch >= 0 ? 'up' : 'down'}">${ch >= 0 ? '↗ +' : '↘ '}${Math.round(ch)}%</span>`}</span>
      <span class="num"><b>${m(RY.trend[i])}</b></span></div>`;
  }).join('') || '<div class="empty">Belum ada laporan bulanan.</div>';
}
let RY_PS = 'akun', RY_PSACC = '', RY_PSMON = '';
// Tarif kecil (mis. $0,0034 per stream) butuh desimal lebih banyak daripada money().
function rate(v, c) {
  c = (c || 'IDR').toUpperCase();
  if (!isFinite(v)) return '—';
  const d = v === 0 ? (c === 'IDR' ? 0 : 2) : Math.min(6, Math.max(c === 'IDR' ? 0 : 2, 2 - Math.floor(Math.log10(Math.abs(v)))));
  const s = new Intl.NumberFormat(c === 'USD' ? 'en-US' : 'id-ID', {minimumFractionDigits: d, maximumFractionDigits: d}).format(v);
  return c === 'IDR' ? 'Rp ' + s : c === 'USD' ? '$' + s : c + ' ' + s;
}
function renderPerStream() {
  const P = RY.per_stream, cur = RY.currency;
  if (!P) return;
  const tab = RY_PS;
  document.querySelectorAll('#ryPsTabs button').forEach(b => { b.classList.toggle('on', b.dataset.t === tab); b.onclick = () => { RY_PS = b.dataset.t; renderPerStream(); }; });
  const accSel = $('#ryPsAcc');
  $('#ryPsAccL').style.display = tab === 'bulan' ? '' : 'none';
  const monAccIds = new Set(); P.months.forEach(m => Object.keys(m.accounts).forEach(id => monAccIds.add(id)));
  const accNames = {}; RY.per_account.forEach(a => accNames[String(a.id)] = a.name);
  accSel.innerHTML = '<option value="">Semua akun</option>' + [...monAccIds].sort((a, b) => (accNames[a] || '').localeCompare(accNames[b] || '')).map(id => `<option value="${esc(id)}">${esc(accNames[id] || 'Akun ' + id)}</option>`).join('');
  if (!monAccIds.has(RY_PSACC)) RY_PSACC = '';
  accSel.value = RY_PSACC;
  accSel.onchange = () => { RY_PSACC = accSel.value; renderPerStream(); };
  // Periode: seluruh riwayat (bawaan, sama seperti sebelumnya) atau satu bulan.
  const BM = P.by_month || {}, bms = Object.keys(BM).sort().reverse();
  if (RY_PSMON && !BM[RY_PSMON]) RY_PSMON = '';
  const monSel = $('#ryPsMon');
  $('#ryPsMonL').style.display = tab === 'bulan' ? 'none' : '';
  monSel.innerHTML = '<option value="">Seluruh riwayat</option>' + (bms.length
    ? bms.map(mm => `<option value="${mm}">${BULAN_FULL[+mm.slice(5, 7) - 1]} ${mm.slice(0, 4)}${BM[mm].partial ? ' (belum lengkap)' : ''}</option>`).join('')
    : '<option value="" disabled>Per bulan — Sinkron dulu</option>');
  monSel.value = RY_PSMON;
  monSel.onchange = () => { RY_PSMON = monSel.value; renderPerStream(); };
  const monName = RY_PSMON ? BULAN_FULL[+RY_PSMON.slice(5, 7) - 1] + ' ' + RY_PSMON.slice(0, 4) : '';
  let rows, label, note;
  if (tab === 'bulan') {
    rows = P.months.map(m => {
      const v = RY_PSACC ? m.accounts[RY_PSACC] : [m.royalty, m.streams];
      return v ? {name: BULAN_FULL[+m.month.slice(5, 7) - 1] + ' ' + m.month.slice(0, 4), royalty: v[0], streams: v[1], partial: m.partial, sub: RY_PSACC ? '' : Object.keys(m.accounts).length + ' akun'} : null;
    }).filter(Boolean).reverse();
    label = 'Bulan';
    note = 'Per bulan: royalti bulan streams diputar (laporan Royalti) dibagi streams bulan itu dari Analytics SoundOn. Sumbernya berbeda, jadi ini perkiraan. Hanya akun yang punya keduanya di bulan itu yang dihitung. Dua bulan terakhir biasanya belum dilaporkan lengkap oleh toko.';
  } else {
    const D = RY_PSMON ? BM[RY_PSMON] : P;
    const src = {akun: D.accounts, toko: D.stores, negara: D.countries, artis: D.artists}[tab] || [];
    rows = src.map(x => ({name: x.name, royalty: x.royalty, streams: x.streams, sub: tab === 'akun' && !x.all ? 'riwayat belum penuh' : ''}));
    label = {akun: 'Akun', toko: 'Toko', negara: 'Negara pendengar', artis: 'Artis'}[tab];
    note = 'Royalti dibagi streams dari laporan Royalti SoundOn yang sama, jadi angkanya cocok satu sama lain. Royalti tanpa streams (mis. kreasi video TikTok) tidak ikut dihitung. Nilai kotor sebelum potongan.' +
      (RY_PSMON ? ` Periode ${monName}: hanya streams yang diputar di bulan itu, dari semua laporan yang sudah masuk.${BM[RY_PSMON].partial ? ' Bulan ini belum lengkap dilaporkan oleh toko.' : ''}` : '');
  }
  const tr = rows.reduce((s, r) => s + r.royalty, 0), ts = rows.reduce((s, r) => s + r.streams, 0);
  const avg = ts ? tr / ts : 0;
  const rates = rows.filter(r => r.streams >= 1000).map(r => r.royalty / r.streams);
  const hi = Math.max(1e-12, ...rows.map(r => r.streams ? r.royalty / r.streams : 0));
  $('#ryPsSub').textContent = `${cur} · ${tab === 'bulan' ? 'royalti ÷ streams Analytics' : 'royalti ÷ streams dari laporan yang sama'}${tab !== 'bulan' && RY_PSMON ? ' · ' + monName : ''}`;
  $('#ryPsTiles').innerHTML = ts ? [
    `<div class="inctile"><small>Rata-rata per 1.000 streams</small><b>${rate(avg * 1000, cur)}</b><span>${rate(avg, cur)} per stream</span></div>`,
    `<div class="inctile"><small>Streams dihitung</small><b>${num(ts)}</b><span>${rows.length} ${label.toLowerCase()}</span></div>`,
    `<div class="inctile"><small>Royalti dari streams</small><b>${money(tr, cur)}</b><span>nilai kotor</span></div>`,
    rates.length > 1 ? `<div class="inctile"><small>Rentang per 1.000 streams</small><b>${rate(Math.min(...rates) * 1000, cur)} – ${rate(Math.max(...rates) * 1000, cur)}</b><span>${label.toLowerCase()} dengan ≥ 1.000 streams</span></div>` : ''
  ].join('') : '';
  $('#ryPsTable').innerHTML = rows.length ? `<div class="tr h ry-p"><span>${esc(label)}</span><span class="num">Streams</span><span class="num c-roy">Royalti</span><span class="num">Per 1.000 streams</span><span class="num">Per stream</span></div>` +
    rows.slice(0, 200).map((r, i) => {
      const per = r.streams ? r.royalty / r.streams : 0, few = r.streams < 1000;
      return `<div class="tr r ry-p">
        <div class="who"><span class="rank">${i + 1}</span><div><b title="${esc(r.name)}">${esc(r.name)}</b>${r.partial ? '<small style="color:var(--amber-ink)">belum lengkap dilaporkan</small>' : r.sub ? `<small>${esc(r.sub)}</small>` : few ? '<small>streams sedikit — angka kurang akurat</small>' : ''}</div></div>
        <span class="num">${num(r.streams)}</span>
        <span class="num c-roy">${money(r.royalty, cur)}</span>
        <div class="num"><span class="rate">${rate(per * 1000, cur)}</span><div class="mbar"><i style="width:${Math.max(2, per / hi * 100)}%;background:${r.partial || few ? '#c9cee6' : 'var(--green)'}"></i></div></div>
        <span class="num muted">${rate(per, cur)}</span></div>`;
    }).join('')
    : `<div class="empty"><b>Belum ada data</b>${tab === 'bulan' ? 'Butuh royalti per bulan dan Streams bulanan dari Sinkron untuk akun yang sama.' : RY_PSMON ? 'Belum ada rincian untuk bulan ini.' : 'Laporan royalti belum memuat streams. Sinkron dengan "Baca juga Saldo" aktif.'}</div>`;
  $('#ryPsNote').textContent = note;
}
const BULAN_FULL = ['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'];
function renderRyDetail() {
  const cur = RY.currency, q = $('#ryQ').value.trim().toLowerCase();
  const all = (RY.breakdowns[RY_TAB] || []);
  const rows = all.filter(d => !q || String(d.value).toLowerCase().includes(q) || (d.accounts || []).some(a => a.toLowerCase().includes(q)));
  const tot = all.reduce((s, d) => s + d.royalty, 0) || 1, hi = Math.max(1e-9, ...rows.map(d => d.royalty));
  $('#ryDetail').innerHTML = rows.length ? `<div class="tr h ry-d"><span>${esc(RY_TAB || '')}</span><span class="num">Royalti</span><span class="num">Porsi</span><span class="num">Streams</span><span class="num c-dl">Unduhan</span></div>` +
    rows.slice(0, 200).map((d, i) => `<div class="tr r ry-d">
      <div class="who"><span class="rank">${i + 1}</span><div><b title="${esc(d.value)}">${esc(d.value)}</b>${d.accounts && d.accounts.length ? `<small title="${esc(d.accounts.join(', '))}">${esc(d.accounts.slice(0, 3).join(', '))}${d.accounts.length > 3 ? ' +' + (d.accounts.length - 3) : ''}</small>` : ''}</div></div>
      <div class="num"><b style="color:${d.royalty ? 'var(--ink)' : 'var(--muted)'}">${money(d.royalty, cur)}</b><div class="mbar"><i style="width:${Math.max(2, d.royalty / hi * 100)}%;background:var(--green)"></i></div></div>
      <span class="num muted">${(d.royalty / tot * 100).toFixed(1).replace('.', ',')}%</span>
      <span class="num">${d.streams ? num(d.streams) : '<span class="muted">—</span>'}</span>
      <span class="num c-dl">${d.downloads ? num(d.downloads) : '<span class="muted">—</span>'}</span></div>`).join('')
    : `<div class="empty"><b>${all.length ? 'Tidak ada yang cocok' : 'Belum ada rincian'}</b>${all.length ? 'Ubah kata pencarian.' : 'Sinkron akun SoundOn untuk mengisi rincian.'}</div>`;
  $('#ryDetailSub').textContent = `${rows.length} ${RY_TAB ? RY_TAB.toLowerCase() : ''} · ${RY.full_accounts >= RY.accounts ? 'seluruh riwayat' : 'riwayat penuh ' + RY.full_accounts + '/' + RY.accounts + ' akun'} · total ${money(tot, cur)}`;
}
async function loadRoyalti(quiet) {
  if (!quiet) $('#ryKpis').innerHTML = Array(4).fill('<div class="card kpi"><div class="skel" style="height:36px;width:60%"></div><div class="skel" style="height:30px;width:70%;margin-top:18px"></div></div>').join('');
  RY = await api('/api/royalty' + (RY_CUR ? '?cur=' + encodeURIComponent(RY_CUR) : ''));
  RY_CUR = RY.currency;
  setDist(RY.distributor);
  renderRoyalti();
}

/* ---------- halaman Rilisan (album dikelompokkan dari katalog lagu) */
let RL = null, RL_TAB = 'album', RL_LIMIT = 48;
function albumsOf(songs) {
  const map = new Map();
  songs.forEach(s => {
    const key = s.account_id + '|' + (s.album || s.id || s.title);
    let a = map.get(key);
    if (!a) { a = {key, tracks: [], streams: 0, tiktok: 0, top: -1, account: s.account, account_id: s.account_id}; map.set(key, a); }
    a.tracks.push(s); a.streams += s.streams; a.tiktok += s.tiktok_views;
    if (s.streams > a.top) { a.top = s.streams; a.title = s.title; a.artist = s.artist || s.account; a.cover = s.cover; }
    if (!a.release || (s.release && s.release > a.release)) a.release = s.release || a.release;
  });
  return [...map.values()];
}
function renderRilisan() {
  if (!RL) return;
  const q = $('#rlQ').value.trim().toLowerCase(), acc = $('#rlAcc').value;
  const songs = RL.songs.filter(s => !acc || String(s.account_id) === acc);
  const albums = albumsOf(songs);
  document.querySelectorAll('#rlTabs button').forEach(b => b.classList.toggle('on', b.dataset.t === RL_TAB));
  $('#rlKpis').innerHTML = [
    kpiCard({label:'Album / single', icon:'disc', color:'#4f5fe6', soft:'#e8ebfd', value: num(albums.length), foot: `dari ${new Set(songs.map(s => s.account_id)).size} akun`}),
    kpiCard({label:'Lagu', icon:'music', color:'#0ea5a4', soft:'#ddf5f3', value: num(songs.length), foot: 'semua trek'}),
    kpiCard({label:'Streams', icon:'headphones', color:'#ec4899', soft:'#fde7f3', value: num(songs.reduce((s, x) => s + x.streams, 0)), foot: 'gabungan semua rilisan'}),
    kpiCard({label:'Rilis terbaru', icon:'bell', color:'#e39a1f', soft:'#fdf1dc', value: (() => { const r = songs.map(s => s.release).filter(Boolean).sort().pop(); return r ? tglPanjang(r) : null; })(), naText: '—',
             foot: (() => { const s = songs.filter(x => x.release).sort((a, b) => b.release.localeCompare(a.release))[0]; return s ? esc(s.title) : ''; })()})
  ].join('');
  const byRel = (a, b) => (b.release || '').localeCompare(a.release || '') || b.streams - a.streams;
  if (RL_TAB === 'album') {
    const list = albums.filter(a => !q || (a.title + ' ' + a.artist + ' ' + a.account + ' ' + a.tracks.map(t => t.title).join(' ')).toLowerCase().includes(q)).sort(byRel);
    $('#rlBody').innerHTML = list.length ? `<div class="albums">${list.slice(0, RL_LIMIT).map((a, i) => `<div class="card alb fade" data-k="${esc(a.key)}">
        <div class="art">${a.cover ? `<img src="${esc(a.cover)}" alt="" loading="lazy" referrerpolicy="no-referrer" data-col="${AVA[i % AVA.length]}" data-fb="${esc(a.title.trim().charAt(0).toUpperCase())}">` : `<span style="background:${AVA[i % AVA.length]}">${esc(a.title.trim().charAt(0).toUpperCase())}</span>`}
          <em>${a.tracks.length > 1 ? a.tracks.length + ' lagu' : 'Single'}</em></div>
        <b title="${esc(a.title)}">${esc(a.title)}</b><small title="${esc(a.artist)}">${esc(a.artist)}</small>
        <div class="meta"><span>${a.release ? tglPanjang(a.release) : 'Tanggal rilis —'}</span><b>${compact(a.streams)}</b></div>
        <div class="acct">${esc(a.account)}</div></div>`).join('')}</div>` : `<div class="card empty" style="padding:40px"><b>${RL.songs.length ? 'Tidak ada rilisan yang cocok' : 'Belum ada data rilisan'}</b>${RL.songs.length ? 'Ubah kata pencarian atau pilihan akun.' : (RL.auto ? 'Daftar rilisan dibaca otomatis saat Sinkron akun SoundOn.' : 'Katalog rilisan otomatis baru tersedia untuk SoundOn.')}</div>`;
    $('#rlFoot').innerHTML = list.length > RL_LIMIT ? `<button class="btn" id="rlMore">${ic('chevron', 16, 2)}Tampilkan ${Math.min(48, list.length - RL_LIMIT)} lagi</button>` : '';
    document.querySelectorAll('.alb img').forEach(img => img.onerror = () => {
      const sp = document.createElement('span'); sp.style.background = img.dataset.col; sp.textContent = img.dataset.fb; img.replaceWith(sp);
    });
    document.querySelectorAll('.alb').forEach(el => el.onclick = () => openAlbum(list.find(a => a.key === el.dataset.k)));
  } else {
    const list = songs.filter(s => !q || (s.title + ' ' + s.version + ' ' + s.artist + ' ' + s.account).toLowerCase().includes(q)).sort(byRel);
    const hi = Math.max(1, ...list.map(s => s.streams));
    $('#rlBody').innerHTML = `<div class="card tablecard">${list.length ? `<div class="tr h lg-grid"><span>Lagu</span><span class="c-rel">Rilis</span><span class="num">Streams</span><span class="num">TikTok</span><span class="num">Disimpan</span></div>` +
      list.slice(0, RL_LIMIT * 2).map((s, i) => `<div class="tr r lg-grid"><div class="who">${coverHtml(s, i)}<div><b title="${esc(s.title)}">${esc(s.title)}${s.version ? `<span class="ver2">${esc(s.version)}</span>` : ''}</b><small>${esc(s.artist && s.artist !== s.account ? s.artist + ' · ' + s.account : s.account)}</small></div></div>
        <span class="c-rel muted">${s.release ? tglPanjang(s.release) : '—'}</span>
        <div class="num"><b>${num(s.streams)}</b><div class="mbar"><i style="width:${s.streams ? Math.max(3, s.streams / hi * 100) : 0}%"></i></div></div>
        <div class="num">${s.tiktok_views ? `<b>${num(s.tiktok_views)}</b><small>${num(s.tiktok_likes)} suka</small>` : '<span class="muted">—</span>'}</div>
        <span class="num">${s.saves ? num(s.saves) : '<span class="muted">—</span>'}</span></div>`).join('') : '<div class="empty"><b>Tidak ada lagu yang cocok</b></div>'}</div>`;
    document.querySelectorAll('#rlBody img.cover').forEach(img => img.onerror = () => {
      const sp = document.createElement('span'); sp.className = 'cover'; sp.style.background = img.dataset.col; sp.textContent = img.dataset.fb; img.replaceWith(sp);
    });
    $('#rlFoot').innerHTML = list.length > RL_LIMIT * 2 ? `<button class="btn" id="rlMore">${ic('chevron', 16, 2)}Tampilkan lebih banyak</button>` : '';
  }
  const mb = $('#rlMore'); if (mb) mb.onclick = () => { RL_LIMIT += 48; renderRilisan(); };
}
function openAlbum(a) {
  if (!a) return;
  const tracks = a.tracks.slice().sort((x, y) => y.streams - x.streams), hi = Math.max(1, ...tracks.map(t => t.streams));
  $('#modal').innerHTML = `<button class="x" id="mx">${ic('x', 16, 2)}</button>
    <div style="display:flex;gap:16px;align-items:center;margin-bottom:18px">
      ${a.cover ? `<img class="cover" style="width:84px;height:84px;border-radius:16px" src="${esc(a.cover)}" alt="" referrerpolicy="no-referrer" onerror="this.style.visibility='hidden'">` : `<span class="cover" style="width:84px;height:84px;border-radius:16px;background:var(--accent);font-size:28px">${esc(a.title.trim().charAt(0).toUpperCase())}</span>`}
      <div style="min-width:0"><h3 style="margin:0;font-size:20px">${esc(a.title)}</h3><div class="muted" style="margin-top:2px">${esc(a.artist)} · ${esc(a.account)}</div>
        <div style="display:flex;gap:8px;margin-top:8px;flex-wrap:wrap"><span class="chip neutral">${a.tracks.length > 1 ? a.tracks.length + ' lagu' : 'Single'}</span><span class="chip neutral">${a.release ? tglPanjang(a.release) : 'Tanggal rilis —'}</span><span class="chip up">${num(a.streams)} streams</span></div></div>
    </div>
    <div class="rows">${tracks.map((t, i) => `<div class="rowi"><span class="rank">${i + 1}</span>
      <div class="t"><b>${esc(t.title)}${t.version ? `<span class="ver2">${esc(t.version)}</span>` : ''}</b><small>${esc(t.artist || a.artist)}${t.tiktok_views ? ' · TikTok ' + num(t.tiktok_views) : ''}</small>
        <div class="bar"><i style="width:${Math.max(2, t.streams / hi * 100)}%"></i></div></div>
      <div class="v">${num(t.streams)}<small>streams</small></div></div>`).join('')}</div>`;
  $('#veil').classList.add('show');
  $('#mx').onclick = closeModal;
}
async function loadRilisan(quiet) {
  if (!quiet) $('#rlBody').innerHTML = '<div class="albums">' + Array(8).fill('<div class="card alb"><div class="skel" style="aspect-ratio:1"></div></div>').join('') + '</div>';
  RL = await api('/api/songs');
  const cur = $('#rlAcc').value;
  $('#rlAcc').innerHTML = '<option value="">Semua akun</option>' + RL.accounts.map(a => `<option value="${esc(a.id)}">${esc(a.name)}</option>`).join('');
  if ([...$('#rlAcc').options].some(o => o.value === cur)) $('#rlAcc').value = cur;
  $('#rlSub').textContent = `${num(albumsOf(RL.songs).length)} rilisan · ${num(RL.songs.length)} lagu dari ${RL.accounts.length} akun ${RL.distributor}`;
  $('#liveText').textContent = RL.updated ? 'Katalog diperbarui ' + shortTime(RL.updated) : 'Katalog dibaca saat Sinkron';
  setDist(RL.distributor);
  renderRilisan();
}

/* ---------- halaman Notifikasi */
let NT = null, NT_SHOW = 'all', NT_LIMIT = 60;
function renderNotif() {
  if (!NT) return;
  $('#ntSub').textContent = NT.with_data ? `${num(NT.total)} notifikasi dari ${NT.with_data} akun yang sudah disinkron` : `${NT.account_count} akun · notifikasi dibaca saat Sinkron`;
  $('#liveText').textContent = NT.unread ? `${NT.unread} belum dibaca` : 'Semua notifikasi terbaca';
  $('#ntKpis').innerHTML = [
    kpiCard({label:'Total notifikasi', icon:'bell', color:'#4f5fe6', soft:'#e8ebfd', value: NT.with_data ? num(NT.total) : null, naText:'Belum disinkron', foot: `dari ${NT.with_data} akun bersinkron`}),
    kpiCard({label:'Belum dibaca', icon:'eye', color:'#e5484d', soft:'#fde8e9', value: NT.with_data ? num(NT.unread) : null, naText:'—', foot: NT.unread ? 'perlu diperiksa' : 'semua terbaca'}),
    kpiCard({label:'Akun dengan notifikasi', icon:'users', color:'#0ea5a4', soft:'#ddf5f3', value: NT.with_data ? String(NT.accounts_with_items) : null, naText:'—', foot: `dari ${NT.account_count} akun`}),
    kpiCard({label:'Akun tersinkron', icon:'sync', color:'#16a368', soft:'#e1f5ec', value: `${NT.with_data} / ${NT.account_count}`, foot: 'kotak masuk terbaca saat Sinkron'})
  ].join('');
  document.querySelectorAll('#ntShow button').forEach(b => b.classList.toggle('on', b.dataset.s === NT_SHOW));
  const q = $('#ntQ').value.trim().toLowerCase(), acc = $('#ntAcc').value;
  const rows = NT.items.filter(it => (NT_SHOW === 'all' || !it.read) && (!acc || it.account_id === acc) &&
    (!q || (it.title + ' ' + it.body + ' ' + it.account).toLowerCase().includes(q)));
  if (!rows.length) {
    const why = !NT.auto ? 'Notifikasi otomatis baru tersedia untuk SoundOn.'
      : !NT.with_data ? 'Sinkron akun SoundOn sekali lagi agar kotak masuk terisi.'
      : NT.total ? 'Ubah filter atau kata pencarian.' : 'SoundOn belum mengirim notifikasi ke akun-akun Anda.';
    $('#ntList').innerHTML = `<div class="empty" style="padding:48px 6px"><b>${NT.total && NT.with_data ? 'Tidak ada yang cocok' : 'Tidak ada notifikasi'}</b>${why}</div>`;
    $('#ntFoot').innerHTML = ''; return;
  }
  $('#ntList').innerHTML = rows.slice(0, NT_LIMIT).map((it, i) => `<div class="nt ${it.read ? 'read' : ''}" data-i="${NT.items.indexOf(it)}">
      <span class="ud"></span>
      <span class="av" style="background:${AVA[it.color % AVA.length]}">${esc((it.account || '?').trim().charAt(0).toUpperCase())}</span>
      <div style="min-width:0"><b>${esc(it.title)}</b>${it.body ? `<p>${esc(it.body)}</p>` : ''}<small>${esc(it.account)}</small></div>
      <span class="when">${esc(it.time ? shortTime(it.time) : '—')}</span></div>`).join('');
  $('#ntList').querySelectorAll('.nt').forEach(el => el.onclick = () => openNotice(NT.items[+el.dataset.i]));
  $('#ntFoot').innerHTML = `<span>Menampilkan <b>${Math.min(NT_LIMIT, rows.length)}</b> dari <b>${rows.length}</b> notifikasi</span>` +
    (rows.length > NT_LIMIT ? `<button class="btn" id="ntMore">${ic('chevron', 16, 2)}Tampilkan 60 lagi</button>` : '');
  const mb = $('#ntMore'); if (mb) mb.onclick = () => { NT_LIMIT += 60; renderNotif(); };
}
function openNotice(it) {
  $('#modal').innerHTML = `<button class="x" id="mx">${ic('x', 16, 2)}</button>
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:14px;padding-right:36px">
      <div class="avatar" style="background:${AVA[it.color % AVA.length]}">${esc((it.account || '?').trim().charAt(0).toUpperCase())}</div>
      <div style="min-width:0"><h3 style="margin:0;font-size:18px">${esc(it.title)}</h3><small style="color:var(--muted)">${esc(it.account)} · ${esc(it.time || 'waktu tidak diketahui')} · ${it.read ? 'sudah dibaca' : 'belum dibaca'}</small></div>
    </div>
    <div style="white-space:pre-wrap;color:var(--ink2);font-size:14px;line-height:1.6;max-height:50vh;overflow:auto">${esc(it.body || 'Tidak ada isi pesan.')}</div>
    <p style="color:var(--muted);font-size:12.5px;margin:16px 0 0">Status baca mengikuti SoundOn. Untuk menandai terbaca, buka notifikasi di situs SoundOn lalu Sinkron ulang.</p>`;
  $('#veil').classList.add('show');
  $('#mx').onclick = closeModal;
}
async function loadNotif(quiet) {
  if (!quiet) $('#ntList').innerHTML = Array(5).fill('<div class="nt"><span></span><div class="skel" style="height:38px;border-radius:12px"></div><div class="skel" style="height:38px"></div></div>').join('');
  NT = await api('/api/notices');
  const cur = $('#ntAcc').value, accs = new Map();
  NT.items.forEach(it => accs.set(it.account_id, it.account));
  $('#ntAcc').innerHTML = '<option value="">Semua akun</option>' + [...accs].sort((a, b) => a[1].localeCompare(b[1])).map(([id, n]) => `<option value="${esc(id)}">${esc(n)}</option>`).join('');
  if ([...$('#ntAcc').options].some(o => o.value === cur)) $('#ntAcc').value = cur;
  renderNotif();
}

/* ---------- halaman Bandingkan (Streams harian antar akun) */
let CP = null, CP_DAYS = 28;
function cpBuckets() {
  const n = CP.dates.length, size = Math.max(1, Math.ceil(n / 30)), out = [];
  for (let i = 0; i < n; i += size) out.push([i, Math.min(n, i + size)]);
  return out;
}
function renderCompare() {
  if (!CP) return;
  document.querySelectorAll('#cpDays button').forEach(b => b.classList.toggle('on', +b.dataset.d === CP.days));
  const rows = CP.rows, best = rows[0];
  $('#cpSub').textContent = `${rows.length} dari ${CP.account_count} akun punya data harian · ${CP.days} hari terakhir`;
  $('#liveText').textContent = CP.dates.length ? `${tglPanjang(CP.dates[0])} – ${tglPanjang(CP.dates[CP.dates.length - 1])}` : '';
  const growers = rows.filter(r => r.change !== null).sort((a, b) => b.change - a.change);
  $('#cpKpis').innerHTML = [
    kpiCard({label:'Total streams', icon:'music', color:'#4f5fe6', soft:'#e8ebfd', value: rows.length ? num(CP.total) : null, naText:'Belum ada data harian', foot: `${CP.days} hari · semua platform`,
             spark: cpBuckets().map(([a, b]) => rows.reduce((s, r) => s + r.values.slice(a, b).reduce((t, v) => t + (v || 0), 0), 0))}),
    kpiCard({label:'Rata-rata per hari', icon:'compare', color:'#0ea5a4', soft:'#ddf5f3', value: rows.length ? num(CP.avg) : null, naText:'—', foot: 'gabungan semua akun'}),
    kpiCard({label:'Akun teratas', icon:'flag', color:'#e39a1f', soft:'#fdf1dc', value: best ? esc(best.name) : null, naText:'—', full: best ? best.name : '', foot: best ? `${num(best.total)} streams` : ''}),
    kpiCard({label:'Tumbuh tercepat', icon:'arrowout', color:'#16a368', soft:'#e1f5ec', value: growers.length ? esc(growers[0].name) : null, naText:'—', full: growers.length ? growers[0].name : '',
             chip: growers.length ? changeChip(Math.round(growers[0].change)) : '', foot: growers.length ? `vs ${CP.days} hari sebelumnya` : 'butuh data periode sebelumnya'})
  ].join('');
  drawCompare();
  renderCpTable();
}
function drawCompare() {
  const svg = $('#cpChart'), top = CP.rows.slice(0, 8), bk = cpBuckets();
  const series = top.map((r, i) => ({name: r.name, color: PALETTE[i % PALETTE.length],
    vals: bk.map(([a, b]) => { const seg = r.values.slice(a, b).filter(v => v !== null); return seg.length ? seg.reduce((s, v) => s + v, 0) : null; })}));
  const labels = bk.map(([a, b]) => b - a > 1 ? CP.labels[a] + '–' + CP.labels[b - 1] : CP.labels[a]);
  $('#cpLegend').innerHTML = series.map(s => `<span><i style="background:${s.color}"></i>${esc(s.name)}</span>`).join('');
  $('#cpChartSub').textContent = (bk[0] && bk[0][1] - bk[0][0] > 1 ? `per ${bk[0][1] - bk[0][0]} hari · ` : 'per hari · ') + `${top.length} akun teratas · arahkan kursor untuk rincian`;
  const W = svg.clientWidth || 800, H = 280, L = 56, R = 14, T = 14, B = 30;
  const all = series.flatMap(s => s.vals.filter(v => v !== null));
  if (!all.length) {
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.innerHTML = `<text x="${W/2}" y="${H/2}" text-anchor="middle" fill="#9298b5" font-size="13">${CP.auto ? 'Belum ada data harian — jalankan Sinkron akun SoundOn.' : 'Data harian baru tersedia untuk SoundOn.'}</text>`;
    return;
  }
  const raw = (Math.max(...all) || 1) / 4, mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const hi = [1, 2, 2.5, 5, 10].find(f => f * mag >= raw) * mag * 4;
  const n = labels.length, x = i => L + (n === 1 ? (W - L - R) / 2 : i * (W - L - R) / (n - 1)), y = v => T + (1 - v / hi) * (H - T - B);
  const every = Math.ceil(n / Math.max(2, Math.floor((W - L - R) / 70)));
  let g = '';
  for (let i = 0; i <= 4; i++) {
    const v = hi * i / 4, yy = y(v);
    g += `<line x1="${L}" x2="${W - R}" y1="${yy}" y2="${yy}" stroke="#eef0f7" stroke-dasharray="${i ? '4 5' : ''}"/>
      <text x="${L - 10}" y="${yy + 4}" text-anchor="end" fill="#9298b5" font-size="11">${compact(v)}</text>`;
  }
  bk.forEach(([a], i) => { if (i % every === 0) g += `<text x="${x(i)}" y="${H - 8}" text-anchor="middle" fill="#9298b5" font-size="11">${CP.labels[a]}</text>`; });
  series.slice().reverse().forEach(s => {
    let d = '', pen = false;
    s.vals.forEach((v, i) => { if (v === null) { pen = false; return; } d += (pen ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1); pen = true; });
    g += `<path class="ln" pathLength="1" d="${d}" fill="none" stroke="${s.color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity=".95"/>`;
    if (n <= 31) s.vals.forEach((v, i) => { if (v !== null) g += `<circle class="pt" style="--i:${i}" cx="${x(i)}" cy="${y(v)}" r="2.6" fill="#fff" stroke="${s.color}" stroke-width="1.6"/>`; });
  });
  const slot = n > 1 ? (W - L - R) / (n - 1) : W - L - R;
  g += `<line id="cpCross" x1="0" x2="0" y1="${T}" y2="${H - B}" stroke="#c9cee6" stroke-dasharray="3 4" opacity="0"/>`;
  labels.forEach((_, i) => g += `<rect class="hit" data-i="${i}" x="${x(i) - slot / 2}" y="${T}" width="${slot}" height="${H - T - B}" fill="transparent"/>`);
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  chartAnim(svg, labels.join() + series.map(s => s.name + s.vals.join()).join('|'));
  svg.innerHTML = g;
  const tip = $('#tip'), cross = $('#cpCross');
  svg.querySelectorAll('.hit').forEach(r => {
    r.onmousemove = e => {
      const i = +r.dataset.i, rows = series.map(s => [s, s.vals[i]]).filter(z => z[1] !== null).sort((a, b) => b[1] - a[1]);
      cross.setAttribute('x1', x(i)); cross.setAttribute('x2', x(i)); cross.setAttribute('opacity', 1);
      tip.innerHTML = `<b>${labels[i]}</b><br>` + (rows.length ? rows.map(([s, v]) => `<span style="color:${s.color}">●</span> ${esc(s.name)}: ${num(v)}`).join('<br>') : 'tidak ada data');
      tip.style.left = Math.min(e.clientX + 14, innerWidth - 260) + 'px'; tip.style.top = (e.clientY + 14) + 'px'; tip.style.opacity = 1;
    };
    r.onmouseleave = () => { tip.style.opacity = 0; cross.setAttribute('opacity', 0); };
  });
}
function renderCpTable() {
  const q = $('#cpQ').value.trim().toLowerCase(), sort = $('#cpSort').value;
  const color = {}; CP.rows.forEach((r, i) => color[r.id] = i < 8 ? PALETTE[i % PALETTE.length] : '#a9b0cf');
  let rows = CP.rows.filter(r => !q || (r.name + ' ' + r.id).toLowerCase().includes(q));
  const ch = r => r.change === null ? -Infinity : r.change;
  if (sort === 'growth') rows = rows.slice().sort((a, b) => ch(b) - ch(a));
  else if (sort === 'drop') rows = rows.slice().sort((a, b) => (a.change === null ? Infinity : a.change) - (b.change === null ? Infinity : b.change));
  else if (sort === 'name') rows = rows.slice().sort((a, b) => a.name.localeCompare(b.name));
  const hi = Math.max(1, ...CP.rows.map(r => r.total));
  if (!rows.length) {
    $('#cpTable').innerHTML = `<div class="empty" style="padding:40px 6px"><b>${CP.rows.length ? 'Tidak ada yang cocok' : 'Belum ada data harian'}</b>${CP.rows.length ? 'Ubah kata pencarian.' : CP.auto ? 'Data harian dibaca saat Sinkron akun SoundOn.' : 'Data harian baru tersedia untuk SoundOn.'}</div>`;
    return;
  }
  $('#cpTable').innerHTML = `<div class="tr h cp-grid"><span class="c-cprank">#</span><span>Akun</span><span class="num">Streams</span><span class="num c-cpsh">Porsi</span><span class="num">Perubahan</span><span class="num">Per hari</span><span class="num c-cpsp">${CP.days} hari</span></div>` +
    rows.map(r => {
      const rank = CP.rows.indexOf(r) + 1, chg = r.change === null ? '<span class="muted">—</span>' : changeChip(Math.round(r.change));
      return `<div class="tr r click cp-grid" data-id="${esc(r.id)}">
        <span class="rank c-cprank">${rank}</span>
        <div class="who"><span class="av" style="background:${color[r.id]}">${esc(r.name.trim().charAt(0).toUpperCase())}</span><div><b title="${esc(r.name)}">${esc(r.name)}</b><small>${esc(r.category)} · #${esc(r.id)}</small></div></div>
        <div class="num"><b>${num(r.total)}</b><div class="mbar"><i style="width:${Math.max(2, r.total / hi * 100)}%;background:${color[r.id]}"></i></div></div>
        <span class="num muted c-cpsh">${r.share.toFixed(1).replace('.', ',')}%</span>
        <span class="num">${chg}</span>
        <span class="num">${num(r.total / CP.days)}</span>
        <span class="num c-cpsp">${spark(r.values, color[r.id], 96, 30)}</span></div>`;
    }).join('');
  $('#cpTable').querySelectorAll('.tr.r').forEach(el => el.onclick = () => openCompare(CP.rows.find(r => r.id === el.dataset.id), color[el.dataset.id]));
}
function openCompare(r, col) {
  if (!r) return;
  const vals = r.values, hiv = Math.max(1, ...vals.filter(v => v !== null)), many = vals.length > 31;
  const bars = vals.map((v, i) => `<div title="${tglPanjang(CP.dates[i])}: ${v === null ? 'tidak ada data' : num(v)}" style="flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;gap:6px">
      <div style="height:130px;width:100%;display:flex;align-items:flex-end"><div style="width:100%;border-radius:${many ? 2 : 5}px ${many ? 2 : 5}px 2px 2px;background:${v === null ? '#eceef8' : col};height:${v === null ? 3 : Math.max(3, v / hiv * 130)}px"></div></div>
      ${many ? '' : `<small style="color:var(--muted);font-size:10px">${+CP.dates[i].slice(8)}</small>`}</div>`).join('');
  const days = vals.filter(v => v !== null).length;
  $('#modal').innerHTML = `<button class="x" id="mx">${ic('x', 16, 2)}</button>
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:18px;padding-right:36px">
      <div class="avatar" style="background:${col}">${esc(r.name.trim().charAt(0).toUpperCase())}</div>
      <div><h3 style="margin:0;font-size:19px">${esc(r.name)}</h3><small style="color:var(--muted)">${esc(r.category)} · #${esc(r.id)} · ${CP.days} hari terakhir</small></div>
    </div>
    <div class="grid minis" style="margin-bottom:18px">
      ${mini('music', 'Streams', num(r.total), '#4f5fe6')}
      ${mini('compare', 'Per hari', num(r.total / CP.days), '#0ea5a4')}
      ${mini('arrowout', 'vs periode lalu', r.change === null ? null : (r.change >= 0 ? '+' : '') + Math.round(r.change) + '%', r.change !== null && r.change < 0 ? '#e5484d' : '#16a368')}
    </div>
    <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:10px">
      <b>Streams per hari</b><small style="color:var(--muted)">${days} dari ${vals.length} hari ada data · ${tglPanjang(CP.dates[0])} – ${tglPanjang(CP.dates[vals.length - 1])}</small></div>
    <div style="display:flex;gap:${many ? 1 : 5}px">${bars}</div>`;
  $('#veil').classList.add('show');
  $('#mx').onclick = closeModal;
}
async function loadCompare(quiet) {
  if (!quiet) $('#cpKpis').innerHTML = Array(4).fill('<div class="card kpi"><div class="skel" style="height:36px;width:60%"></div><div class="skel" style="height:30px;width:70%;margin-top:18px"></div></div>').join('');
  CP = await api('/api/compare?days=' + CP_DAYS);
  renderCompare();
}

/* ---------- halaman Pengaturan */
let ST = null, ST_LOG = 'all';
const SYNC_OPTS = [
  ['sync_enabled', 'Sinkron harian otomatis', 'Membaca semua akun SoundOn sekali sehari pada jam yang dipilih.'],
  ['sync_balance', 'Baca juga Saldo & Royalti', 'Mengisi Saldo, halaman Royalti, dan Bisa tarik dana.'],
  ['sync_regions', 'Baca juga Asal Streams', 'Streams per negara (Indonesia / Amerika Serikat), maks. 12 artis per akun.'],
  ['sync_transactions', 'Baca juga Riwayat Transaksi', 'Untuk rekap pendapatan bulanan.'],
  ['sync_open_closed', 'Buka Chrome akun yang tertutup', 'Dibuka diperkecil, lalu ditutup lagi setelah dibaca.'],
  ['sync_hidden', 'Sembunyikan Chrome sinkron', 'Tanpa jendela; bila SoundOn menolak, akun itu dibaca dengan Chrome diperkecil.'],
  ['sync_retry_failed', 'Ulangi akun yang gagal', 'Sekali lagi di akhir sinkron untuk akun yang perlu login, dilewati, atau gagal.'],
  ['sync_auto_login', 'Login otomatis saat perlu login', 'Akun dengan data login tersimpan login sendiri lalu langsung dibaca. Atur di Akun › Data login.']
];
function renderSettings() {
  if (!ST) return;
  const s = ST.sync;
  $('#stSub').textContent = `Versi ${ST.version || '—'} · ${ST.last_summary ? 'sinkron terakhir: ' + ST.last_summary : 'belum pernah sinkron'}`;
  $('#liveText').textContent = ST.last_date ? 'Sinkron terakhir ' + tglPanjang(ST.last_date) : 'Belum pernah sinkron';
  const hours = Array.from({length: 24}, (_, h) => `<option value="${h}" ${h === s.sync_hour ? 'selected' : ''}>${String(h).padStart(2, '0')}:00</option>`).join('');
  $('#stSync').innerHTML = SYNC_OPTS.map(([k, t, d]) => `<div class="set">
      <div class="tx"><b>${t}</b><small>${d}</small></div>
      ${k === 'sync_enabled' ? `<select data-k="sync_hour" title="Jam sinkron" ${s.sync_enabled ? '' : 'disabled'}>${hours}</select>` : ''}
      <label class="sw"><input type="checkbox" data-k="${k}" ${s[k] ? 'checked' : ''} aria-label="${esc(t)}"><i></i></label></div>`).join('') +
    `<div class="set"><div class="tx"><b>Chrome berjalan bersamaan</b><small>Lebih banyak = lebih cepat, tetapi komputer lebih berat.</small></div>
      <select data-k="sync_workers">${[1, 2, 3].map(n => `<option value="${n}" ${n === s.sync_workers ? 'selected' : ''}>${n}</option>`).join('')}</select></div>`;
  $('#stSync').querySelectorAll('input[data-k]').forEach(el => el.onchange = () => saveSetting(el.dataset.k, el.checked, el));
  $('#stSync').querySelectorAll('select[data-k]').forEach(el => el.onchange = () => saveSetting(el.dataset.k, +el.value, el));
  $('#stApp').innerHTML = `<span>Versi terpasang</span><b>${esc(ST.version || '—')}</b>
    <span>Pembaruan otomatis</span><b style="color:${ST.auto_update ? 'var(--green)' : 'var(--red)'}">${ST.auto_update ? 'Aktif' : 'Mati'}</b>
    <span>Sumber pembaruan</span><b>${esc(ST.repo || 'Belum diatur')}</b>
    <span>Folder data</span><b style="font-weight:500;color:var(--dim);font-size:12.5px">${esc(ST.data_dir)}</b>`;
  const used = ST.distributors.filter(d => d.count || d.active);
  $('#stDistSub').textContent = `${used.length} dipakai · ${ST.distributors.length} tersedia`;
  $('#stDist').innerHTML = used.map((d, i) => `<div class="dist">
      <span class="rank" style="background:${AVA[i % AVA.length]};color:#fff">${esc(d.name.charAt(0).toUpperCase())}</span>
      <div class="tx"><b>${esc(d.name)}</b><small>${d.count} akun${d.url ? ' · ' + esc(d.url.replace(/^https?:\/\//, '').replace(/\/$/, '')) : ''}</small></div>
      ${d.active ? '<span class="chip neutral">Aktif</span>' : ''}<span class="chip ${d.auto ? 'up' : 'warn'}">${d.auto ? 'Otomatis' : 'Manual'}</span></div>`).join('')
    || '<div class="empty">Belum ada akun di distributor mana pun.</div>';
  $('#stUi').innerHTML = `<div class="set"><div class="tx"><b>Mode warna</b><small>Gelap lebih nyaman di malam hari. "Sistem" mengikuti pengaturan Windows.</small></div>
      <div class="seg" id="stTheme">${[['light','Terang'],['dark','Gelap'],['system','Sistem']].map(([k, l]) =>
        `<button data-t="${k}" class="${THEME_PREF === k ? 'on' : ''}">${l}</button>`).join('')}</div></div>
    <div class="set"><div class="tx"><b>Mulai dengan tampilan klasik</b><small>Matikan agar aplikasi langsung membuka tampilan baru ini (disarankan).</small></div>
      <label class="sw"><input type="checkbox" id="stClassic" ${ST.ui_mode === 'classic' ? 'checked' : ''} aria-label="Mulai dengan tampilan klasik"><i></i></label></div>
    <div class="set"><div class="tx"><b>Tampilan klasik</b><small>Untuk Inventaris HP, pemilik artis, ruang disk, transfer data, kata sandi, dan distributor.</small></div>
      <button class="btn ghost" id="stOpenClassic">${ic('external', 15, 2)}Buka</button></div>`;
  document.querySelectorAll('#stTheme button').forEach(b => b.onclick = () => { if (b.dataset.t !== THEME_PREF) setTheme(b.dataset.t); });
  $('#stClassic').onchange = e => saveSetting('ui_mode', e.target.checked ? 'classic' : 'web', e.target, () => { ST.ui_mode = e.target.checked ? 'classic' : 'web'; });
  $('#stOpenClassic').onclick = e => doAction({action: 'show_classic'}, e.currentTarget, 'Membuka…').catch(() => {});
  $('#stReset').innerHTML = ic('trash', 15, 2) + 'Hapus data…';
  $('#stReset').onclick = openResetModal;
  renderLog();
}
function renderLog() {
  document.querySelectorAll('#stLogF button').forEach(b => b.classList.toggle('on', b.dataset.f === ST_LOG));
  const map = {OK:['Berhasil','up'], LOGIN:['Perlu login','warn'], GAGAL:['Gagal','down'], LEWATI:['Dilewati','neutral']};
  const rows = ST.log.filter(l => ST_LOG === 'all' || (ST_LOG === 'ok') === (l.status === 'OK'));
  const bad = ST.log.filter(l => l.status !== 'OK').length;
  $('#stLogSub').textContent = ST.log.length ? `${ST.log.length} catatan terakhir · ${bad} perlu perhatian` : '';
  $('#stLog').innerHTML = rows.length ? `<div class="tr h lg2"><span>Waktu</span><span>Status</span><span>Akun</span><span class="note">Catatan</span></div>` +
    rows.map(l => `<div class="tr r lg2"><span class="muted" style="font-size:12.5px">${esc(shortTime(l.time))}</span>
      <span><span class="chip ${map[l.status][1]}">${map[l.status][0]}</span></span>
      <div class="who"><div><b style="font-weight:600">${esc(l.name)}</b><small>#${esc(l.id)}</small></div></div>
      <span class="note" title="${esc(l.note)}">${esc(l.note)}</span></div>`).join('')
    : `<div class="empty" style="padding:36px 6px"><b>${ST.log.length ? 'Tidak ada catatan' : 'Belum ada riwayat sinkron'}</b>${ST.log.length ? 'Semua sinkron terakhir berhasil.' : 'Riwayat muncul setelah Sinkron pertama.'}</div>`;
}
async function saveSetting(key, value, el, after) {
  el.disabled = true;
  try {
    const r = await fetch('/api/settings', {method: 'POST', cache: 'no-store',
      headers: {'X-Token': TOKEN, 'Content-Type': 'application/json'}, body: JSON.stringify({[key]: value})});
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || ('HTTP ' + r.status));
    if (after) after(); else ST.sync[key] = value;
    STAMP = null;           // perubahan ini menulis ui_settings.json; jangan dianggap "data baru"
    toast('Pengaturan disimpan');
  } catch (e) {
    toast('Gagal menyimpan: ' + e.message);
  }
  el.disabled = false;
  renderSettings();
}
async function loadSettings(quiet) {
  if (!quiet) $('#stSync').innerHTML = Array(5).fill('<div class="set"><div class="skel" style="height:34px;flex:1"></div></div>').join('');
  ST = await api('/api/settings');
  renderSettings();
}

/* ---------- streams harian (4.40.0) */
let HR = null, HR_ID = '', HR_DAYS = 14;
const HR_COLORS = ['#4f5fe6','#14b8a6','#f59e0b','#ec4899','#3b82f6','#8b5cf6','#10b981','#f97316','#64748b','#e11d48'];
function openDaily(id) {
  closeModal(); HR_ID = String(id || '');
  if (CUR === 'harian') load(); else location.hash = '#harian';
}
function renderHarian() {
  const d = HR, acc = d.account;
  $('#hrSub').textContent = acc ? `${acc.name} · #${acc.id} · ${acc.category} · ${d.days} hari terakhir`
    : `Semua akun ${d.distributor} · ${d.days} hari terakhir`;
  $('#hrAcc').innerHTML = `<option value="">Semua akun (per akun)</option>` +
    d.accounts.map(a => `<option value="${esc(a.id)}" ${acc && acc.id === a.id ? 'selected' : ''}>${esc(a.name)}</option>`).join('') +
    (acc && !d.accounts.some(a => a.id === acc.id) ? `<option value="${esc(acc.id)}" selected>${esc(acc.name)}</option>` : '');
  document.querySelectorAll('#hrDays button').forEach(b => b.classList.toggle('on', +b.dataset.d === d.days));
  const lastI = d.totals.findIndex(v => v);
  $('#liveText').textContent = lastI >= 0 ? 'Data harian s.d. ' + tglPanjang(d.dates[lastI]) : 'Belum ada data harian';
  $('#hrKpis').innerHTML = [
    kpiCard({label: 'Total streams', icon: 'music', color: '#4f5fe6', soft: '#e8ebfd', value: d.active_days ? num(d.grand) : null,
             naText: 'Belum ada data', foot: `${d.active_days} dari ${d.days} hari ada data`}),
    kpiCard({label: 'Rata-rata / hari', icon: 'compare', color: '#0ea5a4', soft: '#ddf5f3', value: d.active_days ? num(d.avg) : null,
             naText: '—', foot: 'dari hari yang ada datanya'}),
    kpiCard({label: 'Hari tertinggi', icon: 'calendar', color: '#e39a1f', soft: '#fdf1dc', value: d.best ? d.best.label : null,
             naText: '—', foot: d.best ? num(d.best.value) + ' streams' : ''}),
    kpiCard({label: acc ? 'Artis' : 'Akun', icon: acc ? 'headphones' : 'users', color: '#16a368', soft: '#e1f5ec',
             value: acc ? (d.has_art ? String(d.cols.length) : null) : String(d.cols.length),
             naText: 'Belum terbaca', foot: acc ? (d.has_art ? 'kolom per artis di tabel' : 'Sinkron ulang untuk rincian per artis') : 'akun dengan data harian'})
  ].join('');
  $('#hrNote').textContent = acc ? (d.has_art ? 'Kolom = artis · Total dari SoundOn' : 'Rincian per artis belum terbaca — Sinkron ulang akun ini') : 'Kolom = akun · pilih akun untuk rincian per artis';
  $('#hrCsv').innerHTML = ic('download', 16, 2) + 'Ekspor CSV';
  $('#hrCsv').disabled = !d.active_days;
  if (!d.active_days) {
    $('#hrTable').innerHTML = `<div class="empty" style="padding:48px 10px"><b>Belum ada data harian</b>${d.auto ? 'Data per hari terisi otomatis setelah Sinkron.' : 'Data per hari baru tersedia untuk SoundOn.'}</div>`;
    $('#hrFoot').innerHTML = ''; return;
  }
  const cols = d.cols, showCols = acc ? d.has_art : true;
  const max = cols.map(c => Math.max(1, ...c.values.map(v => v || 0)));
  const tint = (v, m) => v ? `background:rgba(79,95,230,${(0.04 + 0.16 * v / m).toFixed(3)})` : '';
  const head = `<tr><th>Tanggal</th>${showCols ? cols.map((c, i) => `<th title="${esc(c.label)}"><span class="sw2" style="background:${HR_COLORS[i % HR_COLORS.length]}"></span><span class="lbl-art">${esc(c.label)}</span></th>`).join('') : ''}<th class="tot">${showCols ? 'Total' : 'Streams'}</th></tr>`;
  const tmax = Math.max(1, ...d.totals.map(v => v || 0));
  const body = d.dates.map((iso, r) => {
    const we = /^(Sab|Min)/.test(d.labels[r]);
    return `<tr class="${we ? 'we' : ''}"><td>${esc(d.labels[r])}</td>${showCols ? cols.map((c, i) => {
      const v = c.values[r]; return v ? `<td style="${tint(v, max[i])}">${num(v)}</td>` : `<td class="na">·</td>`;
    }).join('') : ''}${d.totals[r] ? `<td class="tot" style="${showCols ? '' : tint(d.totals[r], tmax)}">${num(d.totals[r])}</td>` : '<td class="tot na">·</td>'}</tr>`;
  }).join('');
  const foot = `<tr><td>Total</td>${showCols ? cols.map(c => `<td>${num(c.total)}</td>`).join('') : ''}<td>${num(d.grand)}</td></tr>`;
  $('#hrTable').innerHTML = `<table class="hr"><thead>${head}</thead><tbody>${body}</tbody><tfoot>${foot}</tfoot></table>`;
  $('#hrFoot').innerHTML = `<span>Terbaru di atas · hari tanpa data ditandai <b>·</b> (SoundOn biasanya menampilkan angka harian 1–2 hari kemudian)</span>
    <span>${acc ? `<button class="link" id="hrBack">← Semua akun</button>` : ''}</span>`;
  const back = $('#hrBack'); if (back) back.onclick = () => { HR_ID = ''; loadHarian(); };
}
function exportHarian() {
  const d = HR; if (!d) return;
  const showCols = d.account ? d.has_art : true;
  const q = v => { const t = String(v ?? ''); return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; };
  const lines = [['Tanggal', ...(showCols ? d.cols.map(c => c.label) : []), showCols ? 'Total' : 'Streams'].map(q).join(',')];
  d.dates.forEach((iso, r) => lines.push([iso, ...(showCols ? d.cols.map(c => c.values[r] || 0) : []), d.totals[r] || 0].map(q).join(',')));
  lines.push(['Total', ...(showCols ? d.cols.map(c => c.total) : []), d.grand].map(q).join(','));
  const name = (d.account ? d.account.name : 'semua_akun').replace(/[^\w.-]+/g, '_').replace(/^_+|_+$/g, '') || 'akun';
  const blob = new Blob(['﻿' + lines.join('\r\n')], {type: 'text/csv;charset=utf-8'});
  const url = URL.createObjectURL(blob), link = document.createElement('a');
  link.href = url; link.download = `data_harian_${name}_${d.days}hari.csv`;
  document.body.appendChild(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
  toast('CSV disimpan ke folder Unduhan');
}
async function loadHarian(quiet) {
  if (!quiet) $('#hrTable').innerHTML = '<div style="padding:14px"><div class="skel" style="height:260px"></div></div>';
  try {
    HR = await api(`/api/daily?days=${HR_DAYS}` + (HR_ID ? '&id=' + encodeURIComponent(HR_ID) : ''));
  } catch (e) {
    if (HR_ID) { HR_ID = ''; HR = await api(`/api/daily?days=${HR_DAYS}`); toast('Akun tidak ditemukan · menampilkan semua akun'); }
    else throw e;
  }
  renderHarian();
}

/* ---------- aksi: sinkron, unggah, tambah/edit akun (4.39.0) */
let APP = null, APP_SEEN_RUN = false, APP_HIDE_DONE = '';
async function post(path, body) {
  const r = await fetch(path, {method: 'POST', cache: 'no-store',
    headers: {'X-Token': TOKEN, 'Content-Type': 'application/json'}, body: JSON.stringify(body)});
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || ('HTTP ' + r.status));
  return d;
}
function busy(btn, on, label) {
  if (!btn) return;
  if (on) { btn.dataset.html = btn.innerHTML; btn.disabled = true; btn.innerHTML = `<span class="spin">${ic('sync', 15, 2)}</span>${label || 'Memproses…'}`; }
  else { btn.disabled = false; if (btn.dataset.html) btn.innerHTML = btn.dataset.html; }
}
async function doAction(body, btn, label) {
  busy(btn, true, label);
  try {
    const d = await post('/api/action', body);
    if (d.message) toast(d.message);
    pollApp();
    return d;
  } catch (e) { toast(e.message); throw e; }
  finally { busy(btn, false); }
}
function minutesText(m) {
  if (!m) return 'kurang dari 1 menit';
  if (m < 60) return '± ' + m + ' menit';
  const h = Math.floor(m / 60), r = m % 60;
  return '± ' + h + ' jam' + (r ? ' ' + r + ' menit' : '');
}
async function pollApp() {
  const wasRunning = !!(APP && APP.running);
  try { APP = await api('/api/app'); } catch (e) { return; }
  if (wasRunning && !APP.running) { STAMP = null; load(true); }   // sinkron selesai: tampilkan angka terbaru sekarang
  renderTopActions(); renderSyncBar();
  clearTimeout(pollApp._t);
  pollApp._t = setTimeout(pollApp, APP && APP.running ? 2500 : 15000);
}
function renderTopActions() {
  const sb = $('#syncBtn'), ub = $('#upBtn');
  const connected = APP && APP.connected;
  ub.innerHTML = ic('upload', 16, 2) + '<span class="lbl">Unggah lagu</span>';
  ub.style.display = connected ? '' : 'none';
  if (!connected) { sb.style.display = 'none'; return; }
  sb.style.display = '';
  sb.innerHTML = APP.running ? `<span class="spin">${ic('sync', 16, 2)}</span>${APP.kind === 'login' ? 'Login' : 'Sinkron'} ${APP.n && APP.i ? APP.i + '/' + APP.n : '…'}` : ic('sync', 16, 2) + 'Sinkron';
}
let APP_LAST_KIND = 'sync';
function renderSyncBar() {
  const bar = $('#syncbar');
  if (!APP || !APP.connected) { bar.className = 'card syncbar'; return; }
  if (APP.running) {
    APP_SEEN_RUN = true;
    APP_LAST_KIND = APP.kind || 'sync';
    if (APP_LAST_KIND === 'login') {
      const st = APP.n && APP.i > 0, pc = st ? Math.round((APP.i - 1) / APP.n * 100) : 0;
      bar.className = 'card syncbar show fade';
      bar.innerHTML = `<span class="sbic"><span class="spin">${ic('key', 19, 2)}</span></span>
        <div class="sbt"><b>${APP.stopping ? 'Menghentikan login setelah akun ini…' : st ? `Login otomatis · akun ${APP.i} dari ${APP.n}` : 'Login otomatis dimulai · menyiapkan Chrome…'}</b>
          <small>${st ? esc(APP.current) + ' · ' : ''}akun yang masih login dilewati</small>
          <div class="pbar ${st ? '' : 'ind'}"><i style="width:${pc}%"></i></div></div>
        ${APP.stopping ? '' : `<button class="btn ghost" id="sbStop">${ic('stop', 14, 2)}Hentikan</button>`}`;
      const sp = $('#sbStop'); if (sp) sp.onclick = e => doAction({action: 'sync_stop'}, e.currentTarget, 'Menghentikan…');
      return;
    }
    const started = APP.n && APP.i > 0;
    const pct = started ? Math.round((APP.i - 1) / APP.n * 100) : 0;
    const left = APP.n ? Math.ceil((APP.n - Math.max(0, APP.i - 1)) * APP.per_account_minutes) : 0;
    bar.className = 'card syncbar show fade';
    bar.innerHTML = `<span class="sbic"><span class="spin">${ic('sync', 19, 2)}</span></span>
      <div class="sbt"><b>${APP.stopping ? 'Menghentikan sinkron setelah akun ini…' : started ? `Sinkron berjalan · akun ${APP.i} dari ${APP.n}` : 'Sinkron dimulai · menyiapkan Chrome…'}</b>
        <small>${started ? esc(APP.current) + ' · ' : ''}${APP.n && !APP.stopping ? 'sisa ' + minutesText(left) + ' · ' : ''}data tampil otomatis begitu terbaca</small>
        <div class="pbar ${started ? '' : 'ind'}"><i style="width:${pct}%"></i></div></div>
      ${APP.stopping ? '' : `<button class="btn ghost" id="sbStop">${ic('stop', 14, 2)}Hentikan</button>`}`;
    const st = $('#sbStop'); if (st) st.onclick = e => doAction({action: 'sync_stop'}, e.currentTarget, 'Menghentikan…');
    return;
  }
  if (APP_LAST_KIND === 'login') {
    const lt = APP.text || '';
    if (!APP_SEEN_RUN || !lt || APP_HIDE_DONE === lt) { bar.className = 'card syncbar'; return; }
    const lw = /gagal/i.test(lt) && !/ 0 gagal/.test(lt);
    bar.className = 'card syncbar show fade ' + (lw ? 'warn' : 'done');
    bar.innerHTML = `<span class="sbic">${ic(lw ? 'bell' : 'check', 19, 2)}</span>
      <div class="sbt"><b>${lw ? 'Login otomatis selesai — ada akun yang gagal' : 'Login otomatis selesai'}</b><small>${esc(lt)}</small></div>
      <button class="btn ghost" id="sbLog">Lihat riwayat</button>
      <button class="btn ghost" id="sbClose" title="Tutup">${ic('x', 14, 2)}</button>`;
    $('#sbLog').onclick = () => { location.hash = '#pengaturan'; };
    $('#sbClose').onclick = () => { APP_HIDE_DONE = lt; renderSyncBar(); };
    return;
  }
  // Setelah sinkron selesai (yang terlihat di jendela ini): ringkasan + tombol ulangi.
  const key = APP.last_summary || '';
  if (!APP_SEEN_RUN || !key || APP_HIDE_DONE === key) { bar.className = 'card syncbar'; return; }
  const warn = APP.retry_count > 0 || /gagal \(/i.test(key);
  bar.className = 'card syncbar show fade ' + (warn ? 'warn' : 'done');
  bar.innerHTML = `<span class="sbic">${ic(warn ? 'bell' : 'check', 19, 2)}</span>
    <div class="sbt"><b>${warn ? 'Sinkron selesai — ada akun yang belum berhasil' : 'Sinkron selesai'}</b><small>${esc(key)}</small></div>
    ${APP.retry_count ? `<button class="btn primary" id="sbRetry">${ic('sync', 14, 2)}Ulangi ${APP.retry_count} akun</button>` : ''}
    <button class="btn ghost" id="sbLog">Lihat riwayat</button>
    <button class="btn ghost" id="sbClose" title="Tutup">${ic('x', 14, 2)}</button>`;
  const rt = $('#sbRetry'); if (rt) rt.onclick = e => doAction({action: 'sync_retry'}, e.currentTarget, 'Memulai…');
  $('#sbLog').onclick = () => { location.hash = '#pengaturan'; };
  $('#sbClose').onclick = () => { APP_HIDE_DONE = key; renderSyncBar(); };
}
function openModal(html) {
  $('#modal').className = 'card modal';
  $('#modal').innerHTML = `<button class="x" id="mx">${ic('x', 16, 2)}</button>` + html;
  $('#veil').classList.add('show');
  $('#mx').onclick = closeModal;
}
function monthOptions(sel) {
  const opts = [...$('#month').options].map(o => [o.value, o.textContent]);
  return `<option value="">Otomatis (bulan berjalan)</option>` +
    opts.map(([v, t]) => `<option value="${esc(v)}" ${v === sel ? 'selected' : ''}>${esc(t)}</option>`).join('');
}
function openSyncModal(ids, name) {
  if (!APP || !APP.connected) { toast('Aplikasi utama tidak terhubung. Buka tampilan ini dari tombol "Tampilan baru".'); return; }
  if (APP.running) { toast('Sinkron sedang berjalan · ' + (APP.text || '')); return; }
  const n = ids ? ids.length : APP.soundon_count, o = APP.options;
  const what = ['Streams & Pendengar', o.balance && 'Saldo & royalti', o.regions && 'Asal Streams', o.transactions && 'Riwayat transaksi'].filter(Boolean).join(', ');
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('sync', 18, 2)}</span>
      <div><h3>${ids ? 'Sinkron ' + esc(name || 'akun ini') : 'Sinkron semua akun'}</h3><p>${ids ? 'Hanya akun ini yang dibaca dari SoundOn' : n + ' akun SoundOn dibaca satu per satu'}</p></div></div>
    <div class="form"><label class="fld">Periode<select id="syMonth">${monthOptions('')}</select>
      <small>Otomatis = bulan ini (tanggal 1–3 juga bulan lalu), sama seperti sinkron terjadwal.</small></label></div>
    <div class="facts">
      <div><span>${ic('check', 15, 2)}</span>Dibaca: ${esc(what)}</div>
      <div><span>${ic('check', 15, 2)}</span>${o.open_closed ? 'Chrome akun yang tertutup dibuka ' + (o.hidden ? 'tanpa jendela (tersembunyi)' : 'diperkecil') + ', lalu ditutup lagi' : 'Hanya akun yang Chrome-nya sedang terbuka'}${o.workers > 1 ? ' · ' + o.workers + ' Chrome bersamaan' : ''}</div>
      <div><span>${ic('check', 15, 2)}</span>Perkiraan waktu ${minutesText(Math.max(1, Math.round(n * APP.per_account_minutes)))} · aplikasi tetap bisa dipakai</div>
    </div>
    <div class="ferr" id="syErr"></div>
    <div class="mact">${!ids && APP.retry_count ? `<button class="btn ghost" id="syRetry">Ulangi ${APP.retry_count} yang belum berhasil</button><span class="spacer"></span>` : ''}
      <button class="btn ghost" id="syCancel">Batal</button>
      <button class="btn primary" id="syGo">${ic('sync', 15, 2)}Mulai sinkron</button></div>
    <p style="color:var(--muted);font-size:12px;margin:12px 0 0">Ubah apa yang dibaca di Pengaturan › Sinkron otomatis.</p>`);
  $('#syCancel').onclick = closeModal;
  const go = async (body, btn) => {
    $('#syErr').textContent = '';
    try { await doAction(body, btn, 'Memulai…'); closeModal(); } catch (e) { $('#syErr').textContent = e.message; }
  };
  $('#syGo').onclick = e => {
    const body = {action: 'sync'}; const m = $('#syMonth').value;
    if (m) body.month = m; if (ids) body.ids = ids;
    go(body, e.currentTarget);
  };
  const rt = $('#syRetry'); if (rt) rt.onclick = e => go({action: 'sync_retry'}, e.currentTarget);
}
function catOptions(sel) {
  const cats = (APP && APP.categories) || (AK && AK.categories) || [];
  const list = cats.includes(sel) || !sel ? cats : [sel, ...cats];
  return list.map(c => `<option ${c === sel ? 'selected' : ''}>${esc(c)}</option>`).join('') + `<option value="__new">＋ Kategori baru…</option>`;
}
function wireCat(selId, newId) {
  const s = $(selId), n = $(newId);
  s.onchange = () => { n.parentElement.style.display = s.value === '__new' ? '' : 'none'; if (s.value === '__new') n.focus(); };
}
function catValue(selId, newId) { return $(selId).value === '__new' ? $(newId).value.trim() : $(selId).value; }
function openAddModal() {
  if (!APP || !APP.connected) { toast('Aplikasi utama tidak terhubung. Buka tampilan ini dari tombol "Tampilan baru".'); return; }
  const dists = APP.distributors || [APP.active_distributor];
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('plus', 18, 2)}</span>
      <div><h3>Tambah akun</h3><p>Akun baru langsung muncul di aplikasi desktop dan di sini</p></div></div>
    <div class="form">
      <label class="fld">Nama akun<input id="adName" maxlength="80" placeholder="mis. Nama artis atau label" autocomplete="off"></label>
      <div class="g2">
        <label class="fld">Kategori / negara<select id="adCat">${catOptions('Indonesia')}</select></label>
        <label class="fld">Distributor<select id="adDist">${dists.map(d => `<option ${d === APP.active_distributor ? 'selected' : ''}>${esc(d)}</option>`).join('')}</select></label>
      </div>
      <label class="fld" style="display:none">Nama kategori baru<input id="adCatNew" maxlength="40" autocomplete="off"></label>
    </div>
    <div class="form" id="adLogin" style="margin-top:12px">
      <div class="g2">
        <label class="fld">Email SoundOn<input id="adEmail" type="email" maxlength="254" autocomplete="off" spellcheck="false" placeholder="opsional"></label>
        <label class="fld">Kata sandi<span class="pwrow"><input id="adPw" type="password" maxlength="254" autocomplete="new-password" placeholder="opsional"><button class="btn ghost" id="adShow" type="button">${ic('eye', 15, 2)}</button></span></label>
      </div>
    </div>
    <div class="facts"><div><span>${ic('check', 15, 2)}</span><span id="adNote" style="color:inherit;margin:0;flex:1;min-width:0;line-height:1.45">Isi email + kata sandi SoundOn agar akun langsung login sendiri setelah ditambahkan.</span></div></div>
    <div class="ferr" id="adErr"></div>
    <div class="mact"><button class="btn ghost" id="adCancel">Batal</button>
      <button class="btn primary" id="adGo">${ic('plus', 15, 2)}Tambah akun</button></div>`);
  wireCat('#adCat', '#adCatNew');
  $('#adName').focus();
  $('#adCancel').onclick = closeModal;
  $('#adShow').onclick = () => { const i = $('#adPw'); i.type = i.type === 'password' ? 'text' : 'password'; };
  const syncDist = () => {
    const so = $('#adDist').value === 'SoundOn';
    $('#adLogin').style.display = so ? '' : 'none';
    $('#adNote').textContent = so ? 'Isi email + kata sandi SoundOn agar akun langsung login sendiri setelah ditambahkan.'
      : 'Login otomatis hanya untuk akun SoundOn; akun ini diisi manual.';
  };
  $('#adDist').onchange = syncDist; syncDist();
  const submit = async () => {
    const btn = $('#adGo'), name = $('#adName').value.trim(), cat = catValue('#adCat', '#adCatNew'), dist = $('#adDist').value;
    const email = dist === 'SoundOn' ? $('#adEmail').value.trim() : '', pw = dist === 'SoundOn' ? $('#adPw').value : '';
    if (!name) { $('#adErr').textContent = 'Nama akun wajib diisi.'; $('#adName').focus(); return; }
    if (!cat) { $('#adErr').textContent = 'Isi nama kategori baru.'; $('#adCatNew').focus(); return; }
    if ((email || pw) && !(email && pw)) { $('#adErr').textContent = email ? 'Isi kata sandi juga, atau kosongkan email.' : 'Isi email juga, atau kosongkan kata sandi.'; return; }
    $('#adErr').textContent = '';
    try {
      const body = {action: 'account_add', name, category: cat, distributor: dist};
      if (email) { body.email = email; body.password = pw; }
      const d = await doAction(body, btn, 'Menyimpan…');
      if (d.login) closeModal();
      else if (dist === 'SoundOn' && d.id !== undefined) {
        openModal(`<div class="mh"><span class="badge" style="background:var(--green-soft);color:var(--green)">${ic('check', 18, 2)}</span>
          <div><h3>Akun ditambahkan</h3><p>${esc(name)} · #${esc(d.id)}</p></div></div>
          <p style="color:var(--ink2);margin:16px 0 0">Langkah berikutnya: buka Chrome akun ini lalu login ke SoundOn sekali. Setelah itu klik <b>Sinkron akun ini</b>.</p>
          <div class="mact" style="margin-top:20px"><button class="btn ghost" id="okClose">Nanti saja</button>
            <button class="btn primary" id="okOpen">${ic('external', 15, 2)}Buka Chrome & login</button></div>`);
        $('#okClose').onclick = closeModal;
        $('#okOpen').onclick = async e => { try { await doAction({action: 'account_open', id: d.id}, e.currentTarget, 'Membuka…'); closeModal(); } catch (x) {} };
      } else closeModal();
      showNewAccount(d.id, dist);
    } catch (e) {
      $('#adErr').textContent = e.message;
      // Bila aplikasi utama lambat menjawab, akun bisa tetap tersimpan: muat ulang daftar sebentar lagi.
      setTimeout(() => { STAMP = null; load(true); }, 4000);
    }
  };
  $('#adGo').onclick = submit;
  $('#adName').onkeydown = e => { if (e.key === 'Enter') submit(); };
}
// Akun yang baru ditambahkan: buka halaman Akun, buang filter yang menyembunyikannya, lalu sorot barisnya.
function showNewAccount(id, dist) {
  STAMP = null;
  const active = (AK && AK.distributor) || APP.active_distributor;
  if (id === undefined || id === null || (dist && active && dist !== active)) {
    if (dist && active && dist !== active) toast(`Akun ditambahkan ke distributor ${dist}. Ganti distributor ke ${dist} untuk melihatnya.`);
    load(true); return;
  }
  AK_NEW = id; AK_CAT = 'Semua'; AK_OWNER = '';
  if ($('#akQ')) $('#akQ').value = '';
  if (CUR !== 'akun') location.hash = '#akun';     // route() memuat halaman Akun
  else load(true);
}
function amountText(v, cur) {
  if (v === null || v === undefined) return '';
  return cur === 'USD' ? new Intl.NumberFormat('id-ID', {minimumFractionDigits: 2, maximumFractionDigits: 2}).format(v) : nf.format(Math.round(v));
}
function parseAmount(raw, cur) {
  let t = String(raw || '').trim().replace(/\s| /g, '').replace(/^(rp|idr|usd|us\$|\$)/i, '');
  if (!t) return null;
  if (!/^[0-9.,]+$/.test(t)) return NaN;
  const lastDot = t.lastIndexOf('.'), lastCom = t.lastIndexOf(',');
  if (lastDot >= 0 && lastCom >= 0) {
    const dec = lastDot > lastCom ? '.' : ',';
    t = t.split(dec === '.' ? ',' : '.').join('').replace(dec, '.');
  } else if (lastCom >= 0 || lastDot >= 0) {
    const sep = lastCom >= 0 ? ',' : '.', parts = t.split(sep);
    t = (parts.length === 2 && parts[1].length <= 2 && (cur === 'USD' || sep === ',')) ? parts.join('.') : parts.join('');
  }
  const v = Number(t);
  return isFinite(v) ? v : NaN;
}
async function openEditModal(id) {
  if (!APP || !APP.connected) { toast('Aplikasi utama tidak terhubung. Buka tampilan ini dari tombol "Tampilan baru".'); return; }
  let rows = AK && AK.rows, auto = AK ? AK.auto : true;
  if (!rows || !rows.some(r => String(r.id) === String(id))) {
    try { const d = await api('/api/accounts'); rows = d.rows; auto = d.auto; } catch (e) { toast(e.message); return; }
  }
  const a = rows.find(r => String(r.id) === String(id));
  if (!a) { toast('Akun tidak ditemukan. Muat ulang halaman.'); return; }
  const cur = a.currency || 'IDR';
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('pencil', 18, 2)}</span>
      <div><h3>Edit akun</h3><p>#${esc(a.id)} · perubahan langsung tersimpan di aplikasi desktop</p></div></div>
    <div class="form">
      <label class="fld">Nama akun<input id="edName" maxlength="80" value="${esc(a.name)}" autocomplete="off"></label>
      <label class="fld">Kategori / negara<select id="edCat">${catOptions(a.category)}</select></label>
      <label class="fld" style="display:none">Nama kategori baru<input id="edCatNew" maxlength="40" autocomplete="off"></label>
      <div class="g3">
        <label class="fld">Jumlah HP<input id="edHp" type="number" min="0" max="100000" value="${a.phones || 0}"></label>
        <label class="fld">Jumlah artis<input id="edArt" type="number" min="0" max="100000" value="${a.artists || 0}"></label>
        <label class="fld">Jumlah lagu<input id="edSong" type="number" min="0" max="100000" value="${a.songs || 0}"></label>
      </div>
      <div class="g2">
        <label class="fld">Saldo tersedia<input id="edBal" inputmode="decimal" value="${esc(amountText(a.balance, cur))}" placeholder="belum dibaca">
          <small>${auto ? 'Untuk SoundOn, saldo diperbarui otomatis setiap Sinkron.' : 'Isi sesuai saldo di situs distributor.'}</small></label>
        <label class="fld">Mata uang<select id="edCur"><option ${cur === 'IDR' ? 'selected' : ''}>IDR</option><option ${cur === 'USD' ? 'selected' : ''}>USD</option></select></label>
      </div>
    </div>
    <div class="ferr" id="edErr"></div>
    <div class="mact"><button class="btn ghost" id="edCancel">Batal</button>
      <button class="btn primary" id="edGo">${ic('check', 15, 2)}Simpan</button></div>`);
  wireCat('#edCat', '#edCatNew');
  $('#edCancel').onclick = closeModal;
  $('#edGo').onclick = async e => {
    const body = {action: 'account_edit', id: a.id}, err = t => { $('#edErr').textContent = t; };
    const name = $('#edName').value.trim(), cat = catValue('#edCat', '#edCatNew');
    if (!name) return err('Nama akun wajib diisi.');
    if (!cat) return err('Isi nama kategori baru.');
    if (name !== a.name) body.name = name;
    if (cat !== a.category) body.category = cat;
    for (const [k, el, old] of [['phone_count', '#edHp', a.phones || 0], ['artist_count', '#edArt', a.artists || 0], ['song_count', '#edSong', a.songs || 0]]) {
      const v = Number($(el).value);
      if (!Number.isInteger(v) || v < 0 || v > 100000) return err('Jumlah HP, artis, dan lagu harus angka bulat 0–100.000.');
      if (v !== old) body[k] = v;
    }
    const newCur = $('#edCur').value, rawBal = $('#edBal').value.trim();
    if (rawBal !== amountText(a.balance, cur) || newCur !== cur) {
      const v = parseAmount(rawBal, newCur);
      if (v === null) { if (a.balance !== null) return err('Saldo tidak boleh dikosongkan. Isi 0 bila memang kosong.'); }
      else if (isNaN(v) || v < 0) return err('Saldo harus angka. Contoh IDR: 4.160.229 · USD: 12,50');
      else { body.balance = v; body.currency = newCur; }
    }
    if (Object.keys(body).length === 2) { closeModal(); return; }
    err('');
    try { await doAction(body, e.currentTarget, 'Menyimpan…'); closeModal(); STAMP = null; load(true); }
    catch (x) { err(x.message); }
  };
}

/* ---------- navigasi + muat ulang otomatis */

/* ---------- 4.41.0: animasi (pil menu meluncur, halaman masuk bertahap, angka menghitung naik) */
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
function movePills() {
  document.querySelectorAll('.nav').forEach(nav => {
    const pill = nav.querySelector('.pill'), on = nav.querySelector('button.on');
    if (!pill) return;
    if (!on) { pill.style.opacity = 0; return; }
    pill.style.height = on.offsetHeight + 'px';
    pill.style.transform = `translateY(${on.offsetTop}px)`;
    pill.style.opacity = 1;
  });
}
// Animasi grafik hanya saat datanya baru/berubah (bukan saat jendela diubah ukurannya).
let CHART_FRESH = 0;   // sesaat setelah pindah halaman: grafik selalu dianimasikan
function chartAnim(svg, key) {
  const k = String(key).length > 400 ? String(key).length + ':' + String(key).slice(0, 200) + String(key).slice(-200) : String(key);
  if (!REDUCED && (svg.dataset.ck !== k || Date.now() < CHART_FRESH)) { svg.classList.remove('anim'); void svg.getBoundingClientRect(); svg.classList.add('anim'); }
  else svg.classList.remove('anim');
  svg.dataset.ck = k;
}
// Kilau kaca mengikuti kursor (hanya kartu yang sedang disorot).
let SHINE_RAF = 0, SHINE_EV = null;
document.addEventListener('pointermove', e => {
  SHINE_EV = e; if (SHINE_RAF || REDUCED) return;
  SHINE_RAF = requestAnimationFrame(() => {
    SHINE_RAF = 0; const ev = SHINE_EV, c = ev.target.closest && ev.target.closest('.card');
    if (!c) return;
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', (ev.clientX - r.left) + 'px'); c.style.setProperty('--my', (ev.clientY - r.top) + 'px');
  });
}, {passive: true});
function enterPage(el, fresh) {
  if (fresh) CHART_FRESH = Date.now() + 1800;
  if (!el || REDUCED || !fresh) return;
  el.classList.remove('enter'); void el.offsetWidth;
  el.classList.add('enter');
  clearTimeout(enterPage._t); enterPage._t = setTimeout(() => el.classList.remove('enter'), 1600);
}
// Setelah konten halaman diisi: beri urutan muncul (--d) dan hitung naik angka KPI.
// Angka besar di kartu KPI: kecilkan huruf sampai muat (tidak terpotong "Rp 2.977....").
function fitVal(node) {
  if (node.dataset.anim === '1' || node.children.length) return;
  node.style.fontSize = '';
  let size = parseFloat(getComputedStyle(node).fontSize) || 30;
  while (node.scrollWidth > node.clientWidth && size > 17) { size -= 1; node.style.fontSize = size + 'px'; }
}
window.addEventListener('resize', () => {
  clearTimeout(fitVal._t);
  fitVal._t = setTimeout(() => document.querySelectorAll('#pg-' + CUR + ' .kpi .val').forEach(fitVal), 150);
});
function settle(el) {
  if (el) el.querySelectorAll('.kpi .val').forEach(fitVal);
  if (!el || REDUCED) return;
  if (el.classList.contains('enter')) el.querySelectorAll('.hero, .card').forEach((c, i) => c.style.setProperty('--d', Math.min(i, 12)));
  el.querySelectorAll('.kpi .val').forEach(countUp);
}
function countUp(node) {
  if (node.dataset.anim === '1' || node.children.length) return;
  const txt = node.textContent, m = txt.match(/\d[\d.,]*/);
  if (!m || node.dataset.counted === txt) return;
  node.dataset.counted = txt; node.dataset.anim = '1';
  const raw = m[0], en = txt.includes('$');
  const dec = en ? (raw.split('.')[1] || '').length : (raw.split(',')[1] || '').length;
  const target = parseFloat(en ? raw.replace(/,/g, '') : raw.replace(/\./g, '').replace(',', '.'));
  if (!isFinite(target) || target === 0) { node.dataset.anim = ''; return; }
  const fmt = new Intl.NumberFormat(en ? 'en-US' : 'id-ID', {minimumFractionDigits: dec, maximumFractionDigits: dec});
  const pre = txt.slice(0, m.index), post = txt.slice(m.index + raw.length), t0 = performance.now(), D = 700;
  const step = t => {
    const k = Math.min(1, (t - t0) / D), e = 1 - Math.pow(1 - k, 3);
    if (node.dataset.counted !== txt) { node.dataset.anim = ''; return; }    // isi diganti render baru
    node.textContent = k < 1 ? pre + fmt.format(target * e) + post : txt;
    if (k < 1) requestAnimationFrame(step); else node.dataset.anim = '';
  };
  requestAnimationFrame(step);
}
new MutationObserver(muts => {
  const pg = $('#pg-' + CUR);
  if (pg && muts.some(m => pg.contains(m.target))) { clearTimeout(settle._t); settle._t = setTimeout(() => settle(pg), 30); }
}).observe(document.body, {childList: true, subtree: true});

/* ---------- Royalti: pendapatan masuk (Riwayat Transaksi, semua bulan, per mata uang) */
function renderIncome() {
  const I = RY.income || {currencies: []};
  if (!I.currencies.length) {
    $('#ryInTiles').innerHTML = ''; $('#ryInChart').innerHTML = ''; $('#ryInCur').innerHTML = '';
    $('#ryInAcc').innerHTML = `<div class="empty"><b>Belum ada riwayat transaksi</b>Aktifkan "Baca juga Riwayat Transaksi" di Pengaturan, lalu Sinkron. Sinkron pertama membaca seluruh riwayat.</div>`;
    return;
  }
  if (!I.currencies.includes(RY_INCUR)) RY_INCUR = I.currencies[0];
  $('#ryInSub').textContent = `sejak ${I.first ? BULAN_FULL[+I.first.slice(5, 7) - 1] + ' ' + I.first.slice(0, 4) : '—'} · ${I.tx_accounts} akun · riwayat penuh ${I.full_accounts}/${I.tx_accounts} · IDR dan USD dihitung terpisah`;
  $('#ryInTiles').innerHTML = I.currencies.map(c => {
    const t = I.totals[c];
    return `<div class="inctile"><small>Pendapatan masuk · ${c}</small><b>${money(t.income, c)}</b><span>penarikan ${money(t.out, c)} · ${t.count} transaksi</span></div>`;
  }).join('');
  $('#ryInCur').innerHTML = I.currencies.length > 1 ? I.currencies.map(c => `<button class="${c === RY_INCUR ? 'on' : ''}" data-c="${c}">${c}</button>`).join('') : '';
  document.querySelectorAll('#ryInCur button').forEach(b => b.onclick = () => { RY_INCUR = b.dataset.c; renderIncome(); });
  const c = RY_INCUR, short = (v, axis) => axis ? axisMoney(v, c) : money(v, c);
  stackedBars($('#ryInChart'), I.months.map(monLabel), [{name: 'Pendapatan masuk', color: '#16a368', vals: I.series[c]}, ], short);
  const accs = I.accounts.filter(a => a.cur[c] && a.cur[c].income).slice(0, 8);
  const hi = Math.max(1e-9, ...accs.map(a => a.cur[c].income));
  $('#ryInAcc').innerHTML = accs.length ? `<div class="rows">` + accs.map((a, i) => `<div class="rowi">
      <span class="rank" style="background:${AVA[i % AVA.length]};color:#fff">${esc(a.name.trim().charAt(0).toUpperCase())}</span>
      <div class="t"><b>${esc(a.name)}</b><small>${Object.keys(a.cur).sort().map(k => money(a.cur[k].income, k)).join(' · ')}</small>
        <div class="bar"><i style="width:${Math.max(2, a.cur[c].income / hi * 100)}%;background:var(--green)"></i></div></div>
      <div class="v">${money(a.cur[c].income, c)}<small>total masuk</small></div></div>`).join('') + `</div>` : '';
}

/* ---------- halaman Analitik (asal streams per artis) */
let AN = null, AN_SHOW = 'read';
// Kelompok alasan dari catatan sinkron terakhir (lihat webui.region_reason).
const AN_REASON = {'butuh paket berbayar': 'Butuh paket SoundOn berbayar', 'tidak ada artis': 'Tab Artis kosong',
  '0 streams': 'Tidak ada Streams', 'gagal dibaca': 'Gagal dibaca', 'opsi mati': 'Opsi Asal Streams mati',
  'periode lain': 'Terbaca untuk periode lain', 'perlu login': 'Perlu login', 'sinkron gagal': 'Sinkron gagal',
  'belum sinkron': 'Belum pernah sinkron', 'lainnya': 'Belum terbaca'};
const pctCell = (v, warn, color) => v === null || v === undefined ? '<span class="num muted">—</span>' :
  `<div class="pct"><b style="color:${warn ? 'var(--red)' : 'var(--ink)'}">${String(Math.round(v * 10) / 10).replace('.', ',')}%</b><div class="hbar"><i style="width:${Math.min(100, v)}%;background:${warn ? 'var(--red)' : color}"></i></div></div>`;
function renderAnalitik() {
  if (!AN) return;
  const f1 = v => v === null || v === undefined ? null : String(Math.round(v * 10) / 10).replace('.', ',') + '%';
  $('#anKpis').innerHTML = [
    kpiCard({label: 'Akun sudah dibaca', icon: 'users', color: '#4f5fe6', soft: '#e8ebfd', value: `${AN.read} / ${AN.account_count}`, foot: AN.month_label}),
    kpiCard({label: 'Rata-rata Indonesia', icon: 'flag', color: '#e5484d', soft: '#fde8e9', value: f1(AN.avg_id), naText: 'Belum ada data', foot: `peringatan bila > ${AN.warn_id}%`}),
    kpiCard({label: 'Rata-rata Amerika Serikat', icon: 'globe', color: '#2f80ed', soft: '#e3eefd', value: f1(AN.avg_us), naText: 'Belum ada data', foot: `peringatan bila > ${AN.warn_us}%`}),
    kpiCard({label: 'Artis dengan peringatan', icon: 'alert', color: '#e39a1f', soft: '#fdf1dc', value: `${AN.warnings} / ${AN.artists}`, foot: 'artis terbaca'})
  ].join('');
  $('#anSub').textContent = `Persentase pendengar per negara untuk tiap artis · ${AN.month_label} · ${AN.distributor}`;
  $('#liveText').textContent = 'Asal Streams ' + AN.month_label;
  document.querySelectorAll('#anShow button').forEach(b => b.classList.toggle('on', b.dataset.s === AN_SHOW));
  const q = $('#anQ').value.trim().toLowerCase(), cat = $('#anCat').value, own = $('#anOwner').value, sort = $('#anSort').value;
  let rows = AN.rows.filter(r => (AN_SHOW === 'all' || (AN_SHOW === 'read' && r.read) || (AN_SHOW === 'unread' && !r.read) || (AN_SHOW === 'warn' && r.warn)) &&
    (!cat || r.category === cat) && (!own || (own === '__none' ? !r.owners.length : r.owners.includes(own))) &&
    (!q || r.name.toLowerCase().includes(q) || r.artists.some(a => a.artist.toLowerCase().includes(q))));
  const top = (r, k) => Math.max(-1, ...r.artists.map(a => a[k] ?? -1));
  const by = {id: (a, b) => top(b, 'id_pct') - top(a, 'id_pct'), us: (a, b) => top(b, 'us_pct') - top(a, 'us_pct'),
    warn: (a, b) => b.warn - a.warn || top(b, 'us_pct') - top(a, 'us_pct'), name: (a, b) => a.name.localeCompare(b.name, 'id')};
  rows.sort(by[sort] || by.id);
  $('#anTable').innerHTML = rows.length ? `<div class="tr h an-grid"><span>Artis</span><span class="num">Indonesia</span><span class="num">Amerika Serikat</span><span class="c-top">Negara teratas</span><span class="num">Status</span></div>` +
    rows.slice(0, 300).map((r, i) => `<div class="an-acc"><span class="avatar" style="width:34px;height:34px;border-radius:11px;font-size:14px;background:${AVA[i % AVA.length]}">${esc(r.name.trim().charAt(0).toUpperCase())}</span>
        <div style="flex:1;min-width:0"><b>${esc(r.name)}</b> <small>${esc(r.category)}${r.owners.length ? ' · ' + esc(r.owners.join(', ')) : ''}${r.streams !== null && r.streams !== undefined ? ' · ' + num(r.streams) + ' streams' : ''}</small></div>
        ${r.read ? (r.warn ? `<span class="chip down">${r.warn} peringatan</span>` : '<span class="chip up">Aman</span>') : '<span class="chip neutral">Belum dibaca</span>'}</div>` +
      (r.artists.length ? r.artists.map(a => `<div class="tr r an-grid">
        <div class="who" style="padding-left:46px"><div><b>${esc(a.artist)}</b><small>${a.updated ? 'dibaca ' + shortTime(a.updated) : ''}</small></div></div>
        ${pctCell(a.id_pct, a.warn.some(w => w.startsWith('ID')), '#e5484d')}
        ${pctCell(a.us_pct, a.warn.some(w => w.startsWith('AS')), '#2f80ed')}
        <span class="c-top muted" style="font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${a.top.map(t => esc(t.name) + ' ' + String(Math.round(t.pct)) + '%').join(' · ') || '—'}</span>
        <span class="num">${a.warn.length ? a.warn.map(w => `<span class="chip down">${esc(w)}</span>`).join(' ') : '<span class="chip up">Aman</span>'}</span></div>`).join('')
        : `<div class="tr r"><span class="muted" style="padding-left:46px;font-size:13px">${r.reason
            ? `<b style="color:var(--ink2);font-weight:600">${esc(AN_REASON[r.reason.group] || 'Belum terbaca')}</b> · ${esc(r.reason.text)}${r.reason.time ? ' · ' + esc(shortTime(r.reason.time)) : ''}`
            : 'Asal Streams belum dibaca untuk bulan ini — Sinkron dengan "Baca juga Asal Streams" aktif.'}</span></div>`)
    ).join('') : `<div class="empty"><b>Tidak ada akun yang cocok</b>Ubah filter atau kata pencarian.</div>`;
  const unread = AN.account_count - AN.read;
  $('#anWhy').innerHTML = unread && (AN.reasons || []).length
    ? `<b>${num(unread)} akun belum terbaca</b><span>${AN.reasons.map(x => `<span class="chip neutral">${num(x.count)} · ${esc(AN_REASON[x.group] || x.group)}</span>`).join(' ')}</span>
       <button class="btn ghost" id="anWhyGo">Lihat akunnya</button>` : '';
  $('#anWhy').style.display = $('#anWhy').innerHTML ? '' : 'none';
  const wg = $('#anWhyGo'); if (wg) wg.onclick = () => { AN_SHOW = 'unread'; renderAnalitik(); };
  $('#anNote').textContent = `Peringatan: Amerika Serikat > ${AN.warn_us}% atau Indonesia > ${AN.warn_id}% dari pendengar artis. Data dari tab Asal Streams SoundOn saat Sinkron.`;
}
async function loadAnalitik(quiet) {
  if (!quiet) $('#anTable').innerHTML = '<div style="padding:14px"><div class="skel" style="height:220px"></div></div>';
  AN = await api('/api/analytics?month=' + encodeURIComponent($('#month').value || ''));
  setDist(AN.distributor);
  const cv = $('#anCat').value, ov = $('#anOwner').value;
  $('#anCat').innerHTML = `<option value="">Semua</option>` + AN.categories.map(c => `<option ${c === cv ? 'selected' : ''}>${esc(c)}</option>`).join('');
  $('#anOwnerCtl').style.display = AN.owners.length ? '' : 'none';
  $('#anOwner').innerHTML = `<option value="">Semua</option>` + AN.owners.map(o => `<option ${o === ov ? 'selected' : ''}>${esc(o)}</option>`).join('') + `<option value="__none" ${ov === '__none' ? 'selected' : ''}>Belum ditentukan</option>`;
  renderAnalitik();
}

/* ---------- halaman Pemilik */
let OW = null;
function renderPemilik() {
  if (!OW) return;
  const q = $('#owQ').value.trim().toLowerCase();
  const named = OW.groups.filter(g => !g.none), none = OW.groups.find(g => g.none);
  $('#owSub').textContent = `${named.length} pemilik · ${OW.distributor} · Streams ${OW.month_label}`;
  $('#liveText').textContent = 'Pemilik · ' + OW.month_label;
  $('#owKpis').innerHTML = [
    kpiCard({label: 'Pemilik', icon: 'owner', color: '#4f5fe6', soft: '#e8ebfd', value: String(named.length), foot: 'terdaftar'}),
    kpiCard({label: 'Artis bertuan', icon: 'music', color: '#16a368', soft: '#e1f5ec', value: String(named.reduce((s, g) => s + g.artists.length, 0)), foot: 'sudah punya pemilik'}),
    kpiCard({label: 'Belum ditentukan', icon: 'alert', color: '#e39a1f', soft: '#fdf1dc', value: String(OW.available.length), foot: 'artis tanpa pemilik'}),
    kpiCard({label: 'Streams ' + OW.month_label, icon: 'headphones', color: '#2f80ed', soft: '#e3eefd', value: num(named.reduce((s, g) => s + g.streams, 0)), foot: 'akun milik pemilik'})
  ].join('');
  const match = g => !q || g.owner.toLowerCase().includes(q) || g.artists.some(a => a.name.toLowerCase().includes(q) || a.account.toLowerCase().includes(q)) || g.accounts.some(a => a.name.toLowerCase().includes(q));
  const list = OW.groups.filter(match);
  $('#owGrid').innerHTML = list.length ? list.map((g, i) => `<div class="card og" data-o="${esc(g.owner)}">
      <div class="top"><span class="avatar" style="background:${g.none ? '#9298b5' : AVA[i % AVA.length]}">${g.none ? '?' : esc(g.owner.trim().charAt(0).toUpperCase())}</span>
        <div class="nm"><b>${esc(g.owner)}</b><small>${g.accounts.length} akun · ${g.artists.length} artis</small></div>
        ${g.none ? '' : `<button class="iconbtn" data-act="ren" title="Ganti nama">${ic('pencil', 15, 2)}</button><button class="iconbtn del" data-act="del" title="Hapus pemilik">${ic('trash', 15, 2)}</button>`}</div>
      <div class="mets"><div><small>Streams</small><b>${num(g.streams)}</b></div><div class="ml"><small>Saldo</small>${moneyLines(g.balance)}</div>
        <div class="ml"><small>Royalti artis</small>${moneyLines(g.royalty)}</div></div>
      <div class="list">${g.artists.length ? g.artists.map(a => `<div class="li open" data-acc="${esc(a.account_id)}" title="Buka akun ${esc(a.account)}">${ic('music', 14, 2)}<span>${esc(a.name)} <small>· ${esc(a.account)}</small></span>
          ${owAmt(g.accounts.find(x => String(x.id) === String(a.account_id)), a.royalty ? 'royalti ' + money(a.royalty, a.royalty_cur) : '')}<span class="go" style="flex:none">${ic('external', 14, 2)}</span>
          ${g.none ? '' : `<button class="iconbtn del" data-un="${a.account_id}|${a.artist_id}" title="Lepas dari pemilik">${ic('x', 13, 2)}</button>`}</div>`).join('')
        : g.accounts.map(a => `<div class="li open" data-acc="${esc(a.id)}" title="Buka akun ${esc(a.name)}">${ic('users', 14, 2)}<span>${esc(a.name)}</span>${owAmt(a, a.streams !== null && a.streams !== undefined ? num(a.streams) + ' streams' : '')}<span class="go" style="flex:none">${ic('external', 14, 2)}</span></div>`).join('')}</div>
    </div>`).join('') : `<div class="card empty" style="grid-column:1/-1;padding:40px"><b>${OW.groups.length ? 'Tidak ada yang cocok' : 'Belum ada pemilik'}</b>${OW.groups.length ? 'Ubah kata pencarian.' : 'Klik "Tambah pemilik", lalu "Atur artis".'}</div>`;
  // Angka saldo yang sangat panjang: kecilkan hurufnya sampai muat, jangan dipotong.
  document.querySelectorAll('#owGrid .mets .ml b').forEach(b => {
    let f = 12.5;
    while (b.scrollWidth > b.clientWidth + 1 && f > 9.5) { f -= .5; b.style.fontSize = f + 'px'; }
  });
  document.querySelectorAll('#owGrid [data-bal]').forEach(b => b.onclick = e => {
    e.stopPropagation();
    const g = OW.groups.find(x => x.owner === b.closest('.og').dataset.o);
    const acc = g && g.accounts.find(x => String(x.id) === b.dataset.bal);
    if (acc) openBalanceModal(acc, loadPemilik);
  });
  document.querySelectorAll('#owGrid .li.open').forEach(li => li.onclick = e => {
    if (e.target.closest('[data-un],[data-bal]')) return;
    openAccountById(li.dataset.acc);
  });
  document.querySelectorAll('#owGrid [data-act]').forEach(b => b.onclick = () => {
    const o = b.closest('.og').dataset.o;
    if (b.dataset.act === 'ren') return textModal('Ganti nama pemilik', 'Nama baru', o, v => ({action: 'owner_rename', old: o, name: v}), loadPemilik);
    confirmModal(`Hapus pemilik "${o}"?`, 'Artis miliknya akan menjadi "Belum ditentukan". Akun dan datanya tidak dihapus.', 'Hapus',
      () => ({action: 'owner_remove', name: o}), loadPemilik);
  });
  document.querySelectorAll('#owGrid [data-un]').forEach(b => b.onclick = e => {
    const [acc, art] = b.dataset.un.split('|');
    doAction({action: 'artist_unassign', account_id: +acc, artist_id: +art}, null).then(() => loadPemilik(true)).catch(() => {});
  });
}
function openAssignModal() {
  if (!OW) return;
  if (!OW.available.length) return toast('Semua artis sudah punya pemilik.');
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('owner', 18, 2)}</span><div><h3>Atur artis ke pemilik</h3><small>${OW.available.length} artis belum punya pemilik</small></div></div>
    <div class="form">
      <label class="fld">Pemilik<select id="asOwner">${OW.owner_names.map(o => `<option>${esc(o)}</option>`).join('')}<option value="__new">+ Pemilik baru…</option></select></label>
      <label class="fld" id="asNewF" style="display:${OW.owner_names.length ? 'none' : ''}">Nama pemilik baru<input id="asNew" maxlength="60" autocomplete="off"></label>
      <label class="search" style="flex:none;max-width:none"><span>${searchIcon()}</span><input id="asQ" placeholder="Cari artis atau akun…" autocomplete="off"></label>
      <div class="checklist" id="asList">${OW.available.map((a, i) => `<label data-k="${esc((a.name + ' ' + a.account).toLowerCase())}"><input type="checkbox" data-i="${i}">${esc(a.name)}<small>${esc(a.account)}${a.from_account ? ' · dari nama akun' : ''}</small></label>`).join('')}</div>
      <div class="ferr" id="asErr"></div>
    </div>
    <div class="mact"><span class="muted" id="asCount" style="margin-right:auto;font-size:13px">0 dipilih</span><button class="btn" id="asCancel">Batal</button><button class="btn primary" id="asOk">${ic('check', 16, 2)}Simpan</button></div>`);
  if (!OW.owner_names.length) $('#asOwner').value = '__new';
  $('#asOwner').onchange = () => { $('#asNewF').style.display = $('#asOwner').value === '__new' ? '' : 'none'; };
  $('#asQ').oninput = () => { const q = $('#asQ').value.trim().toLowerCase(); document.querySelectorAll('#asList label').forEach(l => l.style.display = !q || l.dataset.k.includes(q) ? '' : 'none'); };
  $('#asList').onchange = () => { $('#asCount').textContent = document.querySelectorAll('#asList input:checked').length + ' dipilih'; };
  $('#asCancel').onclick = closeModal;
  $('#asOk').onclick = async e => {
    const owner = $('#asOwner').value === '__new' ? $('#asNew').value.trim() : $('#asOwner').value;
    const picks = [...document.querySelectorAll('#asList input:checked')].map(c => OW.available[+c.dataset.i]).map(a => ({account_id: a.account_id, artist_id: a.artist_id}));
    if (!owner) return $('#asErr').textContent = 'Isi nama pemilik.';
    if (!picks.length) return $('#asErr').textContent = 'Centang minimal satu artis.';
    try { await doAction({action: 'owner_assign', owner, artists: picks}, e.currentTarget, 'Menyimpan…'); closeModal(); loadPemilik(true); }
    catch (err) { $('#asErr').textContent = err.message; }
  };
}
async function loadPemilik(quiet) {
  if (!quiet) $('#owGrid').innerHTML = Array(3).fill('<div class="card og"><div class="skel" style="height:200px"></div></div>').join('');
  OW = await api('/api/owners?month=' + encodeURIComponent($('#month').value || ''));
  setDist(OW.distributor);
  renderPemilik();
}

/* ---------- halaman Negara & kategori */
let NG = null;
function renderNegara() {
  if (!NG) return;
  const used = NG.categories.filter(c => c.accounts);
  $('#ngSub').textContent = `${used.length} kategori dipakai · ${NG.distributor} · Streams ${NG.month_label}`;
  $('#liveText').textContent = 'Negara · ' + NG.month_label;
  const top = NG.listeners[0];
  $('#ngKpis').innerHTML = [
    kpiCard({label: 'Kategori dipakai', icon: 'flag', color: '#4f5fe6', soft: '#e8ebfd', value: `${used.length} / ${NG.categories.length}`, foot: 'kategori negara akun'}),
    kpiCard({label: 'Akun', icon: 'users', color: '#16a368', soft: '#e1f5ec', value: String(NG.categories.reduce((s, c) => s + c.accounts, 0)), foot: 'semua kategori'}),
    kpiCard({label: 'Negara pendengar', icon: 'globe', color: '#2f80ed', soft: '#e3eefd', value: NG.listeners.length ? String(NG.listeners.length) : null, naText: 'Belum ada data', foot: 'dari Asal Streams'}),
    kpiCard({label: 'Pendengar terbanyak', icon: 'headphones', color: '#e39a1f', soft: '#fdf1dc', value: top ? top.name : null, naText: '—', foot: top ? '± ' + num(top.streams) + ' streams' : ''})
  ].join('');
  const hi = Math.max(1, ...NG.categories.map(c => c.streams));
  $('#ngTable').innerHTML = `<div class="tr h cat-grid"><span>Kategori</span><span class="num">Akun</span><span class="num">Streams</span><span class="num c-hp2">HP</span><span class="num">Saldo</span><span></span></div>` +
    NG.categories.map((c, i) => `<div class="tr r click cat-grid" data-c="${esc(c.name)}">
      <div class="who"><span class="av" style="background:${c.accounts ? AVA[i % AVA.length] : '#c3c7dc'}">${ic('flag', 16, 2)}</span><div><b>${esc(c.name)}</b><small>${c.default ? 'bawaan' : 'buatan Anda'}${c.accounts ? ' · ' + c.synced + ' tersinkron' : ' · belum dipakai'}</small></div></div>
      <span class="num"><b>${c.accounts}</b></span>
      <div class="num"><b>${num(c.streams)}</b><div class="mbar"><i style="width:${Math.max(2, c.streams / hi * 100)}%;background:var(--accent)"></i></div></div>
      <span class="num c-hp2">${num(c.phones)}</span>
      <span class="num" style="white-space:normal;font-size:12.5px">${moneyMap(c.balance) || '<span class="muted">—</span>'}</span>
      <span class="num">${c.name === 'Belum dikategorikan' ? '' : `<button class="iconbtn" data-act="ren" title="Ganti nama">${ic('pencil', 15, 2)}</button>`}${c.default || c.accounts ? '' : `<button class="iconbtn del" data-act="del" title="Hapus">${ic('trash', 15, 2)}</button>`}</span></div>`).join('');
  document.querySelectorAll('#ngTable .tr.r').forEach(row => row.onclick = e => {
    const c = row.dataset.c, btn = e.target.closest('[data-act]');
    if (btn && btn.dataset.act === 'ren') return textModal('Ganti nama kategori', 'Nama baru', c, v => ({action: 'category_rename', old: c, name: v}), loadNegara);
    if (btn && btn.dataset.act === 'del') return confirmModal(`Hapus kategori "${c}"?`, 'Kategori ini tidak dipakai akun mana pun.', 'Hapus', () => ({action: 'category_delete', name: c}), loadNegara);
    const cat = NG.categories.find(x => x.name === c);
    openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('flag', 18, 2)}</span><div><h3>${esc(c)}</h3><small>${cat.accounts} akun · ${num(cat.streams)} streams ${NG.month_label}</small></div></div>
      <div class="rows" style="max-height:60vh;overflow:auto">${cat.members.length ? cat.members.map((a, i) => `<div class="rowi"><span class="rank">${i + 1}</span><div class="t"><b>${esc(a.name)}</b><small>#${esc(a.id)}</small></div><div class="v">${a.streams !== null && a.streams !== undefined ? num(a.streams) : '—'}<small>streams</small></div></div>`).join('') : '<div class="empty">Belum ada akun di kategori ini.</div>'}</div>`);
  });
  const lt = NG.listen_total || 1, lhi = Math.max(1, ...NG.listeners.map(r => r.streams));
  $('#ngListen').innerHTML = NG.listeners.length ? NG.listeners.slice(0, 20).map((r, i) => `<div class="rowi"><span class="rank">${i + 1}</span>
      <div class="t"><b>${esc(r.name)}</b><small>${(r.streams / lt * 100).toFixed(1).replace('.', ',')}% dari pendengar${r.revenue ? ' · ≈ ' + money(r.revenue, 'IDR') : ''}</small>
        <div class="bar"><i style="width:${Math.max(2, r.streams / lhi * 100)}%;background:${PALETTE[i % PALETTE.length]}"></i></div></div>
      <div class="v">${num(r.streams)}<small>streams</small></div></div>`).join('')
    : `<div class="empty"><b>Belum ada data negara pendengar</b>Sinkron dengan "Baca juga Asal Streams" aktif untuk bulan ini.</div>`;
}
async function loadNegara(quiet) {
  if (!quiet) $('#ngTable').innerHTML = '<div style="padding:14px"><div class="skel" style="height:200px"></div></div>';
  NG = await api('/api/countries?month=' + encodeURIComponent($('#month').value || ''));
  setDist(NG.distributor);
  renderNegara();
}

/* ---------- halaman Inventaris HP */
let IV = null;
const IV_KEYS = [['tersedia', 'Tersedia', 'siap dipakai', '#16a368'], ['service', 'Service', 'sedang diperbaiki', '#2f80ed'],
                 ['rusak', 'Rusak', 'tidak bisa dipakai', '#e5484d'], ['tidak_terpakai', 'Tidak terpakai', 'disimpan', '#9298b5']];
function renderInventaris() {
  if (!IV) return;
  const v = IV.inventory;
  $('#ivSub').textContent = `${num(IV.total)} HP · ${IV.used} dipakai di ${IV.with_phone} dari ${IV.account_count} akun (semua distributor)`;
  $('#liveText').textContent = 'Inventaris HP';
  $('#ivKpis').innerHTML = [
    kpiCard({label: 'Total HP', icon: 'phone', color: '#4f5fe6', soft: '#e8ebfd', value: num(IV.total), foot: 'semua status'}),
    kpiCard({label: 'Dipakai akun', icon: 'users', color: '#7c5ce6', soft: '#efe9fd', value: num(IV.used), foot: `di ${IV.with_phone} akun`}),
    kpiCard({label: 'Tersedia', icon: 'check', color: '#16a368', soft: '#e1f5ec', value: num(v.tersedia), foot: 'siap dipakai'}),
    kpiCard({label: 'Service & rusak', icon: 'alert', color: '#e5484d', soft: '#fde8e9', value: num(v.service + v.rusak), foot: `${v.service} service · ${v.rusak} rusak`})
  ].join('');
  if (!$('#ivForm').dataset.ready || !document.activeElement || !$('#ivForm').contains(document.activeElement)) {
    $('#ivForm').innerHTML = IV_KEYS.map(([k, t, h, c]) => `<div class="invbox"><b><span class="dot2" style="background:${c}"></span>${t}</b><small>${h}</small>
      <div class="stepper"><button data-k="${k}" data-d="-1">−</button><input id="iv_${k}" inputmode="numeric" value="${v[k]}"><button data-k="${k}" data-d="1">+</button></div></div>`).join('');
    $('#ivForm').dataset.ready = 1;
    $('#ivNote').value = IV.note;
    document.querySelectorAll('#ivForm .stepper button').forEach(b => b.onclick = () => {
      const inp = $('#iv_' + b.dataset.k), n = parseInt(inp.value, 10) || 0; inp.value = Math.max(0, n + +b.dataset.d);
    });
  }
  const parts = [['Dipakai akun', IV.used, '#7c5ce6'], ...IV_KEYS.map(([k, t, h, c]) => [t, v[k], c])];
  const tot = Math.max(1, parts.reduce((s, p) => s + p[1], 0));
  $('#ivTotal').innerHTML = `${num(IV.total)} <span style="font-size:13px;color:var(--muted);font-weight:600">HP</span>`;
  $('#ivBar').innerHTML = parts.filter(p => p[1]).map(p => `<i style="width:${p[1] / tot * 100}%;background:${p[2]}" title="${esc(p[0])}: ${p[1]}"></i>`).join('');
  $('#ivLegend').innerHTML = parts.map(p => `<span><i style="background:${p[2]}"></i>${esc(p[0])} <b>${num(p[1])}</b> <span class="muted">${Math.round(p[1] / tot * 100)}%</span></span>`).join('');
  const q = $('#ivQ').value.trim().toLowerCase();
  $('#ivTable').innerHTML = `<div class="tr h inv-grid"><span>Akun</span><span class="num">Distributor</span><span class="num">HP</span><span class="num">Artis</span><span class="num">Lagu</span></div>` +
    IV.groups.map(g => {
      const ms = g.accounts.filter(a => !q || a.name.toLowerCase().includes(q) || String(a.id).includes(q));
      if (!ms.length) return '';
      return `<div class="an-acc"><b>${esc(g.category)}</b><small>${g.accounts.length} akun</small><span class="spacer"></span><span class="chip neutral">${num(g.phones)} HP</span></div>` +
        ms.map((a, i) => `<div class="tr r click inv-grid" data-id="${esc(a.id)}">
          <div class="who"><span class="av" style="background:${AVA[i % AVA.length]};width:32px;height:32px;font-size:13px">${esc(a.name.trim().charAt(0).toUpperCase())}</span><div><b>${esc(a.name)}</b><small>#${esc(a.id)}${a.note ? ' · ' + esc(a.note) : ''}</small></div></div>
          <span class="num muted" style="font-size:12.5px">${esc(a.distributor)}</span>
          <span class="num"><b style="color:${a.phones ? 'var(--ink)' : 'var(--muted)'}">${a.phones}</b></span>
          <span class="num">${a.artists}</span><span class="num">${a.songs}</span></div>`).join('');
    }).join('');
  document.querySelectorAll('#ivTable .tr.r').forEach(r => r.onclick = () => openEditModal(r.dataset.id));
}
async function saveInventaris(e) {
  const body = {action: 'inventory_save', catatan: $('#ivNote').value};
  for (const [k, t] of IV_KEYS) {
    const n = Number(($('#iv_' + k).value || '0').trim());
    if (!Number.isInteger(n) || n < 0 || n > 1000000) { toast(`${t}: isi bilangan bulat 0 sampai 1.000.000.`); return; }
    body[k] = n;
  }
  try { await doAction(body, e.currentTarget, 'Menyimpan…'); $('#ivForm').dataset.ready = ''; loadInventaris(true); } catch (err) {}
}
async function loadInventaris(quiet) {
  if (!quiet) $('#ivTable').innerHTML = '<div style="padding:14px"><div class="skel" style="height:200px"></div></div>';
  IV = await api('/api/inventory');
  renderInventaris();
}

/* ---------- halaman Distributor */
let DS = null;
function renderDistributor() {
  if (!DS) return;
  setDist(DS.active);
  $('#dsSub').textContent = `${DS.rows.length} distributor · ${DS.used} dipakai · aktif: ${DS.active}`;
  $('#liveText').textContent = 'Distributor aktif: ' + DS.active;
  const act = DS.rows.find(r => r.active) || {};
  $('#dsKpis').innerHTML = [
    kpiCard({label: 'Distributor aktif', icon: 'layers', color: '#4f5fe6', soft: '#e8ebfd', value: DS.active, foot: act.auto ? 'sinkron otomatis' : 'pencatatan manual'}),
    kpiCard({label: 'Dipakai', icon: 'check', color: '#16a368', soft: '#e1f5ec', value: `${DS.used} / ${DS.rows.length}`, foot: 'punya akun'}),
    kpiCard({label: 'Akun', icon: 'users', color: '#2f80ed', soft: '#e3eefd', value: num(DS.rows.reduce((s, r) => s + r.accounts, 0)), foot: 'semua distributor'}),
    kpiCard({label: 'HP dipakai', icon: 'phone', color: '#7c5ce6', soft: '#efe9fd', value: num(DS.rows.reduce((s, r) => s + r.phones, 0)), foot: 'semua distributor'})
  ].join('');
  $('#dsTable').innerHTML = `<div class="tr h dist-grid"><span>Distributor</span><span class="num">Akun</span><span class="num c-hp3">HP</span><span>Alamat situs</span><span></span></div>` +
    DS.rows.map((r, i) => `<div class="tr r dist-grid" data-n="${esc(r.name)}">
      <div class="who"><span class="av" style="background:${r.accounts ? AVA[i % AVA.length] : '#c3c7dc'}">${esc(r.name.charAt(0).toUpperCase())}</span><div><b>${esc(r.name)}</b>
        <small>${r.active ? '<span class="tagx">Aktif</span> ' : ''}${r.auto ? '<span class="tagx green">Sinkron otomatis</span>' : '<span class="tagx gray">Manual</span>'}${r.custom ? ' · buatan Anda' : ''}</small></div></div>
      <span class="num"><b style="color:${r.accounts ? 'var(--ink)' : 'var(--muted)'}">${r.accounts}</b></span>
      <span class="num c-hp3">${r.phones}</span>
      <span class="muted" style="font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis" title="${esc(r.url)}">${esc(r.url) || '—'}</span>
      <span class="num"><button class="iconbtn" data-act="url" title="Ubah alamat">${ic('pencil', 15, 2)}</button>
        ${r.active ? '' : `<button class="btn" data-act="use" style="height:32px;padding:0 12px">Jadikan aktif</button>`}</span></div>`).join('');
  document.querySelectorAll('#dsTable [data-act]').forEach(b => b.onclick = e => {
    const n = b.closest('.tr').dataset.n, r = DS.rows.find(x => x.name === n);
    if (b.dataset.act === 'url') return textModal('Alamat situs ' + n, 'Alamat login (boleh kosong)', r.url, v => ({action: 'distributor_url', name: n, url: v}), loadDistributor, true);
    doAction({action: 'distributor_switch', name: n}, b, 'Mengganti…').then(() => { STAMP = null; loadDistributor(true); refreshMeta(); }).catch(() => {});
  });
}
async function loadDistributor(quiet) {
  if (!quiet) $('#dsTable').innerHTML = '<div style="padding:14px"><div class="skel" style="height:200px"></div></div>';
  DS = await api('/api/distributors');
  renderDistributor();
}
async function refreshMeta() {
  try { const m = await api('/api/meta'); setSide(m.account_count, m.synced_count); } catch (e) {}
}
function openDistAdd() {
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('layers', 18, 2)}</span><div><h3>Tambah distributor</h3><small>untuk proyek berikutnya · bisa dipakai untuk mencatat akun</small></div></div>
    <div class="form"><label class="fld">Nama distributor<input id="daName" maxlength="60" autocomplete="off"></label>
      <label class="fld">Alamat login (boleh kosong)<input id="daUrl" maxlength="300" placeholder="https://…" autocomplete="off"></label><div class="ferr" id="daErr"></div></div>
    <div class="mact"><button class="btn" id="daCancel">Batal</button><button class="btn primary" id="daOk">${ic('plus', 16, 2)}Tambah</button></div>`);
  $('#daName').focus();
  $('#daCancel').onclick = closeModal;
  $('#daOk').onclick = async e => {
    const name = $('#daName').value.trim();
    if (!name) return $('#daErr').textContent = 'Isi nama distributor.';
    try { await doAction({action: 'distributor_add', name, url: $('#daUrl').value.trim()}, e.currentTarget, 'Menambah…'); closeModal(); loadDistributor(true); }
    catch (err) { $('#daErr').textContent = err.message; }
  };
}

/* ---------- modal umum: isi teks & konfirmasi */
function textModal(title, label, value, mk, reload, allowEmpty) {
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('pencil', 18, 2)}</span><div><h3>${esc(title)}</h3></div></div>
    <div class="form"><label class="fld">${esc(label)}<input id="tmIn" maxlength="300" value="${esc(value || '')}" autocomplete="off"></label><div class="ferr" id="tmErr"></div></div>
    <div class="mact"><button class="btn" id="tmCancel">Batal</button><button class="btn primary" id="tmOk">${ic('check', 16, 2)}Simpan</button></div>`);
  const inp = $('#tmIn'); inp.focus(); inp.select();
  $('#tmCancel').onclick = closeModal;
  const ok = async e => {
    const v = inp.value.trim();
    if (!v && !allowEmpty) return $('#tmErr').textContent = 'Wajib diisi.';
    try { await doAction(mk(v), $('#tmOk'), 'Menyimpan…'); closeModal(); reload(true); } catch (err) { $('#tmErr').textContent = err.message; }
  };
  $('#tmOk').onclick = ok; inp.onkeydown = e => { if (e.key === 'Enter') ok(); };
}
function confirmModal(title, text, okLabel, mk, reload) {
  openModal(`<div class="mh"><span class="badge" style="background:var(--red-soft);color:var(--red)">${ic('trash', 18, 2)}</span><div><h3>${esc(title)}</h3><small>${esc(text)}</small></div></div>
    <div class="ferr" id="cmErr"></div>
    <div class="mact"><button class="btn" id="cmCancel">Batal</button><button class="btn primary danger" id="cmOk" style="background:var(--red)">${esc(okLabel)}</button></div>`);
  $('#cmCancel').onclick = closeModal;
  $('#cmOk').onclick = async e => {
    try { await doAction(mk(), e.currentTarget, 'Memproses…'); closeModal(); reload(true); } catch (err) { $('#cmErr').textContent = err.message; }
  };
}
function initManage() {
  $('#owAdd').innerHTML = ic('plus', 16, 2) + 'Tambah pemilik';
  $('#owAssign').innerHTML = ic('owner', 16, 2) + 'Atur artis';
  $('#owAdd').onclick = () => textModal('Tambah pemilik', 'Nama pemilik', '', v => ({action: 'owner_add', name: v}), loadPemilik);
  $('#owAssign').onclick = openAssignModal;
  $('#ngAdd').innerHTML = ic('plus', 16, 2) + 'Tambah kategori';
  $('#ngAdd').onclick = () => textModal('Tambah kategori negara', 'Nama kategori (mis. Malaysia)', '', v => ({action: 'category_add', name: v}), loadNegara);
  $('#ivSave').innerHTML = ic('check', 16, 2) + 'Simpan inventaris';
  $('#ivSave').onclick = saveInventaris;
  $('#dsAdd').innerHTML = ic('plus', 16, 2) + 'Tambah distributor';
  $('#dsAdd').onclick = openDistAdd;
  let t;
  $('#anQ').oninput = () => { clearTimeout(t); t = setTimeout(renderAnalitik, 120); };
  ['#anCat', '#anOwner', '#anSort'].forEach(x => $(x).onchange = renderAnalitik);
  document.querySelectorAll('#anShow button').forEach(b => b.onclick = () => { AN_SHOW = b.dataset.s; renderAnalitik(); });
  $('#owQ').oninput = () => { clearTimeout(t); t = setTimeout(renderPemilik, 120); };
  $('#ivQ').oninput = () => { clearTimeout(t); t = setTimeout(renderInventaris, 120); };
}

/* ---------- Studio unggah (4.42.0) */
let UP = null, UP_SHOW = 'all', UP_OPEN = '', UP_SIG = '', UP_LOGSEQ = -1;
const UP_KIND = {wait: ['Menunggu', 'clock'], busy: ['Memproses', 'sync'], review: ['Siap ditinjau', 'check'],
                 sent: ['Terkirim', 'send'], attention: ['Perlu tindakan', 'alert'], other: ['Lainnya', 'disc']};
const UP_SRC = {folder: ['folder', 'dari folder pantau'], cepat: ['zap', 'dari tombol Unggah akun']};
const UP_OPTS = {
  instrumental: ['Yes', 'No'], previously_released: ['No, I want to distribute a new release', 'Yes, I want to move my music from another distributor to SoundOn'],
  time_mode: ['Local release', 'Global release'], ownership: ['100%', '0%', 'Other'], publisher: ['Yes', 'No'], pro: ['Yes', 'No'],
  cml: ['On', 'Off'], capcut: ['On', 'Off'], cover_mode: ['Otomatis', 'File', 'AI SoundOn (premium)'],
  cover_style: ['3D Animation', 'Illustration Art', '2D Animation', 'Masterpiece Art', 'Photographic Style', 'Cinematic Style', 'Silhouette Art', 'Pixel Art'],
  explicit: ['Explicit', 'Non-Explicit', 'Clean'], clip_mode: ['SoundOn selected segment', 'Manual']
};
function upColor(id) {
  const s = String(id ?? ''); let h = 0; for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return AVA[h % AVA.length];
}
function upStatus(j) {
  const [t, i] = UP_KIND[j.kind] || UP_KIND.other;
  const label = j.kind === 'other' || j.kind === 'attention' || j.kind === 'review' ? j.status : t;
  return `<span class="st ${j.kind}">${j.kind === 'busy' ? `<span class="spin">${ic(i, 13, 2.2)}</span>` : ic(i, 13, 2.2)}${esc(label)}</span>`;
}
function upFilter(j) {
  if (UP_SHOW === 'wait') return j.kind === 'wait' || j.kind === 'busy';
  if (UP_SHOW === 'attention') return j.kind === 'attention';
  if (UP_SHOW === 'done') return j.kind === 'review' || j.kind === 'sent';
  return true;
}
function renderUpload() {
  if (!UP) return;
  const s = UP.stats || {}, live = UP.connected !== false;
  $('#liveText').textContent = 'Studio unggah';
  $('#upSub').textContent = !live ? 'Aplikasi utama tidak terhubung'
    : (UP.autosubmit ? 'Bot mengisi formulir SoundOn lalu menekan Submit otomatis' : 'Bot mengisi formulir SoundOn sampai Review · Submit tidak ditekan');
  // kartu status sekarang
  const now = $('#upNow');
  const cur = UP.jobs.find(j => j.id === UP.current);
  const waiting = s.wait || 0;
  if (UP.busy) {
    const last = (UP.log || []).slice(-1)[0];
    now.className = 'card upnow busy';
    now.innerHTML = `<span class="unic">${ic('upload', 22, 2)}</span>
      <div class="unt"><b>Mengunggah ${cur ? '“' + esc(cur.title) + '”' : 'lagu'}</b><small>${cur ? esc(cur.account) + ' · ' : ''}${last ? esc(last.text) : 'menyiapkan Chrome akun…'}</small></div>
      <span class="wave"><i></i><i></i><i></i><i></i><i></i></span>
      <button class="btn ghost" id="upStop">${ic('stop', 14, 2)}Hentikan</button>`;
  } else if (UP.paused) {
    now.className = 'card upnow paused';
    now.innerHTML = `<span class="unic">${ic('pause', 22, 2)}</span>
      <div class="unt"><b>Antrean otomatis dijeda</b><small>${waiting} lagu menunggu · tekan Mulai unggah untuk melanjutkan</small></div>
      <button class="btn primary" id="upGo">${ic('play', 15, 2)}Mulai unggah</button>`;
  } else {
    now.className = 'card upnow';
    now.innerHTML = `<span class="unic">${ic('upload', 22, 2)}</span>
      <div class="unt"><b>${waiting ? waiting + ' lagu siap diunggah' : 'Belum ada lagu yang menunggu'}</b><small>${UP.watch ? 'Folder pantau aktif · lagu baru di folder masuk antrean sendiri' : 'Tambah lagu, lalu Mulai unggah · Chrome akun dibuka otomatis'}</small></div>
      ${waiting ? `<button class="btn primary" id="upGo">${ic('play', 15, 2)}Mulai unggah</button>` : `<button class="btn primary" id="upGo2">${ic('plus', 15, 2)}Tambah lagu</button>`}`;
  }
  const go = $('#upGo'); if (go) go.onclick = e => upAct({action: 'upload_start'}, e.currentTarget, 'Membuka Chrome…');
  const go2 = $('#upGo2'); if (go2) go2.onclick = () => openUploadEditor();
  const stp = $('#upStop'); if (stp) stp.onclick = e => upAct({action: 'upload_stop'}, e.currentTarget, 'Menghentikan…');
  $('#upKpis').innerHTML = [
    kpiCard({label: 'Total antrean', icon: 'music', color: '#4f5fe6', soft: '#e8ebfd', value: num(s.total || 0), foot: 'semua lagu di Studio'}),
    kpiCard({label: 'Menunggu', icon: 'clock', color: '#2563c9', soft: '#e9f1fe', value: num(s.wait || 0), foot: UP.busy ? '1 sedang diproses' : 'siap diunggah'}),
    kpiCard({label: 'Review & terkirim', icon: 'check', color: '#16a368', soft: '#e1f5ec', value: num(s.review || 0), foot: (s.sent || 0) + ' sudah di-Submit'}),
    kpiCard({label: 'Perlu tindakan', icon: 'alert', color: '#d48a0b', soft: '#fdf1dc', value: num(s.attention || 0), foot: s.attention ? 'buka lagu untuk melihat sebabnya' : 'semua lancar'})
  ].join('');
  renderUpList(); renderUpSets(); renderUpLog();
}
function renderUpList() {
  const q = $('#upQ').value.trim().toLowerCase();
  const jobs = UP.jobs.filter(j => upFilter(j) && (!q || [j.title, j.artist, j.account, j.version].some(x => String(x || '').toLowerCase().includes(q))));
  document.querySelectorAll('#upShow button').forEach(b => b.classList.toggle('on', b.dataset.s === UP_SHOW));
  if (!UP.jobs.length) {
    $('#upList').innerHTML = `<div class="empty"><span class="badge" style="background:var(--accent-soft);color:var(--accent);width:52px;height:52px;border-radius:16px;margin:0 auto 12px">${ic('music', 24, 2)}</span>
      <b>Antrean masih kosong</b><p>Klik <b>Tambah lagu</b>, atau taruh lagu di folder pantau.</p></div>`;
    return;
  }
  if (!jobs.length) { $('#upList').innerHTML = `<div class="empty"><p>Tidak ada lagu yang cocok.</p></div>`; return; }
  $('#upList').innerHTML = jobs.map(j => {
    const src = UP_SRC[j.source], open = UP_OPEN === j.id, isCur = UP.busy && j.id === UP.current;
    const canStart = !UP.busy && !j.submit_clicked && j.kind !== 'sent';
    return `<div class="uq ${isCur ? 'cur' : ''}" data-id="${esc(j.id)}">
      <span class="art" style="background:linear-gradient(140deg,${upColor(j.account_id)},${upColor(j.account_id + 'x')})">${ic('music', 20, 2)}${src ? `<span class="src" title="${esc(src[1])}">${ic(src[0], 11, 2.2)}</span>` : ''}</span>
      <div class="tt click"><b>${esc(j.title)}${j.version ? ` <span class="muted" style="font-weight:500">(${esc(j.version)})</span>` : ''}</b>
        <small>${esc(j.artist)} · ${esc(j.account)}${j.release_date ? ' · rilis ' + esc(tglPanjang(j.release_date) || j.release_date) : ''}</small></div>
      <span class="stc">${upStatus(j)}</span>
      <div class="ua">
        ${canStart ? `<button class="iconbtn play" data-a="start" title="${j.kind === 'wait' ? 'Mulai unggah lagu ini' : 'Ulangi lagu ini'}">${ic('play', 15, 2.2)}</button>` : ''}
        <button class="iconbtn" data-a="edit" title="Ubah data lagu" ${isCur || j.submit_clicked ? 'disabled style="opacity:.35"' : ''}>${ic('pencil', 15, 2)}</button>
        <button class="iconbtn" data-a="more" title="Rincian">${ic('chevron', 15, 2)}</button></div>
      ${open ? `<div class="umore">
        <div class="facts2"><span>Audio <b>${esc(j.audio_name || '—')}</b></span><span>Cover <b>${esc(j.cover_mode === 'File' ? (j.cover_name || '—') : (j.cover_mode || 'Otomatis'))}</b></span>
          <span>Genre <b>${esc(j.genre || '—')}</b></span><span>Monetisasi <b>${esc(j.cml || '—')}</b></span>${j.draft ? '<span><b>Draf tersimpan</b></span>' : ''}
          ${j.submit_clicked ? `<span>Submit ditekan <b>${esc(j.submit_clicked)}</b></span>` : ''}${j.added ? `<span>Masuk <b>${esc(j.added)}</b></span>` : ''}</div>
        ${j.report ? `<div class="rep">${esc(j.report)}</div>` : ''}
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${!UP.busy && !j.submit_clicked && j.kind !== 'sent' ? `<button class="btn ghost" data-a="continue">${ic('external', 14, 2)}Lanjutkan halaman aktif</button>` : ''}
          ${!isCur && j.kind !== 'review' && j.kind !== 'sent' ? `<button class="btn ghost" data-a="reviewed">${ic('check', 14, 2)}Tandai selesai diperiksa</button>` : ''}
          ${!isCur ? `<button class="btn ghost" data-a="delete" style="color:var(--red)">${ic('trash', 14, 2)}Hapus dari antrean</button>` : ''}
        </div></div>` : ''}
    </div>`;
  }).join('');
  document.querySelectorAll('#upList .uq').forEach(row => {
    const id = row.dataset.id, j = UP.jobs.find(x => x.id === id);
    row.querySelector('.tt').onclick = () => { UP_OPEN = UP_OPEN === id ? '' : id; renderUpList(); };
    row.querySelectorAll('[data-a]').forEach(b => b.onclick = e => {
      e.stopPropagation();
      const a = b.dataset.a;
      if (a === 'more') { UP_OPEN = UP_OPEN === id ? '' : id; renderUpList(); }
      else if (a === 'edit') { if (!b.disabled) openUploadEditor(j); }
      else if (a === 'start') upAct({action: 'upload_start', id}, b, '');
      else if (a === 'reviewed') upAct({action: 'upload_reviewed', id}, b, 'Menyimpan…');
      else if (a === 'continue') upContinue(j);
      else if (a === 'delete') upConfirm('Hapus dari antrean?', `“${j.title}” dihapus dari antrean. File lagu dan draf di SoundOn tetap tersimpan.`, 'Hapus', {action: 'upload_delete', id});
    });
  });
}
function renderUpSets() {
  const rows = [
    ['watch', 'Folder pantau', 'Lagu yang ditaruh di folder SoundOnUnggah\\masuk otomatis masuk antrean'],
    ['autosubmit', 'Submit otomatis', 'Setelah Review, rilis langsung dikirim ke SoundOn tanpa diperiksa'],
    ['monetize', 'Monetisasi CML & CapCut', 'Aktifkan Commercial Music Licensing & CapCut di lagu berikutnya'],
    ['auto_next', 'Lanjut ke lagu berikutnya', 'Setelah satu lagu sampai Review, lagu berikutnya langsung diproses']
  ];
  const el = $('#upSets');
  if (el.contains(document.activeElement) && document.activeElement.type === 'number') return;
  el.innerHTML = rows.map(([k, t, h]) => `<div class="set"><div class="tx"><b>${t}</b><small>${h}</small></div>
      <label class="sw"><input type="checkbox" data-k="${k}" ${UP[k] ? 'checked' : ''} aria-label="${esc(t)}"><i></i></label></div>`).join('') +
    `<div class="set"><div class="tx"><b>Tanggal rilis lagu folder</b><small>Bila data.txt tidak menulis tanggal_rilis: hari ini + berapa hari</small></div>
      <input class="num2" type="number" min="1" max="365" id="upOffset" value="${UP.date_offset || 7}"></div>
     <div class="set"><div class="tx"><b>Folder pantau</b><small style="word-break:break-all">${esc(UP.watch_folder || '')}</small></div>
      <button class="btn ghost" id="upFolder">${ic('folder', 14, 2)}Buka</button></div>`;
  el.querySelectorAll('input[type=checkbox]').forEach(inp => inp.onchange = () => {
    const k = inp.dataset.k, v = inp.checked;
    if (k === 'autosubmit' && v) {
      inp.checked = false;
      openModal(`<div class="mh"><span class="badge" style="background:var(--amber-soft);color:var(--amber-ink)">${ic('alert', 18, 2)}</span>
        <div><h3>Aktifkan Submit otomatis?</h3><p>Rilis langsung dikirim ke SoundOn tanpa Anda periksa</p></div></div>
        <div class="note2" style="margin-top:14px">Setelah Review, bot menekan <b>Submit</b>. Pastikan data di antrean / data.txt sudah benar (judul, artis, kredit, tanggal). Rilis yang sudah terkirim harus dibatalkan sendiri di SoundOn.</div>
        <div class="ferr" id="asErr"></div>
        <div class="mact"><button class="btn" id="asNo">Batal</button><button class="btn primary" id="asOk">${ic('check', 16, 2)}Aktifkan</button></div>`);
      $('#asNo').onclick = closeModal;
      $('#asOk').onclick = async e => { try { await upAct({action: 'upload_settings', autosubmit: true}, e.currentTarget, 'Menyimpan…'); closeModal(); } catch (err) { $('#asErr').textContent = err.message; } };
      return;
    }
    upAct({action: 'upload_settings', [k]: v}, null).catch(() => { inp.checked = !v; });
  });
  $('#upOffset').onchange = e => {
    const n = parseInt(e.target.value, 10);
    if (!(n >= 1 && n <= 365)) { toast('Isi 1 sampai 365 hari.'); e.target.value = UP.date_offset; return; }
    upAct({action: 'upload_settings', date_offset: n}, null).catch(() => {});
  };
  $('#upFolder').onclick = e => upAct({action: 'upload_folder'}, e.currentTarget, 'Membuka…');
}
function renderUpLog() {
  const box = $('#upLog'), lines = UP.log || [];
  if (UP.log_seq === UP_LOGSEQ && box.childElementCount) return;
  const stick = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
  UP_LOGSEQ = UP.log_seq;
  $('#upLogClear').innerHTML = ic('trash', 15, 2);
  box.innerHTML = lines.length ? lines.slice(-150).map(l => {
    const t = l.text || '', cls = /^▶/.test(t) ? 'go' : /(gagal|perlu tindakan|tidak |berhenti|macet|error)/i.test(t) ? 'bad' : /(siap ditinjau|terkirim|berhasil|selesai)/i.test(t) ? 'ok' : '';
    return `<div class="ln ${cls}"><span>${esc(l.t)}</span><p>${esc(t)}</p></div>`;
  }).join('') : '<p class="muted" style="margin:6px">Belum ada aktivitas di sesi ini.</p>';
  if (stick) box.scrollTop = box.scrollHeight;
}
async function upAct(body, btn, label) {
  const d = await doAction(body, btn, label);
  if (d && d.state) { UP = Object.assign({connected: true}, d.state); UP_SIG = ''; renderUpload(); }
  else loadUpload(true);
  return d;
}
function upConfirm(title, text, okLabel, body) {
  confirmModal(title, text, okLabel, () => body, () => loadUpload(true));
}
function upContinue(j) {
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('external', 18, 2)}</span>
    <div><h3>Lanjutkan di halaman yang terbuka</h3><p>${esc(j.account)} · ${esc(j.title)}</p></div></div>
    <div class="note2" style="margin-top:14px">Pastikan Chrome <b>${esc(j.account)}</b> sedang berada di draf lagu <b>${esc(j.title)}</b>. Bot mengisi data dan menekan Next sampai Review; ${UP.autosubmit ? '<b>lalu menekan Submit</b> (Submit otomatis aktif)' : 'Submit tidak ditekan'}.</div>
    <div class="ferr" id="ucErr"></div>
    <div class="mact"><button class="btn" id="ucNo">Batal</button><button class="btn primary" id="ucOk">${ic('play', 15, 2)}Lanjutkan</button></div>`);
  $('#ucNo').onclick = closeModal;
  $('#ucOk').onclick = async e => { try { await upAct({action: 'upload_continue', id: j.id}, e.currentTarget, 'Memulai…'); closeModal(); } catch (err) { $('#ucErr').textContent = err.message; } };
}
function upSel(k, v, label) {
  const opts = UP_OPTS[k];
  return `<label class="fld">${label}<select data-f="${k}">${v && !opts.includes(v) ? '' : ''}<option value="">— pilih —</option>${opts.map(o => `<option ${o === v ? 'selected' : ''}>${esc(o)}</option>`).join('')}</select></label>`;
}
function upIn(k, v, label, extra) {
  return `<label class="fld ${extra && extra.full ? 'full' : ''}">${label}<input data-f="${k}" value="${esc(v || '')}" maxlength="200" autocomplete="off" ${extra && extra.ph ? `placeholder="${esc(extra.ph)}"` : ''}></label>`;
}
function upFile(k, v, label) {
  return `<label class="fld full" id="fp_${k}">${label}<div class="filepick"><input data-f="${k}" value="${esc(v || '')}" maxlength="1000" placeholder="Pilih file atau tempel lokasi file" autocomplete="off">
    <button type="button" class="btn ghost" data-pick="${k}">${ic('folder', 14, 2)}Pilih</button></div></label>`;
}
// Dari rincian akun: buka Studio unggah dengan formulir "Tambah lagu" yang akun tujuannya sudah terpilih.
async function uploadForAccount(id, btn) {
  if (btn) { btn.disabled = true; btn.innerHTML = ic('upload', 15, 2) + 'Membuka…'; }
  try {
    if (!UP || UP.connected === false) UP = await api('/api/upload');
  } catch (e) { toast('Studio unggah tidak bisa dibuka: ' + e.message); if (btn) { btn.disabled = false; btn.innerHTML = ic('upload', 15, 2) + 'Unggah lagu'; } return; }
  if (!UP.accounts.some(x => String(x.id) === String(id))) {
    toast('Akun ini tidak ada di daftar akun Studio unggah (hanya akun SoundOn).');
    if (btn) { btn.disabled = false; btn.innerHTML = ic('upload', 15, 2) + 'Unggah lagu'; }
    return;
  }
  closeModal();
  if (location.hash !== '#unggah') location.hash = '#unggah';
  openUploadEditor(null, id);
}
async function openUploadEditor(job, forAccount) {
  if (!UP || UP.connected === false) { toast('Aplikasi utama tidak terhubung.'); return; }
  if (!UP.accounts.length) { toast('Belum ada akun SoundOn. Tambahkan akun lebih dulu.'); return; }
  let f;
  if (job) f = job;
  else { try { f = (await post('/api/action', {action: 'upload_template'})).fields || {}; } catch (e) { toast(e.message); return; } }
  f = Object.assign({}, f);
  if (!job && forAccount !== undefined && UP.accounts.some(x => String(x.id) === String(forAccount))) f.account_id = forAccount;
  if (f.clip_mode === 'First 15 seconds' || !f.clip_mode) f.clip_mode = 'SoundOn selected segment';
  if (!f.cover_mode) f.cover_mode = f.cover ? 'File' : 'Otomatis';
  if (!f.cover_style) f.cover_style = '3D Animation';
  const acc = String(f.account_id ?? UP.accounts[0].id);
  openModal(`<div class="mh"><span class="badge" style="background:var(--accent-soft);color:var(--accent)">${ic('music', 18, 2)}</span>
      <div><h3>${job ? 'Ubah data lagu' : 'Tambah lagu baru'}</h3><p>${job ? esc(job.title) : 'Isian awal disalin dari lagu terakhir'}</p></div></div>
    <div class="seg ed-tabs" id="edTabs"><button data-t="0" class="on">${ic('music', 13, 2)} Lagu & file</button><button data-t="1">${ic('calendar', 13, 2)} Rilis & hak</button><button data-t="2">${ic('users', 13, 2)} Kredit & lirik</button></div>
    <div class="ed-pane on" data-p="0">
      <label class="fld full">Akun tujuan<select data-f="account_id">${UP.accounts.map(a => `<option value="${esc(a.id)}" ${String(a.id) === acc ? 'selected' : ''}>${esc(a.name)} · #${esc(a.id)}</option>`).join('')}</select></label>
      ${upIn('title', f.title, 'Judul lagu')}${upIn('artist', f.artist, 'Primary artist')}
      ${upIn('version', f.version, 'Version (opsional)', {ph: 'mis. Remix, Slowed'})}${upIn('english_title', f.english_title, 'English title (opsional)')}
      ${upFile('audio', f.audio, 'File lagu (WAV, FLAC, MP3, AIFF)')}
      ${upSel('cover_mode', f.cover_mode, 'Sumber cover')}
      <div id="edCoverExtra" class="fld"></div>
      ${upFile('cover', f.cover, 'File cover (JPG/PNG)')}
      ${upIn('language', f.language, 'Title language')}${upIn('genre', f.genre, 'Genre')}
      ${upIn('subgenre', f.subgenre, 'Subgenre (opsional)')}${upIn('songwriter', f.songwriter, 'Songwriter (nama lengkap)')}
      ${upIn('record_label', f.record_label, 'Record label (opsional)', {full: true})}
    </div>
    <div class="ed-pane" data-p="1">
      <label class="fld">Release date<input data-f="release_date" type="date" value="${esc(f.release_date || '')}"></label>
      ${upSel('time_mode', f.time_mode, 'Time synchronization')}
      <div class="full">${upSel('previously_released', f.previously_released, 'Previously released?')}</div>
      ${upSel('instrumental', f.instrumental, 'Instrumental')}${upSel('ownership', f.ownership, 'Bagian ditulis/dikomposisi oleh Anda')}
      ${upSel('publisher', f.publisher, 'Sudah memiliki publisher?')}${upSel('pro', f.pro, 'Terdaftar PRO/CMO?')}
      ${upSel('cml', f.cml, 'Commercial Music Licensing')}${upSel('capcut', f.capcut, 'CapCut monetization')}
      ${upIn('iswc', f.iswc, 'ISWC (opsional)', {full: true})}
      <div class="note2 full">Pilih hak/penerbit/PRO sesuai kondisi lagu. On pada CML/CapCut mengaktifkan opsi beserta ketentuannya di SoundOn. Platform mengikuti pilihan draf SoundOn; TikTok pre-release dilewati dan YouTube Content ID dinonaktifkan. Alur otomatis: rilis baru, Local release, ownership 100%/0%, publisher/PRO No — kondisi lain perlu pengisian manual.</div>
    </div>
    <div class="ed-pane" data-p="2">
      ${upIn('lyrics_language', f.lyrics_language, 'Lyrics language')}${upIn('lyricist', f.lyricist, 'Lyricist (nama lengkap)')}
      ${upIn('contributor', f.contributor, 'Contributor / pelaku')}${upIn('contributor_role', f.contributor_role, 'Peran contributor', {ph: 'mis. Vocalist'})}
      ${upIn('producer', f.producer, 'Production contributor')}${upIn('producer_role', f.producer_role, 'Peran produksi', {ph: 'mis. Producer'})}
      ${upSel('explicit', f.explicit, 'Explicit')}${upSel('clip_mode', f.clip_mode, 'Klip TikTok')}
      <label class="fld full">Lirik (opsional)<textarea data-f="lyrics" rows="6" maxlength="5000">${esc(f.lyrics || '')}</textarea></label>
      <div class="note2 full">Isi kredit sesuai pembuat lagu — penyanyi, produser, penulis lagu, dan penulis lirik tidak dianggap orang yang sama. Nama harus tersedia di pilihan akun SoundOn. "SoundOn selected segment" memakai rentang pilihan SoundOn; "Manual" berhenti untuk pemilihan segmen.</div>
    </div>
    <div class="ferr" id="edErr"></div>
    <div class="mact"><button class="btn" id="edNo">Batal</button><button class="btn primary" id="edOk">${ic('check', 16, 2)}${job ? 'Simpan lagu' : 'Tambah ke antrean'}</button></div>`);
  $('#modal').classList.add('wide');
  const M = $('#modal');
  M.querySelectorAll('#edTabs button').forEach(b => b.onclick = () => {
    M.querySelectorAll('#edTabs button').forEach(x => x.classList.toggle('on', x === b));
    M.querySelectorAll('.ed-pane').forEach(p => p.classList.toggle('on', p.dataset.p === b.dataset.t));
  });
  const coverSync = () => {
    const mode = M.querySelector('[data-f=cover_mode]').value;
    $('#fp_cover').style.display = mode === 'File' ? '' : 'none';
    const ex = $('#edCoverExtra');
    if (mode === 'AI SoundOn (premium)') { ex.innerHTML = upSel('cover_style', f.cover_style, 'Gaya cover AI').replace(/^<label class="fld">|<\/label>$/g, ''); }
    else if (mode === 'Otomatis') ex.innerHTML = `Cover otomatis<button type="button" class="btn ghost" id="edPrev" style="height:42px">${ic('image', 14, 2)}Pratinjau cover</button>`;
    else ex.innerHTML = '<span></span>';
    const st = ex.querySelector('[data-f=cover_style]'); if (st) st.onchange = () => { f.cover_style = st.value; };
    const pv = $('#edPrev');
    if (pv) pv.onclick = e => {
      const title = M.querySelector('[data-f=title]').value.trim();
      if (!title) { $('#edErr').textContent = 'Isi judul dulu — cover otomatis dibuat dari judul dan artis.'; return; }
      doAction({action: 'upload_cover_preview', title, artist: M.querySelector('[data-f=artist]').value}, e.currentTarget, 'Membuat…').catch(err => { $('#edErr').textContent = err.message; });
    };
  };
  M.querySelector('[data-f=cover_mode]').onchange = coverSync; coverSync();
  M.querySelectorAll('[data-pick]').forEach(b => b.onclick = async () => {
    const k = b.dataset.pick;
    busy(b, true, 'Memilih…');
    try {
      const d = await post('/api/action', {action: 'upload_pick', kind: k});
      if (d.path) { M.querySelector(`[data-f=${k}]`).value = d.path; if (k === 'cover') { M.querySelector('[data-f=cover_mode]').value = 'File'; coverSync(); } }
    } catch (e) { $('#edErr').textContent = e.message; }
    finally { busy(b, false); }
  });
  $('#edNo').onclick = closeModal;
  $('#edOk').onclick = async e => {
    const fields = {cover_style: f.cover_style};
    M.querySelectorAll('[data-f]').forEach(el => { fields[el.dataset.f] = el.value; });
    if (!fields.title.trim() || !fields.artist.trim()) { $('#edErr').textContent = 'Judul lagu dan nama artis wajib diisi.'; M.querySelector('#edTabs button').click(); return; }
    if (!fields.audio.trim()) { $('#edErr').textContent = 'Pilih file lagu.'; M.querySelector('#edTabs button').click(); return; }
    const body = {action: 'upload_save', fields};
    if (job) body.id = job.id;
    try { await upAct(body, e.currentTarget, 'Menyimpan…'); closeModal(); }
    catch (err) { $('#edErr').textContent = err.message; }
  };
  M.querySelector('[data-f=title]').focus();
}
async function loadUpload(quiet) {
  if (!quiet && !UP) $('#upList').innerHTML = '<div style="padding:14px"><div class="skel" style="height:220px"></div></div>';
  const d = await api('/api/upload');
  const sig = JSON.stringify([d.jobs, d.busy, d.current, d.paused, d.watch, d.autosubmit, d.monetize, d.auto_next, d.date_offset, d.log_seq]);
  UP = d;
  if (sig !== UP_SIG || !quiet) { UP_SIG = sig; renderUpload(); }
  clearTimeout(loadUpload._t);
  if (CUR === 'unggah') loadUpload._t = setTimeout(() => loadUpload(true).catch(() => {}), d.busy ? 1500 : 5000);
}
function initUpload() {
  $('#upAdd').innerHTML = ic('plus', 16, 2) + 'Tambah lagu';
  $('#upAdd').onclick = () => openUploadEditor();
  $('#upClassic').innerHTML = ic('external', 15, 2) + 'Studio klasik';
  $('#upClassic').onclick = e => doAction({action: 'upload'}, e.currentTarget, 'Membuka…').catch(() => {});
  $('#upLogClear').onclick = e => upAct({action: 'upload_clear_log'}, e.currentTarget, '').catch(() => {});
  document.querySelectorAll('#upShow button').forEach(b => b.onclick = () => { UP_SHOW = b.dataset.s; renderUpList(); });
  let t; $('#upQ').oninput = () => { clearTimeout(t); t = setTimeout(() => UP && renderUpList(), 120); };
}

const PAGES = {
  ringkasan: {name: 'Ringkasan', month: true, load: q => loadOverview(q)},
  akun: {name: 'Akun', month: true, load: q => loadAkun(q)},
  harian: {name: 'Harian', month: false, load: q => loadHarian(q)},
  lagu: {name: 'Katalog', nav: 'lagu', month: false, load: q => loadLagu(q)},
  rilisan: {name: 'Katalog', nav: 'lagu', month: false, load: q => loadRilisan(q)},
  analitik: {name: 'Analitik', month: true, load: q => loadAnalitik(q)},
  royalti: {name: 'Royalti', month: false, load: q => loadRoyalti(q)},
  notifikasi: {name: 'Notifikasi', month: false, load: q => loadNotif(q)},
  bandingkan: {name: 'Bandingkan', month: false, load: q => loadCompare(q)},
  pemilik: {name: 'Pemilik', month: true, load: q => loadPemilik(q)},
  negara: {name: 'Negara', month: true, load: q => loadNegara(q)},
  inventaris: {name: 'Inventaris HP', month: false, load: q => loadInventaris(q)},
  distributor: {name: 'Distributor', month: false, load: q => loadDistributor(q)},
  unggah: {name: 'Studio unggah', month: false, load: q => loadUpload(q)},
  pengaturan: {name: 'Pengaturan', month: false, load: q => loadSettings(q)}
};
const ALIAS = {katalog: 'lagu', inventaris_hp: 'inventaris', studio: 'unggah', upload: 'unggah'};
let CUR = 'ringkasan', STAMP = null;
// ---------- mode terang / gelap (disimpan di ui_settings.json lewat /api/settings)
let THEME_PREF = document.documentElement.getAttribute('data-theme-pref') || 'light';
if (!['light', 'dark', 'system'].includes(THEME_PREF)) THEME_PREF = 'light';
const THEME_MQ = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
const isDark = () => document.documentElement.getAttribute('data-theme') === 'dark';
function applyTheme(pref, animate) {
  THEME_PREF = pref;
  const root = document.documentElement;
  const dark = pref === 'dark' || (pref === 'system' && !!(THEME_MQ && THEME_MQ.matches));
  if (animate) { root.classList.add('theming'); clearTimeout(applyTheme.t); applyTheme.t = setTimeout(() => root.classList.remove('theming'), 500); }
  root.setAttribute('data-theme-pref', pref);
  root.setAttribute('data-theme', dark ? 'dark' : 'light');
  const b = $('#themeBtn');
  if (b) { b.innerHTML = ic(dark ? 'sun' : 'moon', 16, 2); b.title = dark ? 'Ganti ke mode terang' : 'Ganti ke mode gelap'; b.setAttribute('aria-label', b.title); }
  document.querySelectorAll('#stTheme button').forEach(x => x.classList.toggle('on', x.dataset.t === pref));
}
async function setTheme(pref) {
  const before = THEME_PREF;
  applyTheme(pref, true);
  try {
    const r = await fetch('/api/settings', {method: 'POST', cache: 'no-store',
      headers: {'X-Token': TOKEN, 'Content-Type': 'application/json'}, body: JSON.stringify({web_theme: pref})});
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || ('HTTP ' + r.status));
    if (ST) ST.web_theme = pref;
    STAMP = null;
  } catch (e) {
    applyTheme(before, true);
    toast('Mode tampilan tidak tersimpan: ' + e.message);
  }
}
if (THEME_MQ) {
  const onSys = () => { if (THEME_PREF === 'system') applyTheme('system', true); };
  if (THEME_MQ.addEventListener) THEME_MQ.addEventListener('change', onSys); else if (THEME_MQ.addListener) THEME_MQ.addListener(onSys);
}
function setSide(total, synced) { $('#sAcc').textContent = total; $('#sSync').textContent = synced; }
function setDist(d) { $('#distName').textContent = d; $('#crumbDist').textContent = d; }
function skeleton() {
  $('#kpis').innerHTML = Array(4).fill('<div class="card kpi"><div class="skel" style="height:36px;width:60%"></div><div class="skel" style="height:30px;width:70%;margin-top:18px"></div></div>').join('');
  $('#accs').innerHTML = Array(3).fill('<div class="card acc"><div class="skel" style="height:190px"></div></div>').join('');
}
async function loadOverview(quiet) {
  if (!quiet) skeleton();
  render(await api('/api/overview?month=' + encodeURIComponent($('#month').value || '')));
}
async function load(quiet) {
  try {
    await PAGES[CUR].load(quiet);
    $('#err').style.display = 'none';
  } catch (e) {
    $('#err').textContent = 'Gagal memuat data: ' + e.message + '. Pastikan aplikasi utama masih terbuka.';
    $('#err').style.display = 'block';
  }
}
function route() {
  let key = (location.hash || '').replace('#', '').toLowerCase();
  key = ALIAS[key] || key;
  const prev = CUR;
  CUR = PAGES[key] ? key : 'ringkasan';
  const pg = PAGES[CUR];
  Object.keys(PAGES).forEach(k => $('#pg-' + k).hidden = k !== CUR);
  renderAkSel();
  document.querySelectorAll('.nav button').forEach(b => b.classList.toggle('on', b.dataset.page === (pg.nav || CUR)));
  movePills();
  enterPage($('#pg-' + CUR), prev !== CUR || !route._done); route._done = true;
  $('#crumbPage').textContent = pg.name;
  $('#monthCtl').style.display = pg.month ? '' : 'none';
  document.title = pg.name + ' · Dashboard Distributor';
  $('#main').scrollTo(0, 0);
  load();
}
async function init() {
  buildNav();
  ['#akQi', '#lgQi', '#ryQi', '#rlQi', '#ntQi', '#cpQi', '#anQi', '#owQi', '#ivQi', '#upQi'].forEach(x => $(x).innerHTML = searchIcon());
  initManage();
  document.querySelectorAll('#ntShow button').forEach(b => b.onclick = () => { NT_SHOW = b.dataset.s; NT_LIMIT = 60; renderNotif(); });
  document.querySelectorAll('#cpDays button').forEach(b => b.onclick = () => { CP_DAYS = +b.dataset.d; loadCompare(true).catch(e => toast(e.message)); });
  document.querySelectorAll('#stLogF button').forEach(b => b.onclick = () => { ST_LOG = b.dataset.f; ST && renderLog(); });
  document.querySelectorAll('#ryMode button').forEach(b => b.onclick = () => { RY_MODE = b.dataset.m; renderRoyalti(); });
  document.querySelectorAll('#ryRange button').forEach(b => b.onclick = () => { RY_RANGE = b.dataset.r; renderRoyalti(); });
  document.querySelectorAll('#rlTabs button').forEach(b => b.onclick = () => { RL_TAB = b.dataset.t; RL_LIMIT = 48; renderRilisan(); });
  try {
    const m = await api('/api/meta');
    STAMP = m.stamp;
    $('#ver').textContent = m.version ? 'v' + m.version : '';
    if (m.account_count !== undefined) setSide(m.account_count, m.synced_count);
    $('#month').innerHTML = m.months.map(x => `<option value="${x.key}">${x.label}</option>`).join('');
  } catch (e) { $('#err').textContent = 'Tidak bisa terhubung ke aplikasi: ' + e.message; $('#err').style.display = 'block'; }
  $('#month').onchange = () => load();
  $('#reload').onclick = () => { load(); toast('Data dimuat ulang'); };
  applyTheme(THEME_PREF);
  $('#themeBtn').onclick = () => setTheme(isDark() ? 'light' : 'dark');
  $('#syncBtn').onclick = () => openSyncModal();
  $('#upBtn').onclick = () => { location.hash = '#unggah'; };
  initUpload();
  $('#akAdd').innerHTML = ic('plus', 16, 2) + 'Tambah akun';
  $('#akAdd').onclick = openAddModal;
  $('#akLogin').innerHTML = ic('key', 16, 2) + 'Tambah & login';
  $('#akLogin').onclick = openLoginImport;
  $('#akLoginAll').innerHTML = ic('sync', 16, 2) + 'Login semua';
  $('#akLoginAll').onclick = openLoginAllModal;
  $('#ovAdd').onclick = openAddModal;
  renderTopActions();
  pollApp();
  $('#hrAcc').onchange = () => { HR_ID = $('#hrAcc').value; loadHarian(true).catch(e => toast(e.message)); };
  document.querySelectorAll('#hrDays button').forEach(b => b.onclick = () => { HR_DAYS = +b.dataset.d; loadHarian(true).catch(e => toast(e.message)); });
  $('#hrCsv').onclick = exportHarian;
  let qt;
  $('#akQ').oninput = () => { clearTimeout(qt); qt = setTimeout(renderAkun, 120); };
  $('#akSort').onchange = renderAkun;
  $('#akOwner').onchange = () => { AK_OWNER = $('#akOwner').value; renderAkun(); };
  $('#lgQ').oninput = () => { clearTimeout(qt); qt = setTimeout(() => { LG_LIMIT = 100; renderLagu(); }, 120); };
  $('#lgAcc').onchange = () => { LG_LIMIT = 100; renderLagu(); };
  $('#lgSort').onchange = () => { LG_LIMIT = 100; renderLagu(); };
  $('#ryQ').oninput = () => { clearTimeout(qt); qt = setTimeout(() => RY && renderRyDetail(), 120); };
  $('#rlQ').oninput = () => { clearTimeout(qt); qt = setTimeout(() => { RL_LIMIT = 48; renderRilisan(); }, 150); };
  $('#rlAcc').onchange = () => { RL_LIMIT = 48; renderRilisan(); };
  $('#ntQ').oninput = () => { clearTimeout(qt); qt = setTimeout(() => { NT_LIMIT = 60; renderNotif(); }, 120); };
  $('#ntAcc').onchange = () => { NT_LIMIT = 60; renderNotif(); };
  $('#cpQ').oninput = () => { clearTimeout(qt); qt = setTimeout(() => CP && renderCpTable(), 120); };
  $('#cpSort').onchange = () => CP && renderCpTable();
  let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { if (CUR === 'ringkasan' && DATA) renderTrend(); if (CUR === 'royalti' && RY) renderRoyalti(); movePills(); if (CUR === 'bandingkan' && CP) drawCompare(); }, 120); });
  window.addEventListener('hashchange', route);
  route();
  setInterval(async () => {
    try { const s = (await api('/api/stamp')).stamp; markAlive(true); if (STAMP && s !== STAMP && !document.querySelector('.sw input:disabled')) { STAMP = s; await load(true); toast('Data baru dari sinkron dimuat'); } STAMP = s; } catch (e) { markAlive(false); }
  }, 15000);
}
/* Aplikasi utama ditutup/diperbarui: server lokal hilang. Jendela ini tidak bisa tersambung lagi
   (alamat berubah); aplikasi membuka jendela baru sendiri saat dijalankan lagi. */
let LOST = 0;
function markAlive(ok) {
  LOST = ok ? 0 : LOST + 1;
  if (LOST >= 2 && !$('#lost')) {
    const el = document.createElement('div'); el.id = 'lost'; el.className = 'veil show';
    el.innerHTML = `<div class="card modal" style="width:min(460px,100%);text-align:center;padding:32px">
      <div class="badge" style="margin:0 auto 14px;background:var(--amber-soft);color:var(--amber-ink);width:52px;height:52px;border-radius:16px">${ic('bell', 24, 2)}</div>
      <h3 style="margin:0 0 8px;font-size:19px">Aplikasi sudah ditutup</h3>
      <p style="color:var(--dim);margin:0 0 18px">Aplikasi Dashboard Distributor ditutup atau sedang diperbarui. Jendela ini boleh ditutup — jendela baru terbuka otomatis saat aplikasi dijalankan lagi.</p>
      <button class="btn primary" onclick="window.close()">Tutup jendela</button></div>`;
    document.body.appendChild(el);
  }
}
window.addEventListener('pagehide', () => { try { navigator.sendBeacon('/api/bye?t=' + encodeURIComponent(TOKEN)); } catch (e) {} });
function searchIcon() { return `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>`; }
init();
</script>
</body>
</html>
'''
