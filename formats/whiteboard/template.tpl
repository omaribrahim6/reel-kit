<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face { font-family: "Montserrat"; src: url("assets/fonts/Montserrat.ttf"); font-weight: 100 900; }
      @font-face { font-family: "Virgil"; src: url("assets/fonts/Virgil.woff2"); }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
      #root { position: relative; width: 1080px; height: 1920px; font-family: "Montserrat", sans-serif; }
      #aroll { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 0; }
      .scene { position: absolute; inset: 0; z-index: 2; }
      .in { position: absolute; inset: 0; overflow: visible; }
      .in > .pop { position: absolute; }
      .wb { background: #F8F8F1; font-family: "Virgil"; color: #222; }
      .dark { background: #121114; color: #fff; }
      .ghbg { background: #0d1117; }

      .bignum, .mono, .arrow, .hl, .wb-title, .wb-note, .stamp, .board { left: 0; right: 0; margin: 0 auto; text-align: center; width: fit-content; }
      .photo { object-fit: cover; border: 14px solid #fff; border-radius: 6px; box-shadow: 0 18px 50px rgba(0,0,0,.55); }
      .bignum { font-size: 150px; font-weight: 900; color: #fff; -webkit-text-stroke: 12px #000; paint-order: stroke fill; }
      .tag { background: #F5D90A; color: #111; font-weight: 800; font-size: 46px; padding: 12px 26px; border-radius: 6px; box-shadow: 0 10px 30px rgba(0,0,0,.4); white-space: nowrap; }
      .mono { font-size: 130px; font-weight: 800; letter-spacing: -2px; }
      .arrow { font-size: 110px; color: #F5D90A; }
      .hl span { display: inline-block; background: #F5D90A; color: #111; font-weight: 900; font-size: 120px; padding: 6px 34px; transform: rotate(-2deg); }
      .wb-title { font-size: 84px; color: #222; }
      .wb-note { font-size: 64px; color: #3A7BD5; }
      .chat { left: 70px; right: 70px; height: 170px; border: 6px solid #222; border-radius: 40px; background: #fff; font-size: 70px; display: flex; align-items: center; padding: 0 44px; justify-content: space-between; }
      .chat i { font-style: normal; display: inline-block; white-space: pre; }
      .chat b { width: 100px; height: 100px; border-radius: 50%; background: #E8A33A; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 60px; }
      .grid { position: absolute; left: 50px; right: 50px; top: 330px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; }
      .tile { height: 260px; border-radius: 22px; background: linear-gradient(135deg, #7b2ff7, #c026d3 55%, #f472b6); padding: 26px; color: #fff; display: flex; flex-direction: column; justify-content: space-between; }
      .tile b { font-size: 34px; font-weight: 800; line-height: 1.1; }
      .tile i { font-style: normal; font-size: 22px; background: rgba(255,255,255,.25); border-radius: 30px; padding: 8px 16px; width: fit-content; }
      .stamp { font-size: 110px; font-weight: 900; color: #fff; background: #D02A2A; padding: 10px 40px; border: 8px solid #fff; border-radius: 10px; }
      .wb .stamp { background: #fff; color: #D02A2A; border-color: #D02A2A; font-family: "Virgil"; }
      .box { height: 220px; border: 7px solid #222; border-radius: 22px; font-size: 84px; display: flex; align-items: center; justify-content: center; background: #fff; }
      .chip { border: 6px solid; border-radius: 60px; padding: 18px 40px; font-size: 60px; background: #fff; white-space: nowrap; }
      .row { left: 90px; right: 60px; font-size: 64px; line-height: 1.2; }
      .ell { overflow: visible; }
      .laptop { width: 450px; height: 420px; border: 7px solid; border-radius: 20px; background: #fff; padding: 30px; display: flex; flex-direction: column; gap: 24px; }
      .laptop b { font-size: 80px; font-weight: 400; }
      .laptop i { font-style: normal; font-size: 46px; line-height: 1.3; }
      .x { font-size: 150px; color: #D02A2A; }
      .board { font-size: 70px; color: #fff; background: #2E9E4F; padding: 24px 40px; border-radius: 18px; }
      .gh { position: absolute; left: 40px; right: 40px; top: 330px; font-family: -apple-system, "Segoe UI", sans-serif; color: #e6edf3; }
      .ghtitle { font-size: 66px; font-weight: 600; margin-bottom: 14px; }
      .ghtitle span { color: #8b949e; font-weight: 400; }
      .ghstats { font-size: 38px; color: #8b949e; padding-bottom: 26px; border-bottom: 2px solid #30363d; margin-bottom: 26px; }
      .ghstats b { color: #3fb950; }
      .post { font-size: 38px; line-height: 1.35; border: 2px solid #30363d; border-radius: 14px; padding: 22px 26px; margin-bottom: 20px; background: #161b22; }
      .post u { text-decoration: none; font-weight: 700; color: #e6edf3; }
      .post mark { background: #F5D90A; color: #111; font-weight: 700; padding: 0 6px; }
      .card { left: 60px; right: 60px; background: #fff; border-radius: 28px; padding: 34px; display: flex; align-items: center; gap: 30px; box-shadow: 0 20px 60px rgba(0,0,0,.5); }
      .card .av { width: 140px; height: 140px; border-radius: 50%; background: linear-gradient(135deg, #f58529, #dd2a7b, #8134af); color: #fff; font-size: 70px; font-weight: 800; display: flex; align-items: center; justify-content: center; flex: none; }
      .card b { display: block; font-size: 54px; color: #111; }
      .card i { font-style: normal; font-size: 40px; color: #666; }
      .card .fol { margin-left: auto; background: #0095f6; color: #fff; font-weight: 700; font-size: 36px; padding: 16px 30px; border-radius: 14px; }
      .browser { left: 40px; right: 40px; background: #fff; border-radius: 22px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,.55); }
      .browser .bar, .term .bar { height: 64px; background: #e9e9ee; color: #555; font-size: 30px; display: flex; align-items: center; padding-left: 30px; font-family: "Segoe UI", sans-serif; }
      .browser .shot { position: absolute; top: 64px; left: 0; right: 0; bottom: 0; overflow: hidden; }
      .browser .shot img { position: absolute; left: 0; top: 0; }
      .term { left: 40px; right: 40px; background: #0b0b0e; border-radius: 22px; overflow: hidden; border: 2px solid #333; padding-bottom: 30px; }
      .term .bar { background: #1d1d22; color: #aaa; }
      .term p { font-family: Consolas, monospace; font-size: 40px; color: #ddd; padding: 22px 34px 0; }

      .label { position: absolute; top: 200px; left: 0; right: 0; margin: 0 auto; width: fit-content; background: #fff; color: #000; font-weight: 500; font-size: 54px; padding: 14px 32px; z-index: 5; box-shadow: 0 6px 20px rgba(0,0,0,.25); }
      .label b { font-weight: 800; margin-right: 14px; }
      #caps { position: absolute; inset: 0; z-index: 10; pointer-events: none; }
      .cap { position: absolute; left: 0; right: 0; top: 1360px; padding: 0 70px; text-align: center; color: #fff; font-weight: 800; line-height: 1.1;
             -webkit-text-stroke: 12px #000; paint-order: stroke fill; text-shadow: 0 7px 0 rgba(0,0,0,.6); opacity: 0; visibility: hidden; }
      .cap span { display: inline-block; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%DUR%" data-width="1080" data-height="1920">
      <video id="aroll" class="clip" src="assets/cut.mp4" data-start="0" data-duration="%DUR%" data-track-index="0" data-has-audio="true"></video>
%SCENES%
%LABELS%
      <div id="caps" class="clip" data-start="0" data-duration="%DUR%" data-track-index="3" data-track-kind="captions" data-layout-allow-overlap>
%CAPS%
      </div>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      function enter(sel, s) {
        document.querySelectorAll(sel + " [data-at]").forEach((el) => {
          const at = parseFloat(el.dataset.at), rot = parseFloat(el.dataset.rot || 0);
          tl.fromTo(el, { opacity: 0, scale: 0.6, rotation: 0 }, { opacity: 1, scale: 1, rotation: rot, duration: 0.26, ease: "back.out(1.8)" }, at);
        });
      }
      function cap(sel, s, e) {
        tl.set(sel, { opacity: 1, visibility: "visible" }, s);
        tl.fromTo(sel + " span", { scale: 0.85 }, { scale: 1, duration: 0.1, ease: "back.out(3)" }, s);
        tl.set(sel, { opacity: 0, visibility: "hidden" }, e);
      }
%JS%
%EXTRA_JS%
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
