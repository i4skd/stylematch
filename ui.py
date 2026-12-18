INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StyleMatch — Edit like the reference</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">

<style>
  /* Higgsfield design tokens: near-black canvas, cobalt blue, pill actions */
  :root{
    --bg:#000000;--canvas:#0a0e1a;--surface:#131517;--surface2:#1c1e21;--hover:#23262a;
    --line:rgba(255,255,255,.09);--line2:rgba(255,255,255,.16);
    --text:#ffffff;--body:#f7f7f8;--muted:#828282;--faint:#5a5a5a;
    --lime:#2f6bff;--lime-ink:#ffffff;--blue:#b4cdff;--red:#ff6b6b;
  }
  *{box-sizing:border-box}
  html{scroll-behavior:smooth}
  body{margin:0;background:var(--bg);color:var(--body);
       font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
       -webkit-font-smoothing:antialiased}
  .display{font-family:"Space Grotesk","Inter Display",Inter,system-ui,sans-serif}
  a{color:inherit}

  /* lime announcement strip */
  .strip{background:var(--lime);color:var(--lime-ink);text-align:center;
         font-size:12.5px;font-weight:700;letter-spacing:.02em;padding:7px 14px}
  .strip span{font-weight:500;opacity:.75}

  /* top nav */
  header{position:sticky;top:0;z-index:20;height:56px;display:flex;align-items:center;gap:30px;
         padding:0 22px;background:rgba(0,0,0,.86);backdrop-filter:blur(16px);
         border-bottom:1px solid var(--line)}
  .logo{display:flex;align-items:center;gap:9px;font-weight:700;font-size:16.5px;letter-spacing:-.02em;color:#fff;text-decoration:none}
  .logo .mark{width:26px;height:26px;border-radius:7px;background:var(--lime);color:var(--lime-ink);
              display:grid;place-items:center;font-weight:900;font-size:15px}
  nav{display:flex;gap:24px;font-size:14px;font-weight:500}
  nav a{color:#cfcfcf;text-decoration:none;transition:.15s}
  nav a:hover{color:#fff}
  nav a.active{color:var(--lime)}
  @media(max-width:760px){nav{display:none}}
  .head-right{margin-left:auto;display:flex;align-items:center;gap:10px}
  .pill{display:inline-flex;align-items:center;gap:7px;border:1px solid var(--line2);border-radius:9999px;
        padding:7px 13px;font-size:12.5px;color:#cfcfcf;background:rgba(255,255,255,.05)}
  .dot{width:7px;height:7px;border-radius:50%;background:var(--lime)}
  .btn-lime{background:var(--lime);color:var(--lime-ink);border:0;border-radius:9999px;
            padding:9px 18px;font-size:14px;font-weight:700;cursor:pointer;transition:.15s;text-decoration:none}
  .btn-lime:hover{filter:brightness(1.07);transform:translateY(-1px)}

  main{max-width:1240px;margin:0 auto;padding:0 22px 90px}
  @media(max-width:640px){main{padding:0 14px 70px}}

  /* hero */
  .hero{padding:56px 0 30px;text-align:left}
  .tag{display:inline-block;color:var(--lime);font-size:12px;font-weight:700;
       letter-spacing:.18em;text-transform:uppercase;margin-bottom:16px}
  h1{font-size:clamp(42px,7.2vw,84px);line-height:.98;letter-spacing:-.03em;font-weight:700;
     margin:0;color:#fff;text-transform:uppercase}
  h1 .lime{color:var(--lime)}
  .sub{color:var(--muted);font-size:16.5px;line-height:1.55;max-width:640px;margin:18px 0 0}

  /* composer — the create box */
  .composer{background:var(--surface);border:1px solid var(--line);border-radius:20px;
            padding:16px;margin-top:34px}
  .slots{display:grid;grid-template-columns:1fr 1fr;gap:12px}
  @media(max-width:720px){.slots{grid-template-columns:1fr}}
  .slot{background:var(--canvas);border:1px solid var(--line);border-radius:14px;padding:14px}
  .slot-head{display:flex;align-items:center;gap:8px;margin-bottom:12px}
  .slot-head b{font-size:13.5px;color:#fff}
  .slot-head .step{font-size:10.5px;font-weight:800;letter-spacing:.1em;color:var(--lime-ink);
                   background:var(--lime);border-radius:9999px;padding:3px 8px}
  .slot-head .badge{margin-left:auto;font-size:11px;color:var(--muted);
                    border:1px solid var(--line2);border-radius:9999px;padding:4px 10px}
  .slot-head .badge.on{color:var(--lime);border-color:rgba(47,107,255,.5)}
  .linkrow{position:relative;margin-bottom:10px}
  input[type=url]{width:100%;background:rgba(255,255,255,.05);border:1px solid var(--line);
    color:#fff;border-radius:9999px;padding:12px 92px 12px 16px;font-size:13.5px;outline:none;transition:.15s}
  input[type=url]::placeholder{color:var(--faint)}
  input[type=url]:focus{border-color:rgba(47,107,255,.65);background:rgba(255,255,255,.07)}
  .plat{position:absolute;right:14px;top:50%;transform:translateY(-50%);font-size:10.5px;font-weight:800;
        letter-spacing:.1em;text-transform:uppercase;color:var(--lime);display:none}
  .drop{border:1.5px dashed rgba(255,255,255,.2);border-radius:12px;min-height:168px;cursor:pointer;
        position:relative;display:grid;place-items:center;text-align:center;padding:18px;
        color:var(--muted);overflow:hidden;transition:.15s;background:#08090b}
  .drop.tall{min-height:230px}
  .drop:hover,.drop.over{border-color:var(--lime);color:#fff}
  .drop .big{width:46px;height:46px;border-radius:50%;background:rgba(255,255,255,.07);
             display:grid;place-items:center;font-size:20px;margin:0 auto 10px;color:#fff}
  .drop b{color:#fff;font-size:14px}
  .drop small{display:block;margin-top:4px;font-size:12px;color:var(--faint)}
  .drop video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
  .drop .filetag{position:absolute;left:10px;right:10px;bottom:10px;z-index:2;
    background:rgba(0,0,0,.8);border:1px solid var(--line2);border-radius:9999px;
    padding:8px 14px;font-size:12px;color:#fff;white-space:nowrap;overflow:hidden;
    text-overflow:ellipsis;text-align:left}
  .filetag::before{content:"● ";color:var(--lime)}

  .prompt{margin-top:12px}
  textarea{width:100%;background:var(--canvas);border:1px solid var(--line);color:#fff;
    border-radius:14px;padding:14px 16px;font-size:14.5px;line-height:1.55;outline:none;
    resize:vertical;min-height:64px;transition:.15s;font-family:inherit}
  textarea::placeholder{color:var(--faint)}
  textarea:focus{border-color:rgba(47,107,255,.65)}

  .chipbar{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:14px}
  .chipbar .sep{width:1px;height:22px;background:var(--line2);margin:0 4px}
  .group{display:flex;gap:6px;align-items:center}
  .group .glabel{font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--faint);margin-right:2px}
  .chip{background:rgba(255,255,255,.05);border:1px solid var(--line);color:#cfcfcf;
        border-radius:9999px;padding:8px 14px;font-size:13px;font-weight:600;cursor:pointer;transition:.15s}
  .chip:hover{background:rgba(255,255,255,.1);color:#fff}
  .chip.sel{background:#fff;color:#000;border-color:#fff}
  .chip.toggle.sel{background:var(--lime);color:var(--lime-ink);border-color:var(--lime)}
  .generate{margin-left:auto;background:var(--lime);color:var(--lime-ink);border:0;border-radius:9999px;
            padding:14px 30px;font-size:15.5px;font-weight:800;cursor:pointer;transition:.15s;
            display:inline-flex;align-items:center;gap:9px}
  .generate:hover{filter:brightness(1.07);transform:translateY(-1px)}
  .generate:disabled{opacity:.5;cursor:wait;transform:none}
  @media(max-width:720px){.generate{margin-left:0;width:100%;justify-content:center}}
  .fineprint{color:var(--faint);font-size:12px;line-height:1.6;margin:14px 2px 0}

  /* preset media tiles */
  .section-head{display:flex;align-items:baseline;gap:14px;margin:52px 0 16px}
  .section-head h2{font-size:22px;font-weight:700;letter-spacing:-.02em;margin:0;color:#fff}
  .section-head span{color:var(--muted);font-size:13.5px}
  .tiles{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}
  @media(max-width:1000px){.tiles{grid-template-columns:repeat(3,1fr)}}
  @media(max-width:560px){.tiles{grid-template-columns:repeat(2,1fr)}}
  .tile{cursor:pointer;text-align:left;background:none;border:0;padding:0;color:inherit}
  .poster{aspect-ratio:3/4;border-radius:12px;position:relative;overflow:hidden;
          border:2px solid transparent;transition:.18s}
  .tile:hover .poster{transform:translateY(-3px)}
  .tile.sel .poster{border-color:var(--lime)}
  .poster .glyph{position:absolute;inset:0;display:grid;place-items:center;
                 font-size:44px;font-weight:800;color:rgba(255,255,255,.92);
                 text-shadow:0 4px 30px rgba(0,0,0,.55);letter-spacing:-.03em}
  .poster .ptag{position:absolute;top:10px;left:10px;font-size:9.5px;font-weight:800;
                letter-spacing:.12em;text-transform:uppercase;background:rgba(0,0,0,.55);
                color:#fff;border-radius:9999px;padding:4px 9px}
  .poster .check{position:absolute;top:10px;right:10px;width:22px;height:22px;border-radius:50%;
                 background:var(--lime);color:var(--lime-ink);display:none;place-items:center;
                 font-size:13px;font-weight:900}
  .tile.sel .check{display:grid}
  .tile b{display:block;font-size:14px;color:#fff;margin:10px 2px 2px}
  .tile p{margin:0 2px;font-size:12px;color:var(--muted);line-height:1.45}

  /* status + result */
  #status{display:none;margin-top:18px;border-radius:14px;padding:16px 18px;font-size:14px;line-height:1.6}
  #status.err{display:block;background:rgba(255,107,107,.08);border:1px solid rgba(255,107,107,.45);color:#ffc9c9}
  #status.work{display:block;background:var(--surface);border:1px solid rgba(47,107,255,.4);color:#e8e8e8}
  .steps{display:flex;gap:7px;flex-wrap:wrap;margin-top:12px}
  .steps span{font-size:11.5px;border:1px solid var(--line2);border-radius:9999px;padding:5px 12px;color:var(--muted)}
  .steps span.on{color:var(--lime-ink);background:var(--lime);border-color:var(--lime);font-weight:700}
  .bar{height:4px;border-radius:99px;background:var(--surface2);margin-top:14px;overflow:hidden}
  .bar i{display:block;height:100%;width:36%;border-radius:99px;background:var(--lime);
         animation:slide 1.4s ease-in-out infinite alternate}
  @keyframes slide{from{transform:translateX(-40%)}to{transform:translateX(230%)}}

  #result{display:none;margin-top:52px}
  .resultgrid{display:grid;grid-template-columns:minmax(0,400px) 1fr;gap:22px;align-items:start}
  @media(max-width:760px){.resultgrid{grid-template-columns:1fr}}
  #player{width:100%;max-height:620px;background:#000;border-radius:14px;border:1px solid var(--line2)}
  .stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px}
  .stat{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:15px}
  .stat .v{font-size:23px;font-weight:800;letter-spacing:-.02em;color:#fff}
  .stat .k{font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.09em;margin-top:3px;line-height:1.45}
  .lbl{font-size:10.5px;letter-spacing:.15em;text-transform:uppercase;color:var(--faint);margin:20px 0 9px}
  .timeline{display:flex;gap:3px;height:46px}
  .timeline div{border-radius:7px;background:linear-gradient(180deg,#2a2d31,#17191c);
    border:1px solid var(--line2);position:relative;min-width:14px}
  .timeline div:first-child{background:var(--lime);border-color:var(--lime)}
  .timeline span{position:absolute;inset:auto 0 4px;text-align:center;font-size:10px;color:#d8d8d8;font-weight:700}
  .timeline div:first-child span{color:var(--lime-ink)}
  .plan{color:var(--muted);font-size:12.5px;line-height:1.65;margin-top:13px;word-break:break-word}
  .actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
  a.dl{background:var(--lime);color:var(--lime-ink);border-radius:9999px;padding:13px 24px;
       font-weight:800;font-size:14.5px;text-decoration:none}
  button.ghost{background:rgba(255,255,255,.05);color:#fff;border:1px solid var(--line2);
       border-radius:9999px;padding:13px 22px;font-weight:700;font-size:14.5px;cursor:pointer}
  button.ghost:hover{background:rgba(255,255,255,.1)}

  .how{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:8px}
  @media(max-width:760px){.how{grid-template-columns:1fr}}
  .how .card{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:20px}
  .how .n{color:var(--lime);font-weight:800;font-size:13px;letter-spacing:.1em}
  .how b{display:block;color:#fff;font-size:16px;margin:8px 0 6px}
  .how p{margin:0;color:var(--muted);font-size:13.5px;line-height:1.6}

  footer{border-top:1px solid var(--line);padding:26px 22px;color:var(--faint);font-size:12.5px;
         display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;max-width:1240px;margin:0 auto}
  .version{color:var(--lime);font-weight:700}
/* ===== V5 — $10k typography + 3D motion layer ===== */
  body{font-family:Inter,system-ui,sans-serif;overflow-x:hidden}
  .display,h1,h2{font-family:"Space Grotesk",Inter,system-ui,sans-serif}
  .tag,.glabel,.lbl,.slot-head .step,.plat{font-family:"JetBrains Mono",monospace}
  h1{font-size:clamp(52px,8.5vw,104px);letter-spacing:-.035em;perspective:900px}
  h1 .word{display:inline-block;overflow:hidden;vertical-align:bottom;padding-bottom:.08em;margin-bottom:-.08em}
  h1 .word>span{display:inline-block;transform:translateY(110%) rotateX(-70deg);transform-origin:50% 100%;
    animation:riseIn 1s cubic-bezier(.16,1,.3,1) forwards}
  @keyframes riseIn{to{transform:translateY(0) rotateX(0)}}
  h1 .lime{background:linear-gradient(92deg,#2f6bff,#7db4ff 45%,#2f6bff 90%);
    background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;
    animation:shine 4.5s ease-in-out infinite}
  @keyframes shine{0%,100%{background-position:0% 0}50%{background-position:100% 0}}
  .hero .sub{animation:fadeUp 1s .55s cubic-bezier(.16,1,.3,1) both}
  .tag{animation:fadeUp .8s .15s both}
  @keyframes fadeUp{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:none}}
  /* ambient 3D orbs + grid */
  .orb{position:fixed;border-radius:50%;filter:blur(90px);pointer-events:none;z-index:0;opacity:.55}
  .orb.a{width:560px;height:560px;background:#2f6bff;top:-220px;right:-140px;animation:drift 14s ease-in-out infinite alternate}
  .orb.b{width:420px;height:420px;background:#123a9e;bottom:-180px;left:-140px;animation:drift 18s ease-in-out infinite alternate-reverse}
  @keyframes drift{from{transform:translate(0,0) scale(1)}to{transform:translate(-70px,60px) scale(1.15)}}
  .gridbg{position:fixed;inset:0;z-index:0;pointer-events:none;opacity:.5;
    background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),
                     linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
    background-size:64px 64px;
    -webkit-mask-image:radial-gradient(ellipse 90% 60% at 50% 0%,#000 30%,transparent 75%);
            mask-image:radial-gradient(ellipse 90% 60% at 50% 0%,#000 30%,transparent 75%)}
  main,header,.strip,footer{position:relative;z-index:1}
  /* 3D tilt composer with animated gradient border */
  .composer{transform-style:preserve-3d;will-change:transform;position:relative;
    box-shadow:0 40px 90px rgba(0,0,0,.65),0 0 0 1px rgba(255,255,255,.04),0 24px 60px rgba(47,107,255,.14)}
  .composer::before{content:"";position:absolute;inset:-1px;border-radius:21px;padding:1px;pointer-events:none;
    background:linear-gradient(120deg,rgba(47,107,255,.0),rgba(47,107,255,.85),rgba(125,180,255,.0),rgba(47,107,255,.5));
    background-size:300% 300%;animation:borderFlow 6s linear infinite;
    -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
    -webkit-mask-composite:xor;mask-composite:exclude}
  @keyframes borderFlow{0%{background-position:0% 50%}100%{background-position:300% 50%}}
  .slot{transform:translateZ(28px)}
  .chipbar{transform:translateZ(36px)}
  /* floating preset tiles */
  .tile .poster{transition:transform .45s cubic-bezier(.16,1,.3,1),box-shadow .45s}
  .tile:hover .poster{transform:translateY(-10px) rotateX(7deg) rotateY(-5deg) scale(1.03);
    box-shadow:0 30px 55px rgba(0,0,0,.6),0 18px 40px rgba(47,107,255,.28)}
  .tiles{perspective:1100px}
  /* scroll reveal */
  .reveal{opacity:0;transform:translateY(38px) rotateX(6deg);transform-origin:50% 100%;
    transition:opacity .9s cubic-bezier(.16,1,.3,1),transform .9s cubic-bezier(.16,1,.3,1)}
  .reveal.in{opacity:1;transform:none}
  /* magnetic generate + shine sweep */
  .generate{position:relative;overflow:hidden;box-shadow:0 14px 38px rgba(47,107,255,.45)}
  .generate::after{content:"";position:absolute;top:0;left:-80%;width:55%;height:100%;
    background:linear-gradient(100deg,transparent,rgba(255,255,255,.55),transparent);
    transform:skewX(-22deg);animation:sweep 3.2s ease-in-out infinite}
  @keyframes sweep{0%,55%{left:-80%}100%{left:160%}}
  .chip{transition:all .22s cubic-bezier(.16,1,.3,1)}
  .chip:hover{transform:translateY(-2px)}
  .drop{transition:all .3s cubic-bezier(.16,1,.3,1)}
  .drop:hover{transform:translateY(-3px);box-shadow:0 18px 40px rgba(0,0,0,.5)}
  /* marquee */
  .marquee{overflow:hidden;border-top:1px solid var(--line);border-bottom:1px solid var(--line);
    margin-top:64px;padding:16px 0;white-space:nowrap;
    -webkit-mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent);
            mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
  .marquee .track{display:inline-block;animation:scrollX 26s linear infinite;
    font-family:"Space Grotesk",sans-serif;font-weight:700;font-size:21px;letter-spacing:.04em;color:#3d4457}
  .marquee .track b{color:#2f6bff;font-weight:700}
  @keyframes scrollX{from{transform:translateX(0)}to{transform:translateX(-50%)}}
  .strip{animation:stripIn .7s cubic-bezier(.16,1,.3,1) both}
  @keyframes stripIn{from{transform:translateY(-100%)}to{transform:none}}
  @media (prefers-reduced-motion:reduce){
    *,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}
    h1 .word>span{transform:none}.reveal{opacity:1;transform:none}
  }

  .poster video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
  .poster .glyph{inset:auto;left:14px;bottom:10px;display:block;font-size:30px;
    text-shadow:0 2px 14px rgba(0,0,0,.85);z-index:2}
  .poster .ptag,.poster .check{z-index:2}
/* ===== V6 — professional web-designer button system ===== */
  :root{--btn-ease:cubic-bezier(.22,1,.36,1)}
  button{font-family:Inter,system-ui,sans-serif;-webkit-tap-highlight-color:transparent}
  /* glass chips */
  .chip{
    background:linear-gradient(180deg,rgba(255,255,255,.09),rgba(255,255,255,.03));
    border:1px solid rgba(255,255,255,.14);
    color:#dbe4f5;font-weight:600;font-size:13.5px;letter-spacing:.01em;
    padding:9px 16px;border-radius:999px;cursor:pointer;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.14),0 2px 10px rgba(0,0,0,.35);
    backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);
    transition:transform .25s var(--btn-ease),box-shadow .25s var(--btn-ease),
               background .25s,border-color .25s,color .25s;
  }
  .chip:hover{
    transform:translateY(-2px);color:#fff;border-color:rgba(125,180,255,.55);
    background:linear-gradient(180deg,rgba(125,180,255,.18),rgba(47,107,255,.08));
    box-shadow:inset 0 1px 0 rgba(255,255,255,.2),0 8px 22px rgba(47,107,255,.28);
  }
  .chip:active{transform:translateY(0) scale(.96);transition-duration:.08s}
  .chip:focus-visible,.generate:focus-visible,.btn-lime:focus-visible{
    outline:2px solid #7db4ff;outline-offset:3px}
  /* selected chip = cobalt gradient with inner light */
  .chip.sel,.chip.toggle.sel{
    background:linear-gradient(180deg,#5b8cff 0%,#2f6bff 55%,#1c48be 100%);
    border-color:rgba(160,195,255,.7);color:#fff;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.45),inset 0 -1px 0 rgba(0,0,0,.25),
               0 8px 24px rgba(47,107,255,.45);
    text-shadow:0 1px 2px rgba(0,20,80,.45);
  }
  .chip.sel:hover{filter:brightness(1.1)}
  /* primary Generate */
  .generate{
    background:linear-gradient(180deg,#6b97ff 0%,#2f6bff 52%,#1c48be 100%);
    color:#fff;font-weight:700;font-size:15.5px;letter-spacing:.01em;
    padding:14px 30px;border:1px solid rgba(170,200,255,.65);border-radius:999px;cursor:pointer;
    box-shadow:inset 0 1px 0 rgba(255,255,255,.5),inset 0 -2px 0 rgba(0,0,0,.28),
               0 14px 38px rgba(47,107,255,.5),0 3px 10px rgba(0,0,0,.45);
    text-shadow:0 1px 3px rgba(0,20,80,.5);
    transition:transform .3s var(--btn-ease),box-shadow .3s var(--btn-ease),filter .25s;
  }
  .generate:hover{
    filter:brightness(1.12);
    box-shadow:inset 0 1px 0 rgba(255,255,255,.55),inset 0 -2px 0 rgba(0,0,0,.28),
               0 20px 48px rgba(47,107,255,.62),0 4px 14px rgba(0,0,0,.5);
  }
  .generate:active{transform:scale(.96);transition-duration:.08s}
  .generate:disabled{opacity:.55;cursor:wait;filter:saturate(.6)}
  /* nav CTA + secondary */
  .btn-lime{
    background:linear-gradient(180deg,#ffffff,#dbe7ff);color:#0a1633;font-weight:700;
    border:1px solid rgba(255,255,255,.8);border-radius:999px;padding:10px 22px;cursor:pointer;
    box-shadow:inset 0 1px 0 #fff,0 8px 24px rgba(125,180,255,.35);
    transition:transform .25s var(--btn-ease),box-shadow .25s var(--btn-ease),filter .25s;
  }
  .btn-lime:hover{transform:translateY(-2px);filter:brightness(1.04);
    box-shadow:inset 0 1px 0 #fff,0 14px 32px rgba(125,180,255,.45)}
  .btn-lime:active{transform:scale(.96);transition-duration:.08s}
  /* segmented groups get a glass track */
  .group{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.09);
    border-radius:999px;padding:4px;box-shadow:inset 0 1px 0 rgba(255,255,255,.08)}
  .group .chip{border-color:transparent;box-shadow:none;background:transparent}
  .group .chip.sel{box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 6px 18px rgba(47,107,255,.45)}
  /* download button */
  #download{
    background:linear-gradient(180deg,#ffffff,#dbe7ff);color:#0a1633;font-weight:700;
    border-radius:999px;padding:13px 28px;border:1px solid rgba(255,255,255,.8);cursor:pointer;
    box-shadow:inset 0 1px 0 #fff,0 12px 30px rgba(125,180,255,.35);
    transition:transform .25s var(--btn-ease),box-shadow .25s var(--btn-ease);
  }
  #download:hover{transform:translateY(-2px);box-shadow:inset 0 1px 0 #fff,0 18px 38px rgba(125,180,255,.45)}
  #download:active{transform:scale(.96)}
</style>
</head>
<body>
<div class="gridbg"></div><div class="orb a"></div><div class="orb b"></div>

<div class="strip">NEW — Reference-to-edit is here <span>· paste a link, drop your footage, generate</span></div>

<header>
  <a class="logo" href="#"><svg width="30" height="30" viewBox="0 0 100 100" aria-hidden="true"><rect x="6" y="6" width="62" height="62" rx="15" fill="none" stroke="#ffffff" stroke-width="9"/><rect x="34" y="34" width="62" height="62" rx="16" fill="#2f6bff"/><polygon points="56,50 56,80 80,65" fill="#000000"/></svg>StyleMatch</a>
  <nav>
    <a href="#create" class="active">Create</a>
    <a href="#presets">Presets</a>
    <a href="#how">How it works</a>
  </nav>
  <div class="head-right">
    <span class="pill"><span class="dot"></span>Local engine</span>
    <a class="btn-lime" href="#create">Generate</a>
  </div>
</header>

<main>
  <section class="hero">
    <span class="tag">Reference editor</span>
    <h1 class="display">Edit like<br>the <span class="lime">reference.</span></h1>
    <p class="sub">Paste the link of a video whose editing you love, add your raw footage,
      and StyleMatch re-cuts yours with the same rhythm — shot lengths, punch-in zooms,
      colour energy and captions.</p>
  </section>

  <form id="form">
    <section class="composer" id="create">
      <div class="slots">
        <div class="slot">
          <div class="slot-head"><span class="step">STEP 1</span><b>Reference video</b>
            <span class="badge" id="badge-insp">Needed</span></div>
          <div class="linkrow">
            <input type="url" name="inspiration_url" id="insp-url"
                   placeholder="Paste YouTube / TikTok / Instagram / MP4 link">
            <span class="plat" id="plat"></span>
          </div>
          <div class="drop" id="drop-insp">
            <div><div class="big">⬆</div><b>Or drop the reference</b>
            <small>MP4 · MOV · WebM — upload always works</small></div>
            <input type="file" name="inspiration" accept="video/*" hidden>
          </div>
        </div>

        <div class="slot">
          <div class="slot-head"><span class="step">STEP 2</span><b>Your raw video</b>
            <span class="badge" id="badge-raw">Needed</span></div>
          <div class="drop tall" id="drop-raw">
            <div><div class="big">▶</div><b>Drop your raw footage</b>
            <small>Talking head, product, shop — a bit longer than the reference is perfect</small></div>
            <input type="file" name="raw" accept="video/*" hidden>
          </div>
        </div>
      </div>

      <div class="prompt">
        <textarea name="captions" id="captions"
          placeholder="Caption lines (optional) — one line per caption, like a prompt:&#10;Hook line&#10;Second line&#10;Call to action"></textarea>
      </div>

      <div class="chipbar">
        <div class="group"><span class="glabel">Format</span><span id="seg-format"></span></div>
        <div class="sep"></div>
        <div class="group"><span class="glabel">Cuts</span><span id="seg-intensity"></span></div>
        <div class="sep"></div>
        <div class="group"><span class="glabel">Captions</span><span id="seg-caption"></span></div>
        <div class="sep"></div>
        <button type="button" class="chip toggle sel" id="chip-silence">✂ Remove silences</button>
        <button type="button" class="chip toggle sel" id="chip-duration">⏱ Match duration</button>
        <button class="generate" id="go" type="submit">Generate ✦</button>
      </div>
      <p class="fineprint">Copies measurable style: cut rhythm, shot lengths, zooms, colour, caption
        placement, loudness. Not exact effects, music or voices. Captions come from your lines —
        auto-transcription is next. Everything renders locally on your PC.</p>
    </section>

    <input type="hidden" name="format" id="f-format" value="9:16">
    <input type="hidden" name="intensity" id="f-intensity" value="match">
    <input type="hidden" name="caption_style" id="f-caption" value="bottom">
    <input type="hidden" name="remove_silence" id="f-silence" value="on">
    <input type="hidden" name="match_duration" id="f-duration" value="on">
  </form>

  <div id="status"></div>

  <div class="marquee"><div class="track">PASTE A LINK <b>✦</b> DROP YOUR FOOTAGE <b>✦</b> GENERATE <b>✦</b> SAME RHYTHM <b>✦</b> YOUR VIDEO <b>✦</b> PASTE A LINK <b>✦</b> DROP YOUR FOOTAGE <b>✦</b> GENERATE <b>✦</b> SAME RHYTHM <b>✦</b> YOUR VIDEO <b>✦</b> PASTE A LINK <b>✦</b> DROP YOUR FOOTAGE <b>✦</b> GENERATE <b>✦</b> SAME RHYTHM <b>✦</b> YOUR VIDEO <b>✦</b> PASTE A LINK <b>✦</b> DROP YOUR FOOTAGE <b>✦</b> GENERATE <b>✦</b> SAME RHYTHM <b>✦</b> YOUR VIDEO <b>✦</b> </div></div>
  <div class="section-head reveal" id="presets"><h2 class="display">Style presets</h2>
    <span>One click sets format, cuts and captions</span></div>
  <div class="tiles" id="tiles"></div>

  <section id="result">
    <div class="section-head"><h2 class="display">Your edit</h2><span id="result-sub"></span></div>
    <div class="resultgrid">
      <video id="player" controls playsinline></video>
      <div>
        <div class="stats" id="stats"></div>
        <p class="lbl">Your shot timeline</p>
        <div class="timeline" id="timeline"></div>
        <p class="plan" id="plan"></p>
        <div class="actions">
          <a class="dl" id="download" href="#" download="edited.mp4">↓ Download MP4</a>
          <button class="ghost" type="button"
                  onclick="window.scrollTo({top:0,behavior:'smooth'})">Edit another</button>
        </div>
      </div>
    </div>
  </section>

  <div class="section-head reveal" id="how"><h2 class="display">How it works</h2></div>
  <div class="how">
    <div class="card"><span class="n">01</span><b>Analyse</b>
      <p>Scene-cut detection reads the reference shot by shot, plus brightness, saturation and loudness.</p></div>
    <div class="card"><span class="n">02</span><b>Re-cut</b>
      <p>Your footage is cleaned of silences, then cut on the same rhythm with punch-in zooms and matched colour.</p></div>
    <div class="card"><span class="n">03</span><b>Render</b>
      <p>Captions burned in, audio loudness-normalised, AAC 48 kHz — ready for Reels, TikTok and YouTube.</p></div>
  </div>
</main>

<footer>
  <span>StyleMatch — reference editor, local engine</span>
  <span class="version">UI v6 · Professional</span>
</footer>

<script>
const PRESETS=[
 {tag:'Talking head',name:'UGC Hook',desc:'Fast cuts, boxed captions.',glyph:'UGC',video:'/examples/ugc-hook.mp4',
  bg:'linear-gradient(160deg,#3a2b12,#14100a 70%)',format:'9:16',intensity:'fast',caption:'bottom'},
 {tag:'Explainer',name:'Kinetic Stomp',desc:'Big centre hook text, hard rhythm.',glyph:'GO!',video:'/examples/kinetic-stomp.mp4',
  bg:'linear-gradient(160deg,#2b1a5e,#0d0a1f 70%)',format:'9:16',intensity:'fast',caption:'center'},
 {tag:'Cinematic',name:'Cinema Cut',desc:'Calm shots, minimal subtitles.',glyph:'16:9',video:'/examples/cinema-cut.mp4',
  bg:'linear-gradient(160deg,#0e2a33,#081114 70%)',format:'16:9',intensity:'calm',caption:'minimal'},
 {tag:'Explainer',name:'SaaS Explainer',desc:'Clear pacing, centre captions.',glyph:'SaaS',video:'/examples/saas-explainer.mp4',
  bg:'linear-gradient(160deg,#123524,#08130d 70%)',format:'9:16',intensity:'match',caption:'center'},
 {tag:'Stickman',name:'Story Beat',desc:'Story pacing, readable captions.',glyph:'✎',video:'/examples/story-beat.mp4',
  bg:'linear-gradient(160deg,#333,#111 70%)',format:'9:16',intensity:'calm',caption:'bottom'},
 {tag:'Pure copy',name:'Exact Match',desc:'Only the reference rhythm.',glyph:'=',video:'/examples/exact-match.mp4',
  bg:'linear-gradient(160deg,#3d4205,#141603 70%)',format:'9:16',intensity:'match',caption:'bottom'},
];
const tilesEl=document.getElementById('tiles');
PRESETS.forEach((p,i)=>{
  const b=document.createElement('button');
  b.type='button';b.className='tile'+(i===5?' sel':'');
  b.innerHTML='<div class="poster" style="background:'+p.bg+'">'+
    '<span class="ptag">'+p.tag+'</span><span class="check">✓</span>'+
    '<video src="'+p.video+'" autoplay muted loop playsinline preload="auto"></video>'+
        '<div class="glyph display">'+p.glyph+'</div></div>'+
    '<b>'+p.name+'</b><p>'+p.desc+'</p>';
  b.onclick=()=>{
    document.querySelectorAll('.tile').forEach(x=>x.classList.remove('sel'));
    b.classList.add('sel');
    setSeg('seg-format','f-format',p.format);
    setSeg('seg-intensity','f-intensity',p.intensity);
    setSeg('seg-caption','f-caption',p.caption);
    document.getElementById('create').scrollIntoView({behavior:'smooth'});
  };
  tilesEl.appendChild(b);
});

const SEGS=[
 ['seg-format','f-format',[['9:16','9:16'],['4:5','4:5'],['1:1','1:1'],['16:9','16:9']]],
 ['seg-intensity','f-intensity',[['calm','Calm'],['match','Match'],['fast','Fast']]],
 ['seg-caption','f-caption',[['bottom','UGC box'],['center','Hook'],['minimal','Cinema']]],
];
SEGS.forEach(([segId,fieldId,opts])=>{
  const wrap=document.getElementById(segId);
  opts.forEach(([v,label])=>{
    const b=document.createElement('button');
    b.type='button';b.className='chip';b.dataset.v=v;b.textContent=label;
    b.onclick=()=>setSeg(segId,fieldId,v);
    wrap.appendChild(b);
  });
  setSeg(segId,fieldId,document.getElementById(fieldId).value);
});
function setSeg(segId,fieldId,value){
  document.getElementById(fieldId).value=value;
  document.querySelectorAll('#'+segId+' .chip').forEach(btn=>
    btn.classList.toggle('sel',btn.dataset.v===value));
}
[['chip-silence','f-silence'],['chip-duration','f-duration']].forEach(([chipId,fieldId])=>{
  const chip=document.getElementById(chipId), field=document.getElementById(fieldId);
  chip.onclick=()=>{
    const on=field.value!=='on';
    field.value=on?'on':'';
    chip.classList.toggle('sel',on);
  };
});

function wireDrop(id,badgeId){
  const box=document.getElementById(id), input=box.querySelector('input[type=file]'),
        badge=document.getElementById(badgeId);
  box.addEventListener('click',()=>input.click());
  input.addEventListener('change',()=>{
    const file=input.files[0]; if(!file) return;
    box.querySelectorAll('video,.filetag').forEach(n=>n.remove());
    const v=document.createElement('video');
    v.src=URL.createObjectURL(file); v.muted=true; v.loop=true; v.playsInline=true;
    box.addEventListener('mouseenter',()=>v.play());
    box.addEventListener('mouseleave',()=>v.pause());
    const tag=document.createElement('div'); tag.className='filetag';
    tag.textContent=file.name+' · '+(file.size/1048576).toFixed(1)+' MB — hover to preview';
    box.append(v,tag);
    badge.textContent='Ready'; badge.classList.add('on');
  });
  ['dragover','dragenter'].forEach(e=>box.addEventListener(e,ev=>{ev.preventDefault();box.classList.add('over')}));
  ['dragleave','drop'].forEach(e=>box.addEventListener(e,ev=>{ev.preventDefault();box.classList.remove('over')}));
  box.addEventListener('drop',ev=>{
    const f=ev.dataTransfer.files[0];
    if(f){const dt=new DataTransfer();dt.items.add(f);input.files=dt.files;
          input.dispatchEvent(new Event('change'));}
  });
}
wireDrop('drop-insp','badge-insp'); wireDrop('drop-raw','badge-raw');

const urlInput=document.getElementById('insp-url'), plat=document.getElementById('plat'),
      badgeInsp=document.getElementById('badge-insp');
urlInput.addEventListener('input',()=>{
  const u=urlInput.value.trim().toLowerCase();
  let name='';
  if(u.includes('youtube')||u.includes('youtu.be')) name='YouTube';
  else if(u.includes('tiktok')) name='TikTok';
  else if(u.includes('instagram')) name='Instagram';
  else if(/\.(mp4|mov|webm|m4v)(\?|$)/.test(u)) name='Direct video';
  else if(u) name='Link';
  plat.textContent=name; plat.style.display=name?'block':'none';
  if(u){badgeInsp.textContent='Link set';badgeInsp.classList.add('on');}
  else{badgeInsp.textContent='Needed';badgeInsp.classList.remove('on');}
});

const form=document.getElementById('form'), go=document.getElementById('go'),
      statusBox=document.getElementById('status'), result=document.getElementById('result');
let stepTimer=null;

form.addEventListener('submit',async ev=>{
  ev.preventDefault();
  const fd=new FormData(form);
  const raw=fd.get('raw'), insp=fd.get('inspiration'), url=(fd.get('inspiration_url')||'').trim();
  if(!raw||!raw.name) return showError('Add your raw video first (step 2).');
  if((!insp||!insp.name)&&!url) return showError('Paste a reference link or upload the reference video (step 1).');
  if(!insp||!insp.name) fd.delete('inspiration');
  if(!fd.get('remove_silence')) fd.delete('remove_silence');
  if(!fd.get('match_duration')) fd.delete('match_duration');

  go.disabled=true; go.textContent='Generating…';
  result.style.display='none';
  const stages=['Analysing reference cuts','Removing silences','Cutting on the rhythm','Burning captions','Rendering MP4'];
  statusBox.className='work';
  statusBox.innerHTML='Generating your edit — long videos take a few minutes, keep this tab open.'+
    '<div class="steps">'+stages.map((s,i)=>'<span'+(i===0?' class="on"':'')+'>'+s+'</span>').join('')+'</div>'+
    '<div class="bar"><i></i></div>';
  statusBox.scrollIntoView({behavior:'smooth',block:'center'});
  let stage=0;
  stepTimer=setInterval(()=>{
    stage=Math.min(stage+1,stages.length-1);
    statusBox.querySelectorAll('.steps span').forEach((s,i)=>s.classList.toggle('on',i<=stage));
  },6000);

  try{
    const res=await fetch('/api/edit',{method:'POST',body:fd});
    const data=await res.json();
    if(!res.ok||data.error) throw new Error(data.error||'Something went wrong.');
    showResult(data);
    statusBox.style.display='none'; statusBox.className='';
  }catch(err){ showError(err.message); }
  finally{
    clearInterval(stepTimer);
    go.disabled=false; go.textContent='Generate ✦';
  }
});
function showError(msg){ statusBox.className='err'; statusBox.textContent=msg;
  statusBox.scrollIntoView({behavior:'smooth',block:'center'}); }

function showResult(data){
  const r=data.report,i=r.inspiration,e=r.edit;
  document.getElementById('player').src=data.output_url;
  document.getElementById('download').href=data.output_url;
  document.getElementById('result-sub').textContent=
    e.segments+' shots · '+e.output_duration+'s · '+e.output_size+
    (e.removed_silence_seconds>0?' · '+e.removed_silence_seconds+'s of silence removed':'')+
    ' · AAC 48 kHz';
  const stats=[
    [i.cuts.length,'cuts in reference'],
    [i.avg_shot+'s','avg reference shot'],
    [i.cuts_per_minute,'cuts / minute'],
    [e.segments,'shots in your edit'],
    [e.output_duration+'s','your video length'],
    [e.captions_burned?'Yes':'No','captions burned'],
  ];
  document.getElementById('stats').innerHTML=stats.map(s=>
    '<div class="stat"><div class="v">'+s[0]+'</div><div class="k">'+s[1]+'</div></div>').join('');
  const total=e.segment_lengths.reduce((a,b)=>a+b,0)||1;
  document.getElementById('timeline').innerHTML=e.segment_lengths.map(s=>
    '<div style="flex:'+(s/total)+'"><span>'+s+'s</span></div>').join('');
  document.getElementById('plan').textContent=
    'Reference shots: '+i.shot_lengths.join('s · ')+'s    |    Your edit: '+e.segment_lengths.join('s · ')+'s';
  result.style.display='block';
  result.scrollIntoView({behavior:'smooth'});
}
</script>
<script>
/* V5 motion: split headline, 3D tilt, scroll reveal, magnetic button */
(function(){
  const h1=document.querySelector('h1');
  if(h1){
    const parts=[['Edit',0],['like',1]];
    h1.innerHTML='<span class="word"><span style="animation-delay:.05s">Edit</span></span> '+
      '<span class="word"><span style="animation-delay:.16s">like</span></span><br>'+
      '<span class="word"><span style="animation-delay:.27s">the</span></span> '+
      '<span class="word"><span class="lime" style="animation-delay:.38s">reference.</span></span>';
  }
  const comp=document.querySelector('.composer');
  if(comp && matchMedia('(pointer:fine)').matches){
    comp.addEventListener('mousemove',e=>{
      const r=comp.getBoundingClientRect();
      const x=(e.clientX-r.left)/r.width-.5, y=(e.clientY-r.top)/r.height-.5;
      comp.style.transform='perspective(1400px) rotateY('+(x*5)+'deg) rotateX('+(-y*5)+'deg)';
    });
    comp.addEventListener('mouseleave',()=>{comp.style.transform='';});
    comp.style.transition='transform .5s cubic-bezier(.16,1,.3,1)';
  }
  const io=('IntersectionObserver' in window)?new IntersectionObserver(es=>es.forEach(e=>{
    if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}
  }),{threshold:.14}):null;
  document.querySelectorAll('.reveal,.tile,.how .card').forEach((el,i)=>{
    el.classList.add('reveal'); el.style.transitionDelay=(i%6*70)+'ms'; io?io.observe(el):el.classList.add('in');
  });
  const gen=document.getElementById('go');
  if(gen && matchMedia('(pointer:fine)').matches){
    gen.addEventListener('mousemove',e=>{
      const r=gen.getBoundingClientRect();
      gen.style.transform='translate('+((e.clientX-r.left-r.width/2)*.18)+'px,'+
        ((e.clientY-r.top-r.height/2)*.28)+'px)';
    });
    gen.addEventListener('mouseleave',()=>{gen.style.transform='';});
  }
})();
</script>
</body>
</html>
"""
