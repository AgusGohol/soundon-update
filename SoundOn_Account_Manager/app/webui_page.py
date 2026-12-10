"""Halaman tampilan web baru (HTML/CSS/JS dalam satu string; disajikan oleh webui.py).

Satu file .py (bukan .html/.css/.js terpisah) agar ikut terpasang oleh updater, yang hanya
memasang *.py di folder app/. Tidak memuat apa pun dari internet: font sistem, ikon & grafik SVG.
"""

PAGE = r'''<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard Distributor</title>
<style>
:root{
  --bg:#eef0f8; --panel:#ffffff; --soft:#f5f6fc; --soft2:#eceef8; --line:#e3e6f3; --line2:#eef0f7;
  --ink:#141a33; --ink2:#3a4166; --dim:#5b6283; --muted:#9298b5;
  --accent:#4f5fe6; --accent2:#6f7ff0; --accent-soft:#e8ebfd; --accent-ink:#2c37b8;
  --green:#16a368; --green-soft:#e1f5ec; --red:#e5484d; --red-soft:#fde8e9; --amber:#e39a1f; --amber-soft:#fdf1dc;
  --blue:#3b82f6; --teal:#14b8a6;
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
.chip.warn{background:var(--amber-soft);color:#a86a06}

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
.accs{grid-template-columns:repeat(auto-fill,minmax(270px,1fr));margin-bottom:12px}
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
.err{background:var(--red-soft);color:#9b1c22;border-radius:14px;padding:12px 16px;margin-bottom:18px;display:none}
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
.ak-grid{grid-template-columns:30px minmax(190px,2.3fr) 110px minmax(116px,1.3fr) 92px 56px 56px 48px minmax(118px,1.25fr) 92px}
.lg-grid{grid-template-columns:minmax(250px,3fr) 112px minmax(130px,1.4fr) 120px 96px}
.ry-d{grid-template-columns:minmax(220px,2.6fr) minmax(130px,1.3fr) 70px 110px 90px}
.ry-m{grid-template-columns:minmax(0,1fr) 90px 120px}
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
@media (max-width:1380px){.ak-grid{grid-template-columns:34px minmax(200px,2.3fr) 118px minmax(120px,1.3fr) 96px 64px minmax(120px,1.25fr) 96px}.c-art,.c-hp{display:none}}
@media (max-width:1120px){.ak-grid{grid-template-columns:minmax(190px,2fr) 112px minmax(110px,1.2fr) minmax(110px,1.2fr)}.c-no,.c-lis,.c-song,.c-spark{display:none}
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
.btn.danger{background:var(--red-soft);color:#b4232a;box-shadow:none}
.btn:disabled{opacity:.55;pointer-events:none}
.btn .spin{animation:spin 1s linear infinite;display:inline-flex}
@keyframes spin{to{transform:rotate(360deg)}}
.syncbar{display:none;align-items:center;gap:16px;padding:14px 18px;margin:-8px 0 22px;flex-wrap:wrap}
.syncbar.show{display:flex}
.syncbar .sbic{width:40px;height:40px;border-radius:13px;display:grid;place-items:center;flex:none;background:var(--accent-soft);color:var(--accent)}
.syncbar.done .sbic{background:var(--green-soft);color:var(--green)}
.syncbar.warn .sbic{background:var(--amber-soft);color:#a86a06}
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
.mact{display:flex;justify-content:flex-end;align-items:center;gap:10px;margin-top:8px;flex-wrap:wrap}
.mact .spacer{flex:1}
.facts{display:grid;gap:8px;margin-top:16px;background:var(--soft);border-radius:14px;padding:14px 16px;font-size:13px;color:var(--ink2)}
.facts div{display:flex;gap:10px;align-items:flex-start}
.facts span{color:var(--accent);flex:none;margin-top:1px}
.acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px;padding-top:16px;border-top:1px solid var(--line2)}
@media (max-width:1240px){#upBtn .lbl{display:none}#upBtn{padding:0 11px}}
@media (max-width:620px){.form .g2,.form .g3{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="app">
  <aside class="side">
    <div class="brand">
      <div class="logo" id="logo"></div>
      <div><b>Dashboard Distributor</b><small id="distName">SoundOn</small></div>
    </div>
    <div class="navlabel">Menu</div>
    <nav class="nav" id="nav"></nav>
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
      <button class="btn" id="reload" title="Muat ulang data"></button>
      <button class="btn" id="upBtn" title="Buka jendela Unggah lagu di aplikasi desktop"></button>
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

    <section class="grid kpis" id="kpis"></section>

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
        <button class="btn primary" id="akAdd"></button>
      </section>
      <section class="grid kpis" id="akKpis"></section>
      <div class="card tablecard">
        <div class="toolbar">
          <label class="search"><span id="akQi"></span><input id="akQ" placeholder="Cari nama atau ID akun…" autocomplete="off"></label>
          <div class="seg" id="akCats"></div>
          <div class="spacer"></div>
          <label class="ctl flat">Urutkan <select id="akSort">
            <option value="streams">Streams terbanyak</option><option value="streams_asc">Streams tersedikit</option>
            <option value="listeners">Pendengar terbanyak</option><option value="balance">Saldo terbesar</option>
            <option value="status">Perlu perhatian dulu</option><option value="name">Nama A–Z</option></select></label>
        </div>
        <div id="akTable"></div>
        <div class="tfoot" id="akFoot"></div>
      </div>
    </div>

    <div class="page" id="pg-royalti" hidden>
      <section class="hero">
        <div><h1>Rincian <em>royalti</em></h1><div class="sub" id="rySub">&nbsp;</div></div>
      </section>
      <section class="grid kpis" id="ryKpis"></section>
      <div id="ryBody">
        <section class="grid two">
          <div class="card panel">
            <div class="ph">
              <div><h3>Royalti per bulan</h3><small>12 bulan terakhir · arahkan kursor untuk rincian</small></div>
              <div class="seg" id="ryMode"><button data-m="akun">Per akun</button><button data-m="toko">Per toko</button></div>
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
  store:'<path d="M3 9 5 4h14l2 5"/><path d="M4 9v11h16V9"/><path d="M3 9h18"/><path d="M9 20v-6h6v6"/>'
};
const ic = (n, s = 18, w = 1.8) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${P[n] || ''}</svg>`;

const NAV = [
  ['Ringkasan','home',true],['Akun','users',true],['Harian','calendar',true],['Lagu','music',true],['Royalti','wallet',true],['Rilisan','disc',true],
  ['Notifikasi','bell',true],['Bandingkan','compare',true]
];
const NAV2 = [['Pengaturan','gear',true]];
function buildNav() {
  const mk = (items, el) => el.innerHTML = items.map(([n, i, ready]) =>
    `<button data-page="${n}" data-ready="${ready ? 1 : 0}"><span class="ic">${ic(i, 17)}</span>${n}${ready ? '' : '<span class="soon">segera</span>'}</button>`).join('');
  mk(NAV, $('#nav')); mk(NAV2, $('#nav2'));
  document.querySelectorAll('.nav button').forEach(b => b.onclick = () => {
    if (b.dataset.ready !== '1') toast(`Halaman ${b.dataset.page} segera hadir di tampilan baru — sementara buka lewat aplikasi lama.`);
    else location.hash = '#' + b.dataset.page.toLowerCase();
  });
  $('#logo').innerHTML = `<span style="color:#fff">${ic('music', 20, 2)}</span>`;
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
  return `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${color}" stop-opacity=".25"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs>
    <path d="${d} L${pts[pts.length-1][0].toFixed(1)} ${h} L${pts[0][0].toFixed(1)} ${h} Z" fill="url(#${id})"/>
    <path d="${d}" fill="none" stroke="${color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}
function ring(pct, color, size = 96, stroke = 10) {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r, p = Math.max(0, Math.min(100, pct || 0));
  return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" style="transform:rotate(-90deg)">
    <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="#eceef8" stroke-width="${stroke}"/>
    <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="${color}" stroke-width="${stroke}" stroke-linecap="round"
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

  const curs = Object.keys(k.balance || {}).filter(c => k.balance[c]).sort((a, b) => a === 'IDR' ? -1 : b === 'IDR' ? 1 : a.localeCompare(b));
  const bal = curs.length ? money(k.balance[curs[0]], curs[0]) : null;
  const balExtra = curs.slice(1).map(c => '+ ' + money(k.balance[c], c)).join(' · ');
  $('#kpis').innerHTML = [
    kpiCard({label:'Streams', icon:'music', color:'#4f5fe6', soft:'#e8ebfd', value: num(k.streams.value),
             spark: k.streams.series, chip: changeChip(k.streams.change), foot: `vs bulan sebelumnya`}),
    kpiCard({label:'Pendengar', icon:'headphones', color:'#0ea5a4', soft:'#ddf5f3', value: num(k.listeners.value),
             spark: k.listeners.series, chip: changeChip(k.listeners.change), foot: 'pendengar bulan ini'}),
    kpiCard({label:'Disimpan', icon:'bookmark', color:'#e39a1f', soft:'#fdf1dc', value: k.saves === null ? null : num(k.saves),
             foot: 'disimpan ke pustaka'}),
    kpiCard({label:'Saldo', icon:'wallet', color:'#16a368', soft:'#e1f5ec', value: bal, full: bal,
             naText:'Belum disinkron', foot: (balExtra ? balExtra + ' · ' : '') + (k.balance_synced ? 'Sinkron ' + shortTime(k.balance_synced) : 'Aktifkan "Baca juga Saldo"')})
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
  const show = SHOW_ALL ? list : list.slice(0, 6);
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
  $('#more').innerHTML = list.length > 6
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
      <path d="${d} L${pts[pts.length-1][0]} ${H - B} L${pts[0][0]} ${H - B} Z" fill="url(#ta)"/>`;
    g += `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="${s.area ? 2.6 : 2}" stroke-linecap="round" stroke-linejoin="round"/>`;
    pts.forEach(p => g += `<circle cx="${p[0]}" cy="${p[1]}" r="3.5" fill="#fff" stroke="${s.color}" stroke-width="2"/>`);
  });
  labels.forEach((m, i) => g += `<rect class="hit" data-i="${i}" x="${x(i) - (W - L - R) / (labels.length - 1) / 2}" y="${T}" width="${(W - L - R) / (labels.length - 1)}" height="${H - T - B}" fill="transparent"/>`);
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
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
    arcs += `<circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="${PALETTE[i % PALETTE.length]}" stroke-width="${stroke}"
      stroke-dasharray="${Math.max(0, len - 2).toFixed(2)} ${c.toFixed(2)}" stroke-dashoffset="${(-off).toFixed(2)}"/>`;
    off += len;
  });
  el.innerHTML = `<div class="storewrap">
    <div style="position:relative;width:${size}px;height:${size}px;flex:none">
      <svg width="${size}" height="${size}" style="transform:rotate(-90deg)"><circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="#eceef8" stroke-width="${stroke}"/>${arcs}</svg>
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

function openAccount(id, obj) {
  const a = obj || (DATA && DATA.accounts.find(x => String(x.id) === String(id))); if (!a) return;
  const auto = a.auto !== undefined ? a.auto : !!(DATA ? DATA.auto : true);
  const mlabel = a.month_label || (DATA && DATA.month_label) || '';
  const days = [], today = new Date();
  for (let i = 13; i >= 0; i--) { const d = new Date(today); d.setDate(d.getDate() - i); days.push(d); }
  const vals = a.spark, hi = Math.max(1, ...vals.filter(v => v !== null));
  const bars = vals.map((v, i) => `<div title="${days[i].toLocaleDateString('id-ID')}: ${v === null ? 'tidak ada data' : num(v)}" style="flex:1;display:flex;flex-direction:column;align-items:center;gap:6px">
      <div style="height:120px;width:100%;display:flex;align-items:flex-end"><div style="width:100%;border-radius:6px 6px 3px 3px;background:${v === null ? '#eceef8' : 'linear-gradient(180deg,#7d8bff,#4f5fe6)'};height:${v === null ? 4 : Math.max(4, v / hi * 120)}px"></div></div>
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
    <div class="acts">
      <button class="btn primary" id="maEdit">${ic('pencil', 15, 2)}Edit akun</button>
      ${auto ? `<button class="btn" id="maSync">${ic('sync', 15, 2)}Sinkron akun ini</button>` : ''}
      ${auto ? `<button class="btn ghost" id="maOpen">${ic('external', 15, 2)}Buka Chrome / login</button>` : ''}
      <button class="btn ghost" id="maDaily">${ic('calendar', 15, 2)}Data per hari</button>
    </div>`;
  $('#veil').classList.add('show');
  $('#mx').onclick = closeModal;
  $('#maEdit').onclick = () => openEditModal(a.id);
  $('#maDaily').onclick = () => openDaily(a.id);
  if (auto) {
    $('#maSync').onclick = () => openSyncModal([a.id], a.name);
    $('#maOpen').onclick = e => doAction({action: 'account_open', id: a.id}, e.currentTarget);
  }
}
function closeModal() { $('#veil').classList.remove('show'); }
$('#veil').addEventListener('click', e => { if (e.target.id === 'veil') closeModal(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

/* ---------- halaman Akun */
let AK = null, AK_CAT = 'Semua';
const STATUS_RANK = {GAGAL: 0, LOGIN: 1, LEWATI: 2, null: 3, undefined: 3, OK: 4};
function akKpis(rows) {
  const has = rows.filter(r => r.streams !== null);
  const sum = k => rows.reduce((s, r) => s + (r[k] || 0), 0);
  const bal = {};
  rows.forEach(r => { if (r.balance !== null) bal[r.currency] = (bal[r.currency] || 0) + r.balance; });
  const curs = Object.keys(bal).sort((a, b) => a === 'IDR' ? -1 : b === 'IDR' ? 1 : a.localeCompare(b));
  const attention = rows.filter(r => r.status === 'LOGIN' || r.status === 'GAGAL').length;
  return [
    kpiCard({label:'Streams', icon:'music', color:'#4f5fe6', soft:'#e8ebfd', value: num(sum('streams')), foot: `${has.length} akun ada data ${AK.month_label}`}),
    kpiCard({label:'Pendengar', icon:'headphones', color:'#0ea5a4', soft:'#ddf5f3', value: num(sum('listeners')), foot: 'gabungan akun yang tampil'}),
    kpiCard({label:'Saldo', icon:'wallet', color:'#16a368', soft:'#e1f5ec', value: curs.length ? money(bal[curs[0]], curs[0]) : null,
             naText: 'Belum disinkron', foot: curs.slice(1).map(c => '+ ' + money(bal[c], c)).join(' · ') || 'saldo tersedia'}),
    kpiCard({label:'Perlu perhatian', icon:'bell', color: attention ? '#e5484d' : '#16a368', soft: attention ? '#fde8e9' : '#e1f5ec',
             value: String(attention), foot: attention ? 'perlu login atau gagal sinkron' : 'semua akun aman'})
  ].join('');
}
function renderAkun() {
  if (!AK) return;
  const q = $('#akQ').value.trim().toLowerCase(), sort = $('#akSort').value;
  let rows = AK.rows.filter(r => (AK_CAT === 'Semua' || r.category === AK_CAT) &&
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
  const head = `<div class="tr h ak-grid"><span class="c-no">#</span><span>Akun</span><span>Status</span><span class="num">Streams</span>
    <span class="num c-lis">Pendengar</span><span class="num c-song">Lagu</span><span class="num c-art">Artis</span><span class="num c-hp">HP</span>
    <span class="num">Saldo</span><span class="num c-spark">14 hari</span></div>`;
  const body = rows.map((r, i) => `<div class="tr r click ak-grid" data-id="${esc(r.id)}">
    <span class="c-no muted">${i + 1}</span>
    <div class="who"><span class="av" style="background:${colorOf[r.id]}">${esc((r.name || '?').trim().charAt(0).toUpperCase())}</span>
      <div><b title="${esc(r.name)}">${esc(r.name)}</b><small>#${esc(r.id)} · ${esc(r.category)}</small></div></div>
    <div>${statusChip(r.status)}<small class="muted" style="display:block;font-size:11.5px;margin-top:4px">${shortTime(r.last_sync)}</small></div>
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
  document.querySelectorAll('#akTable .tr.r').forEach(el => el.onclick = () => {
    const r = AK.rows.find(x => String(x.id) === el.dataset.id);
    if (r) openAccount(r.id, Object.assign({month_label: AK.month_label, color: colorOf[r.id], auto: AK.auto}, r));
  });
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
let RY = null, RY_MODE = 'akun', RY_TAB = null;
const BLN = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
const monLabel = m => BLN[+m.slice(5, 7) - 1] + ' ' + m.slice(2, 4);
function stackedBars(svg, labels, series, fmt) {
  const W = svg.clientWidth || 640, H = 250, L = 56, R = 10, T = 12, B = 30;
  const n = labels.length;
  if (!n) { svg.innerHTML = ''; return; }
  const totals = labels.map((_, i) => series.reduce((s, x) => s + (x.vals[i] || 0), 0));
  let hi = Math.max(...totals) || 1; const mag = Math.pow(10, Math.floor(Math.log10(hi)));
  hi = Math.ceil(hi / mag * 2) / 2 * mag;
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
    parts.forEach((p, k) => {
      const h = (H - T - B) * p.v / hi, top = k === parts.length - 1;
      g += top
        ? `<path d="M${cx - bw / 2} ${base} V${base - h + 6} Q${cx - bw / 2} ${base - h} ${cx - bw / 2 + 6} ${base - h} H${cx + bw / 2 - 6} Q${cx + bw / 2} ${base - h} ${cx + bw / 2} ${base - h + 6} V${base} Z" fill="${p.s.color}"/>`
        : `<rect x="${cx - bw / 2}" y="${base - h}" width="${bw}" height="${h}" fill="${p.s.color}"/>`;
      base -= h;
    });
    if (n <= 14 || i % 2 === 0) g += `<text x="${cx}" y="${H - 9}" text-anchor="middle" fill="#9298b5" font-size="11">${lab}</text>`;
    g += `<rect class="hit" data-i="${i}" x="${cx - slot / 2}" y="${T}" width="${slot}" height="${H - T - B}" fill="transparent"/>`;
  });
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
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
  const short = (v, axis) => axis && cur === 'USD' ? '$' + (v >= 1000 ? (v / 1000).toFixed(1).replace('.0', '') + 'k' : Math.round(v)) : m(v);
  const lm = RY.last_month;
  $('#rySub').textContent = RY.accounts ? `${RY.accounts} dari ${RY.account_count} akun punya data royalti · nilai kotor dalam ${cur}${RY.mixed ? ' · beberapa mata uang' : ''}` : `${RY.account_count} akun ${RY.distributor}`;
  $('#liveText').textContent = 'Royalti tahun ' + RY.year;
  $('#ryKpis').innerHTML = [
    kpiCard({label:'Saldo semua akun', icon:'wallet', color:'#16a368', soft:'#e1f5ec', value: RY.accounts ? m(RY.balance) : null, naText:'Belum ada data', foot: `${RY.accounts} akun`}),
    kpiCard({label:'Royalti ' + RY.year, icon:'music', color:'#4f5fe6', soft:'#e8ebfd', value: RY.accounts ? m(RY.year_total) : null, naText:'Belum ada data', foot: 'tahun berjalan',
             spark: RY.trend.slice(-8)}),
    kpiCard({label:'Bulan terakhir', icon:'compare', color:'#0ea5a4', soft:'#ddf5f3', value: lm ? m(lm[1]) : null, naText:'—', foot: lm ? monLabel(lm[0]).replace(' ', ' 20') : ''}),
    kpiCard({label:'Bisa tarik dana', icon:'arrowout', color:'#e39a1f', soft:'#fdf1dc', value: RY.accounts ? `${RY.withdraw_ok} / ${RY.accounts}` : null, naText:'—', foot: 'akun memenuhi minimal penarikan'})
  ].join('');
  if (!RY.accounts) {
    $('#ryBody').innerHTML = `<div class="card empty" style="padding:40px"><b>Belum ada data royalti</b>${RY.auto ? 'Aktifkan "Baca juga Saldo" di Pengaturan aplikasi lama, lalu Sinkron akun SoundOn.' : 'Rincian royalti otomatis baru tersedia untuk SoundOn.'}</div>`;
    return;
  }
  // grafik per bulan
  const names = RY_MODE === 'toko' ? RY.stores.slice(0, 7) : RY.per_account.slice().sort((a, b) => b.year - a.year).slice(0, 7).map(p => p.name);
  const src = RY_MODE === 'toko' ? RY.trend_stores : RY.trend_accounts;
  const series = names.map((nm, i) => ({name: nm, color: PALETTE[i % PALETTE.length], vals: RY.months.map(mm => (src[mm] || {})[nm] || 0)}));
  const other = RY.months.map((mm, i) => Math.max(0, RY.trend[i] - series.reduce((s, x) => s + x.vals[i], 0)));
  if (other.some(v => v > 0.005)) series.push({name: 'Lainnya', color: '#c9cee6', vals: other});
  $('#ryLegend').innerHTML = series.map(s => `<span><i style="background:${s.color}"></i>${esc(s.name)}</span>`).join('');
  $('#ryBig').innerHTML = `${m(RY.year_total)} <span style="font-size:13px;color:var(--muted);font-weight:600">tahun ${RY.year}</span>`;
  document.querySelectorAll('#ryMode button').forEach(b => b.classList.toggle('on', b.dataset.m === RY_MODE));
  stackedBars($('#ryChart'), RY.months.map(monLabel), series, short);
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
const BULAN_FULL = ['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'];
function renderRyDetail() {
  const cur = RY.currency, q = $('#ryQ').value.trim().toLowerCase();
  const all = (RY.breakdowns[RY_TAB] || []);
  const rows = all.filter(d => !q || String(d.value).toLowerCase().includes(q));
  const tot = all.reduce((s, d) => s + d.royalty, 0) || 1, hi = Math.max(1e-9, ...rows.map(d => d.royalty));
  $('#ryDetail').innerHTML = rows.length ? `<div class="tr h ry-d"><span>${esc(RY_TAB || '')}</span><span class="num">Royalti</span><span class="num">Porsi</span><span class="num">Streams</span><span class="num c-dl">Unduhan</span></div>` +
    rows.slice(0, 200).map((d, i) => `<div class="tr r ry-d">
      <div class="who"><span class="rank">${i + 1}</span><div><b title="${esc(d.value)}">${esc(d.value)}</b></div></div>
      <div class="num"><b style="color:${d.royalty ? 'var(--ink)' : 'var(--muted)'}">${money(d.royalty, cur)}</b><div class="mbar"><i style="width:${Math.max(2, d.royalty / hi * 100)}%;background:var(--green)"></i></div></div>
      <span class="num muted">${(d.royalty / tot * 100).toFixed(1).replace('.', ',')}%</span>
      <span class="num">${d.streams ? num(d.streams) : '<span class="muted">—</span>'}</span>
      <span class="num c-dl">${d.downloads ? num(d.downloads) : '<span class="muted">—</span>'}</span></div>`).join('')
    : `<div class="empty"><b>${all.length ? 'Tidak ada yang cocok' : 'Belum ada rincian'}</b>${all.length ? 'Ubah kata pencarian.' : 'Sinkron akun SoundOn untuk mengisi rincian.'}</div>`;
  $('#ryDetailSub').textContent = `${rows.length} ${RY_TAB ? RY_TAB.toLowerCase() : ''} · 12 bulan terakhir · total ${money(tot, cur)}`;
}
async function loadRoyalti(quiet) {
  if (!quiet) $('#ryKpis').innerHTML = Array(4).fill('<div class="card kpi"><div class="skel" style="height:36px;width:60%"></div><div class="skel" style="height:30px;width:70%;margin-top:18px"></div></div>').join('');
  RY = await api('/api/royalty');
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
    g += `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity=".95"/>`;
    if (n <= 31) s.vals.forEach((v, i) => { if (v !== null) g += `<circle cx="${x(i)}" cy="${y(v)}" r="2.6" fill="#fff" stroke="${s.color}" stroke-width="1.6"/>`; });
  });
  const slot = n > 1 ? (W - L - R) / (n - 1) : W - L - R;
  g += `<line id="cpCross" x1="0" x2="0" y1="${T}" y2="${H - B}" stroke="#c9cee6" stroke-dasharray="3 4" opacity="0"/>`;
  labels.forEach((_, i) => g += `<rect class="hit" data-i="${i}" x="${x(i) - slot / 2}" y="${T}" width="${slot}" height="${H - T - B}" fill="transparent"/>`);
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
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
  ['sync_retry_failed', 'Ulangi akun yang gagal', 'Sekali lagi di akhir sinkron untuk akun yang perlu login, dilewati, atau gagal.']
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
  $('#stUi').innerHTML = `<div class="set"><div class="tx"><b>Mulai dengan tampilan klasik</b><small>Matikan agar aplikasi langsung membuka tampilan baru ini (disarankan).</small></div>
      <label class="sw"><input type="checkbox" id="stClassic" ${ST.ui_mode === 'classic' ? 'checked' : ''} aria-label="Mulai dengan tampilan klasik"><i></i></label></div>
    <div class="set"><div class="tx"><b>Tampilan klasik</b><small>Untuk Inventaris HP, pemilik artis, ruang disk, transfer data, kata sandi, dan distributor.</small></div>
      <button class="btn ghost" id="stOpenClassic">${ic('external', 15, 2)}Buka</button></div>`;
  $('#stClassic').onchange = e => saveSetting('ui_mode', e.target.checked ? 'classic' : 'web', e.target, () => { ST.ui_mode = e.target.checked ? 'classic' : 'web'; });
  $('#stOpenClassic').onclick = e => doAction({action: 'show_classic'}, e.currentTarget, 'Membuka…').catch(() => {});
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
  sb.innerHTML = APP.running ? `<span class="spin">${ic('sync', 16, 2)}</span>Sinkron ${APP.n && APP.i ? APP.i + '/' + APP.n : '…'}` : ic('sync', 16, 2) + 'Sinkron';
}
function renderSyncBar() {
  const bar = $('#syncbar');
  if (!APP || !APP.connected) { bar.className = 'card syncbar'; return; }
  if (APP.running) {
    APP_SEEN_RUN = true;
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
    <div class="facts"><div><span>${ic('check', 15, 2)}</span>Akun SoundOn: setelah ditambah, buka Chrome akunnya lalu login sekali. Setelah itu Sinkron membaca datanya otomatis.</div></div>
    <div class="ferr" id="adErr"></div>
    <div class="mact"><button class="btn ghost" id="adCancel">Batal</button>
      <button class="btn primary" id="adGo">${ic('plus', 15, 2)}Tambah akun</button></div>`);
  wireCat('#adCat', '#adCatNew');
  $('#adName').focus();
  $('#adCancel').onclick = closeModal;
  const submit = async () => {
    const btn = $('#adGo'), name = $('#adName').value.trim(), cat = catValue('#adCat', '#adCatNew'), dist = $('#adDist').value;
    if (!name) { $('#adErr').textContent = 'Nama akun wajib diisi.'; $('#adName').focus(); return; }
    if (!cat) { $('#adErr').textContent = 'Isi nama kategori baru.'; $('#adCatNew').focus(); return; }
    $('#adErr').textContent = '';
    try {
      const d = await doAction({action: 'account_add', name, category: cat, distributor: dist}, btn, 'Menyimpan…');
      if (dist === 'SoundOn' && d.id !== undefined) {
        openModal(`<div class="mh"><span class="badge" style="background:var(--green-soft);color:var(--green)">${ic('check', 18, 2)}</span>
          <div><h3>Akun ditambahkan</h3><p>${esc(name)} · #${esc(d.id)}</p></div></div>
          <p style="color:var(--ink2);margin:16px 0 0">Langkah berikutnya: buka Chrome akun ini lalu login ke SoundOn sekali. Setelah itu klik <b>Sinkron akun ini</b>.</p>
          <div class="mact" style="margin-top:20px"><button class="btn ghost" id="okClose">Nanti saja</button>
            <button class="btn primary" id="okOpen">${ic('external', 15, 2)}Buka Chrome & login</button></div>`);
        $('#okClose').onclick = closeModal;
        $('#okOpen').onclick = async e => { try { await doAction({action: 'account_open', id: d.id}, e.currentTarget, 'Membuka…'); closeModal(); } catch (x) {} };
      } else closeModal();
      STAMP = null; load(true);
    } catch (e) { $('#adErr').textContent = e.message; }
  };
  $('#adGo').onclick = submit;
  $('#adName').onkeydown = e => { if (e.key === 'Enter') submit(); };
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
const PAGES = {
  ringkasan: {name: 'Ringkasan', month: true, load: q => loadOverview(q)},
  akun: {name: 'Akun', month: true, load: q => loadAkun(q)},
  harian: {name: 'Harian', month: false, load: q => loadHarian(q)},
  lagu: {name: 'Lagu', month: false, load: q => loadLagu(q)},
  royalti: {name: 'Royalti', month: false, load: q => loadRoyalti(q)},
  rilisan: {name: 'Rilisan', month: false, load: q => loadRilisan(q)},
  notifikasi: {name: 'Notifikasi', month: false, load: q => loadNotif(q)},
  bandingkan: {name: 'Bandingkan', month: false, load: q => loadCompare(q)},
  pengaturan: {name: 'Pengaturan', month: false, load: q => loadSettings(q)}
};
let CUR = 'ringkasan', STAMP = null;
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
  const key = (location.hash || '').replace('#', '').toLowerCase();
  CUR = PAGES[key] ? key : 'ringkasan';
  const pg = PAGES[CUR];
  Object.keys(PAGES).forEach(k => $('#pg-' + k).hidden = k !== CUR);
  document.querySelectorAll('.nav button').forEach(b => b.classList.toggle('on', b.dataset.page === pg.name));
  $('#crumbPage').textContent = pg.name;
  $('#monthCtl').style.display = pg.month ? '' : 'none';
  document.title = pg.name + ' · Dashboard Distributor';
  $('#main').scrollTo(0, 0);
  load();
}
async function init() {
  buildNav();
  ['#akQi', '#lgQi', '#ryQi', '#rlQi', '#ntQi', '#cpQi'].forEach(x => $(x).innerHTML = searchIcon());
  document.querySelectorAll('#ntShow button').forEach(b => b.onclick = () => { NT_SHOW = b.dataset.s; NT_LIMIT = 60; renderNotif(); });
  document.querySelectorAll('#cpDays button').forEach(b => b.onclick = () => { CP_DAYS = +b.dataset.d; loadCompare(true).catch(e => toast(e.message)); });
  document.querySelectorAll('#stLogF button').forEach(b => b.onclick = () => { ST_LOG = b.dataset.f; ST && renderLog(); });
  document.querySelectorAll('#ryMode button').forEach(b => b.onclick = () => { RY_MODE = b.dataset.m; renderRoyalti(); });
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
  $('#syncBtn').onclick = () => openSyncModal();
  $('#upBtn').onclick = e => doAction({action: 'upload'}, e.currentTarget, 'Membuka…').catch(() => {});
  $('#akAdd').innerHTML = ic('plus', 16, 2) + 'Tambah akun';
  $('#akAdd').onclick = openAddModal;
  $('#ovAdd').onclick = openAddModal;
  renderTopActions();
  pollApp();
  $('#hrAcc').onchange = () => { HR_ID = $('#hrAcc').value; loadHarian(true).catch(e => toast(e.message)); };
  document.querySelectorAll('#hrDays button').forEach(b => b.onclick = () => { HR_DAYS = +b.dataset.d; loadHarian(true).catch(e => toast(e.message)); });
  $('#hrCsv').onclick = exportHarian;
  let qt;
  $('#akQ').oninput = () => { clearTimeout(qt); qt = setTimeout(renderAkun, 120); };
  $('#akSort').onchange = renderAkun;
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
  let rt; window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { if (CUR === 'ringkasan' && DATA) renderTrend(); if (CUR === 'royalti' && RY) renderRoyalti(); if (CUR === 'bandingkan' && CP) drawCompare(); }, 120); });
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
      <div class="badge" style="margin:0 auto 14px;background:var(--amber-soft);color:#a86a06;width:52px;height:52px;border-radius:16px">${ic('bell', 24, 2)}</div>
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
