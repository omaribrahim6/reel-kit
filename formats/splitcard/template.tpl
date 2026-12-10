<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <!-- Splitcard format (formats/splitcard/README.md). Driven by formats/splitcard/splitcard.py. -->
    <style>
      @font-face { font-family: "Inter"; src: url("assets/fonts/Inter.ttf"); font-weight: 100 900; }
      @font-face { font-family: "Silkscreen"; src: url("assets/fonts/Silkscreen-Bold.ttf"); font-weight: 700; }
      @font-face { font-family: "GeistPixel"; src: url("assets/fonts/GeistPixel-Square.ttf"); }
      @font-face { font-family: "Virgil"; src: url("assets/fonts/Virgil.woff2"); }
      @font-face { font-family: "GeistMono"; src: url("assets/fonts/GeistMono.ttf"); font-weight: 100 900; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
      #root { position: relative; width: 1080px; height: 1920px; font-family: "Inter", sans-serif; overflow: hidden;
              --blue: #3D8BEA; --ink: #111; --bg: #ECECEA; --line: rgba(0,0,0,.075); }
      /* Themes: light (grid), dark (dots), blue (blueprint), paper (warm grid). Pick to match the topic. */
      #root[data-theme="dark"] { --ink: #fff; --bg: #0c0c0e; }
      #root[data-theme="blue"] { --ink: #fff; --bg: #17406f; --line: rgba(255,255,255,.09); }
      #root[data-theme="paper"] { --bg: #e7dfd1; --line: rgba(60,40,10,.08); }

      #bg { position: absolute; inset: 0; background: var(--bg); z-index: 0; overflow: hidden; }
      #bg .plane { position: absolute; left: -1600px; width: 4280px; height: 1000px;
                   background-image: linear-gradient(var(--line) 2px, transparent 2px), linear-gradient(90deg, var(--line) 2px, transparent 2px);
                   background-size: 96px 96px; background-position: center; }
      #bg .ceil { bottom: 1000px; transform-origin: 50% 100%; transform: perspective(700px) rotateX(-62deg); }
      #bg .floor { top: 1000px; transform-origin: 50% 0%; transform: perspective(700px) rotateX(62deg); }
      #bg .flat { position: absolute; inset: 0; display: none;
                  background-image: linear-gradient(var(--line) 2px, transparent 2px), linear-gradient(90deg, var(--line) 2px, transparent 2px); background-size: 60px 60px; }
      #bg .dots { position: absolute; inset: 0; display: none; background: radial-gradient(rgba(255,255,255,.16) 2px, transparent 2.6px) 0 0 / 40px 40px; }
      #root[data-theme="dark"] #bg .plane, #root[data-theme="blue"] #bg .plane, #root[data-theme="paper"] #bg .plane { display: none; }
      #root[data-theme="dark"] #bg .dots { display: block; }
      #root[data-theme="blue"] #bg .flat, #root[data-theme="paper"] #bg .flat { display: block; }

      /* The runtime forces opacity 1 on timed clips, so moves/clips/hides go on this untimed wrapper */
      #arollwrap { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 1; transform-origin: 50% 0%; }
      #aroll { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }

      /* Frame skins on cards + face window. brackets: blue L corners. handles: thin selection box with square handles. */
      .brk { position: absolute; inset: -17px; pointer-events: none; }
      .brk b { position: absolute; width: 86px; height: 86px; border: 6px solid var(--blue); }
      .brk b:nth-child(1) { left: 0; top: 0; border-right: 0; border-bottom: 0; border-top-left-radius: 40px; }
      .brk b:nth-child(2) { right: 0; top: 0; border-left: 0; border-bottom: 0; border-top-right-radius: 40px; }
      .brk b:nth-child(3) { left: 0; bottom: 0; border-right: 0; border-top: 0; border-bottom-left-radius: 40px; }
      .brk b:nth-child(4) { right: 0; bottom: 0; border-left: 0; border-top: 0; border-bottom-right-radius: 40px; }
      #root[data-frame="handles"] .brk { inset: -8px; border: 2px solid #8a8a92; }
      #root[data-frame="handles"] .brk b, #root[data-frame="handles"] .brk::before, #root[data-frame="handles"] .brk::after {
        width: 16px; height: 16px; border: 2px solid #8a8a92; border-radius: 3px; background: #fff; }
      #root[data-frame="handles"] .brk b:nth-child(1) { left: -9px; top: -9px; }
      #root[data-frame="handles"] .brk b:nth-child(2) { right: -9px; top: -9px; }
      #root[data-frame="handles"] .brk b:nth-child(3) { left: -9px; bottom: -9px; }
      #root[data-frame="handles"] .brk b:nth-child(4) { right: -9px; bottom: -9px; }
      #root[data-frame="handles"] .brk::before, #root[data-frame="handles"] .brk::after { content: ""; position: absolute; top: calc(50% - 8px); }
      #root[data-frame="handles"] .brk::before { left: -9px; }
      #root[data-frame="handles"] .brk::after { right: -9px; }
      #facewin { position: absolute; left: 90px; top: 1160px; width: 900px; height: 900px; z-index: 2; display: none; }
      #root[data-mode="split"] #facewin { display: block; }

      /* Top zone: bottom edge at y=915 (split) or y=1235 (card mode, tall cards, no face) */
      .scene { position: absolute; inset: 0; z-index: 3; }
      .in { position: absolute; inset: 0; overflow: visible; }
      .in > .pop { position: absolute; }
      .zone { position: absolute; left: 90px; width: 900px; top: 110px; height: 805px; display: flex; flex-direction: column; justify-content: flex-end; align-items: center; gap: 34px; }
      .zone.tall { height: 1125px; }
      .sc-card { position: relative; width: 900px; background: #111114; color: #fff; border-radius: 30px; box-shadow: 0 24px 60px rgba(0,0,0,.18); }
      .sc-card.light { background: #fafafa; color: #111; }
      .sc-card .clip-in { position: relative; border-radius: 30px; overflow: hidden; height: 100%; }
      .sc-title { font-family: "GeistPixel"; font-size: 96px; color: var(--ink); line-height: 1; display: flex; align-items: center; gap: 24px; white-space: nowrap; }
      .sc-title.sm { font-size: 66px; }
      /* Geist Pixel ships one weight; a stroke in the text colour gives the bold title look */
      .sc-title, .sc-big, .sc-steps span, .sc-ba b { -webkit-text-stroke: 2.5px currentColor; letter-spacing: 1px; }
      .swap { display: inline-grid; }
      .swap > * { grid-area: 1 / 1; font-style: normal; }
      /* Counter pill: filled while in progress, outlined (.full) when complete */
      .count > i { font-family: "Inter"; font-weight: 700; font-size: 38px; border: 4px solid var(--ink); background: var(--ink); color: var(--bg); border-radius: 40px; padding: 4px 18px; letter-spacing: 0; -webkit-text-stroke: 0; }
      .count > i.full { background: transparent; color: var(--ink); }
      .sc-eyebrow { font-family: "Silkscreen"; font-size: 34px; letter-spacing: 10px; color: var(--ink); }
      .sc-big { font-family: "GeistPixel"; font-size: 128px; line-height: 1; }
      .sc-sub { font-size: 44px; color: #8d8d93; margin-top: 18px; }
      .sc-pad { padding: 70px 56px; }
      .sc-hl { font-family: "Silkscreen"; background: var(--blue); color: #fff; padding: 0 .14em; text-transform: uppercase; }
      #root[data-hl="pill"] .sc-hl { font-family: "Inter"; font-weight: 700; text-transform: none; border-radius: .22em; padding: 0 .2em; }
      .sc-mark { background-image: linear-gradient(var(--blue), var(--blue)); background-repeat: no-repeat; background-size: 0% 100%; color: inherit; -webkit-box-decoration-break: clone; box-decoration-break: clone; }
      .sc-steps { display: flex; background: #111114; border-radius: 60px; padding: 10px; gap: 6px; }
      .sc-steps span { font-family: "GeistPixel"; font-size: 46px; color: #77777d; padding: 16px 34px; border-radius: 50px; }
      .sc-steps span.done { color: #fff; }
      .sc-steps span.done::before { content: "\2713  "; }
      .sc-steps span.on { background: #fff; color: #111; }
      .sc-sticker { font-family: "Virgil"; font-size: 54px; color: #111; background: #fff; padding: 12px 26px 12px 18px; border-radius: 8px; box-shadow: 0 10px 28px rgba(0,0,0,.35); display: flex; align-items: center; gap: 16px; white-space: nowrap; }
      .sc-sticker::before { content: "\2713"; font-family: "Inter"; font-weight: 800; font-size: 34px; color: #fff; background: var(--blue); width: 52px; height: 52px; border-radius: 50%; display: flex; align-items: center; justify-content: center; }

      /* Checklist: rows dim until data-on (checked + outlined as current), then data-done (checked) */
      .sc-check { display: flex; flex-direction: column; gap: 8px; padding: 22px; }
      .sc-check > div { font-weight: 600; font-size: 54px; padding: 18px 24px; border-radius: 14px; display: flex; align-items: center; gap: 26px; color: #5d5d64; border: 3px solid transparent; }
      .sc-check > div::before { content: ""; width: 48px; height: 48px; border-radius: 50%; border: 4px solid #45454b; flex: none; font-size: 28px; font-weight: 800; display: flex; align-items: center; justify-content: center; }
      .sc-check > div[data-s] { color: #fff; }
      .sc-check > div[data-s]::before { content: "\2713"; border-color: var(--blue); background: var(--blue); color: #fff; }
      .sc-check > div[data-s="on"] { border-color: var(--blue); background: #1b1b20; }
      .sc-ba { display: grid; grid-template-columns: 1fr 1fr; height: 400px; }
      .sc-ba > div { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px; }
      .sc-ba > div + div { border-left: 3px solid #2a2a30; }
      .sc-ba small { font-family: "Silkscreen"; font-size: 30px; letter-spacing: 6px; color: #9a9aa0; }
      .sc-ba b { font-family: "GeistPixel"; font-size: 140px; line-height: 1; }
      .sc-ba i { font-style: normal; font-size: 40px; color: #9a9aa0; }
      .sc-ba .old b { text-decoration: line-through 10px; color: #77777d; }
      .sc-ba .new b, .sc-ba .new i { color: var(--blue); }
      .sc-shot { display: block; width: 100%; height: 100%; object-fit: cover; object-position: top; }
      [data-type] i { font-style: normal; }
      .sc-cursor { width: 64px; height: 64px; z-index: 6; filter: drop-shadow(0 4px 6px rgba(0,0,0,.4)); }

      /* T3 Code app mockup (agent composer + thread mockup): composer + thread */
      .t3 { background: #050505; color: #e9e9ec; border-radius: 30px; height: 100%; display: flex; flex-direction: column; font-size: 36px; }
      .t3-bar { height: 86px; display: flex; align-items: center; gap: 18px; padding: 0 34px; color: #8b8b93; font-size: 30px; border-bottom: 2px solid #17171b; flex: none; }
      .t3-bar b { color: #fff; font-weight: 600; }
      .t3-body { flex: 1; display: flex; flex-direction: column; justify-content: center; padding: 30px 40px; gap: 26px; overflow: hidden; }
      .t3-hero { font-size: 54px; font-weight: 600; text-align: center; color: #fff; letter-spacing: -1px; line-height: 1.15; }
      .t3-hero b { font-weight: 700; }
      .t3-comp { border: 2px solid #26262c; background: #0e0e11; border-radius: 26px; padding: 26px 28px 20px; display: flex; flex-direction: column; gap: 20px; }
      .t3-file { display: flex; align-items: center; gap: 18px; background: #18181d; border: 2px solid #26262c; border-radius: 16px; padding: 12px; width: fit-content; }
      .t3-file img { width: 84px; height: 84px; border-radius: 10px; object-fit: cover; }
      .t3-file b { display: block; font-size: 28px; font-weight: 600; color: #fff; }
      .t3-file .swap i { font-size: 24px; color: #8b8b93; }
      .t3-text { font-size: 40px; line-height: 1.35; color: #fff; min-height: 98px; }
      .t3-text.ph { color: #6c6c74; }
      .t3-row { display: flex; align-items: center; gap: 20px; color: #9d9da5; font-size: 28px; }
      .t3-row .model { margin-left: auto; color: #fff; font-weight: 600; }
      .t3-row .model::before { content: "\2733"; color: #d97757; margin-right: 10px; }
      .t3-send { width: 66px; height: 66px; border-radius: 50%; background: #3b3486; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700; }
      .t3-user { align-self: flex-end; max-width: 82%; background: #1c1c22; border-radius: 22px; padding: 20px 26px; font-size: 36px; line-height: 1.35; }
      .t3-say { font-size: 36px; line-height: 1.4; color: #dcdce0; }
      .t3-tool { display: flex; align-items: center; gap: 16px; font-family: "GeistMono", monospace; font-size: 32px; color: #9d9da5; background: #0e0e11; border: 3px solid #1d1d22; border-radius: 14px; padding: 18px 24px; white-space: nowrap; overflow: hidden; }
      .t3-user, .t3-say, .t3-tool { flex: none; }
      .t3-tool b { font-family: "Inter"; color: #fff; font-weight: 600; }
      .t3-tool::after { content: "\2026"; margin-left: auto; color: #6c6c74; }
      .t3-tool[data-s="on"] { border-color: var(--blue); }
      .t3-tool[data-s="done"]::after { content: "\2713"; color: #3fb950; font-family: "Inter"; font-weight: 800; }
      .t3-img { border-radius: 16px; overflow: hidden; border: 2px solid #26262c; height: 330px; flex: none; }

      /* Captions: split = big ink text between card and face; full = white on chest; card = under the tall card */
      #caps { position: absolute; inset: 0; z-index: 10; pointer-events: none; }
      .cap { position: absolute; left: 0; right: 0; top: 968px; height: 120px; padding: 0 60px; display: flex; align-items: center; justify-content: center;
             font-weight: 600; font-size: 84px; letter-spacing: -2px; color: var(--ink); white-space: nowrap; opacity: 0; visibility: hidden; }
      .cap span { display: inline-block; }
      .cap .sc-hl { letter-spacing: 0; font-size: .9em; line-height: 1.2; margin: 0 .12em; }
      #root[data-mode="card"] .cap { top: 1262px; }
      #root[data-mode="card"] #facewin { display: none; }
      #root[data-mode="full"] .cap, #root[data-mode="cta"] .cap { top: 1240px; font-size: 60px; font-weight: 500; letter-spacing: -1px; color: #fff; text-shadow: 0 3px 14px rgba(0,0,0,.55); }
      #root[data-mode="full"] .cap .sc-hl { text-shadow: none; }
      #root[data-mode="cta"] .cap { display: none; }
      .sc-cta { left: 0; right: 0; top: 1180px; text-align: center; line-height: 1.05; }
      .sc-cta em { display: block; font-family: "Virgil"; font-style: normal; font-size: 92px; color: #fff; text-shadow: 0 4px 16px rgba(0,0,0,.5); transform: rotate(-4deg); }
      .sc-cta .sc-hl { font-size: 100px; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%DUR%" data-width="1080" data-height="1920" data-mode="split" data-theme="light" data-frame="brackets" data-hl="pixel">
      <div id="bg"><div class="plane ceil"></div><div class="plane floor"></div><div class="flat"></div><div class="dots"></div></div>
      <div id="arollwrap"><video id="aroll" class="clip" src="assets/cut.mp4" data-start="0" data-duration="%DUR%" data-track-index="0" data-has-audio="true"></video></div>
      <div id="facewin"><div class="brk"><b></b><b></b><b></b><b></b></div></div>
%SCENES%
%LABELS%
      <div id="caps" class="clip" data-start="0" data-duration="%DUR%" data-track-index="3" data-track-kind="captions" data-layout-allow-overlap>
%CAPS%
      </div>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      // Everything below is a plain tween or set on the timeline (no callbacks), so any seek renders the same frame.
      function enter(sel, s) {
        const q = (a) => document.querySelectorAll(sel + " [" + a + "]");
        q("data-at").forEach((el) => {
          const at = parseFloat(el.dataset.at), rot = parseFloat(el.dataset.rot || 0);
          tl.fromTo(el, { opacity: 0, scale: 0.6, rotation: 0 }, { opacity: 1, scale: 1, rotation: rot, duration: 0.24, ease: "back.out(1.8)" }, at);
        });
        q("data-until").forEach((el) => tl.set(el, { opacity: 0, visibility: "hidden" }, parseFloat(el.dataset.until)));
        q("data-on").forEach((el) => tl.set(el, { attr: { "data-s": "on" } }, parseFloat(el.dataset.on)));
        q("data-done").forEach((el) => tl.set(el, { attr: { "data-s": "done" } }, parseFloat(el.dataset.done)));
        q("data-mark").forEach((el) => {
          const [a, b] = el.dataset.mark.split(":").map(Number);
          tl.fromTo(el, { backgroundSize: "0% 100%" }, { backgroundSize: "100% 100%", duration: b - a, ease: "none" }, a);
        });
        // Typing: chars are pre-split into <i> by splitcard.typed(); reveal one per step.
        q("data-type").forEach((el) => {
          const [a, b] = el.dataset.type.split(":").map(Number), chars = el.querySelectorAll("i");
          tl.fromTo(chars, { opacity: 0 }, { opacity: 1, duration: 0.001, stagger: (b - a) / Math.max(chars.length, 1) }, a);
        });
        // Cursor: data-move = [[t, x, y], ...] in frame px; starts at the first point (left/top), then glides
        // by transform (x/y offsets from it) into each point, arriving at t.
        q("data-move").forEach((el) => {
          const pts = JSON.parse(el.dataset.move), x0 = pts[0][1], y0 = pts[0][2];
          tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.15 }, pts[0][0]);
          for (let i = 1; i < pts.length; i++) {
            const d = Math.min(0.45, pts[i][0] - pts[i - 1][0]);
            tl.to(el, { x: pts[i][1] - x0, y: pts[i][2] - y0, duration: d, ease: "power2.inOut" }, pts[i][0] - d);
            tl.fromTo(el, { scale: 1 }, { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1 }, pts[i][0]);
          }
        });
        document.querySelectorAll(sel + " .sc-card").forEach((el) => {
          tl.from(el, { y: 40, opacity: 0, duration: 0.22, ease: "power2.out" }, s);
        });
      }
      function cap(sel, s, e) {
        tl.set(sel, { opacity: 1, visibility: "visible" }, s);
        tl.fromTo(sel + " span", { scale: 0.9, opacity: 0.35 }, { scale: 1, opacity: 1, duration: 0.1, ease: "back.out(3)" }, s);
        tl.set(sel, { opacity: 0, visibility: "hidden" }, e);
      }
%JS%
%EXTRA_JS%
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
