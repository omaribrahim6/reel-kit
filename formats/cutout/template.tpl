<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <!-- Cutout format (formats/cutout/README.md). Driven by formats/cutout/cutout.py. -->
    <style>
      @font-face { font-family: "Montserrat"; src: url("assets/fonts/Montserrat.ttf"); font-weight: 100 900; }
      @font-face { font-family: "Oswald"; src: url("assets/fonts/Oswald.ttf"); font-weight: 200 700; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
      #root { position: relative; width: 1080px; height: 1920px; font-family: "Montserrat", sans-serif; overflow: hidden; background: #000;
              --yellow: #FFE500; --green: #3ddc5b; }

      /* Layers: plate (original footage + audio) < scenes < cutout < overlays < captions */
      #plate { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 0; }
      /* Scenes = content behind the cutout. Overlays (titles, labels) come in through the labels layer, above it. */
      .scene { position: absolute; inset: 0; z-index: 1; }
      .clip:has(> .label) { position: absolute; inset: 0; z-index: 4; }
      .label { position: absolute; inset: 0; }
      .label > .pop { position: absolute; }
      /* The runtime forces opacity 1 on timed clips, so the cutout moves on this untimed wrapper */
      #personwrap { position: absolute; inset: 0; z-index: 3; transform-origin: 50% 100%; }
      #person { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }
      .in { position: absolute; inset: 0; overflow: hidden; }
      .in > .pop { position: absolute; }
      .bg { background: #000; }
      .bg.dim::after { content: ""; position: absolute; inset: 0; background: rgba(0,0,0,.42); pointer-events: none; }

      /* Full-bleed screenshot that pans/zooms on data-keys */
      .cx-shot { position: absolute; left: 0; top: 0; width: 1080px; transform-origin: 50% 0%; }
      .cx-shot img { display: block; width: 100%; }
      /* Highlighter over a screenshot region (multiply keeps the text readable) */
      .cx-hl { position: absolute; background: var(--yellow); mix-blend-mode: multiply; transform-origin: 0 50%; border-radius: 4px; }
      /* Spotlight: everything outside the box dims */
      .cx-spot { border-radius: 18px; box-shadow: 0 0 0 4000px rgba(0,0,0,.45); outline: 6px solid #fff; }

      .cx-faces { position: absolute; inset: 0; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; background: #6d6d72; }
      .cx-faces div { border: 3px solid rgba(255,255,255,.12); display: flex; align-items: center; justify-content: center; }
      .cx-faces img { width: 86%; aspect-ratio: 1; border-radius: 50%; object-fit: cover; filter: saturate(.85); }
      .cx-stack { position: absolute; left: 150px; right: 150px; top: 380px; display: flex; flex-direction: column; gap: 40px; }
      .cx-stack img { width: 100%; border-radius: 10px; box-shadow: 0 16px 40px rgba(0,0,0,.5); }

      .cx-title { left: 0; right: 0; top: 210px; display: flex; flex-direction: column; align-items: center; }
      .cx-title span { font-family: "Oswald"; font-weight: 500; font-size: 64px; line-height: 1.12; color: #fff; background: #0b0b0b; padding: 6px 26px; border-radius: 14px; margin-top: -8px; }
      .cx-head { left: 0; right: 0; top: 250px; text-align: center; font-family: "Oswald"; font-weight: 700; font-size: 100px; line-height: 1; color: var(--yellow); text-transform: uppercase; letter-spacing: 1px; }
      .cx-label { font-family: "Oswald"; font-weight: 700; font-size: 84px; line-height: 1; color: var(--yellow); text-transform: uppercase;
                  -webkit-text-stroke: 10px #000; paint-order: stroke fill; white-space: nowrap; }
      .cx-count { left: 0; right: 0; top: 760px; text-align: center; font-family: "Oswald"; font-weight: 700; line-height: .95; }
      .cx-count .swap { display: inline-grid; }
      .cx-count .swap > * { grid-area: 1 / 1; font-style: normal; }
      .cx-count b { display: block; font-size: 220px; color: var(--green); -webkit-text-stroke: 14px #000; paint-order: stroke fill; }
      .cx-count small { display: block; font-size: 84px; color: var(--yellow); -webkit-text-stroke: 10px #000; paint-order: stroke fill; }

      /* Captions: one word at a time on the chest; highlighted words go in a black box */
      #caps { position: absolute; inset: 0; z-index: 10; pointer-events: none; }
      .cap { position: absolute; left: 0; right: 0; top: 1420px; height: 130px; display: flex; align-items: center; justify-content: center;
             font-weight: 800; font-size: 80px; color: #fff; text-shadow: 0 4px 14px rgba(0,0,0,.75), 0 0 3px rgba(0,0,0,.6); opacity: 0; visibility: hidden; white-space: nowrap; }
      .cap span { display: inline-block; }
      .cap .box { font-family: "Oswald"; font-weight: 500; font-size: 96px; text-transform: uppercase; background: #0b0b0b; padding: 2px 30px; border-radius: 14px; text-shadow: none; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%DUR%" data-width="1080" data-height="1920">
      <video id="plate" class="clip" src="assets/cut.mp4" data-start="0" data-media-start="0" data-duration="%DUR%" data-track-index="0" data-has-audio="true"></video>
%SCENES%
      <div id="personwrap"><video id="person" class="clip" src="assets/cutout.webm" data-start="0" data-media-start="0" data-duration="%DUR%" data-track-index="4" muted></video></div>
%LABELS%
      <div id="caps" class="clip" data-start="0" data-duration="%DUR%" data-track-index="5" data-track-kind="captions" data-layout-allow-overlap>
%CAPS%
      </div>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      // Plain timeline tweens/sets only (no callbacks), so any seek renders the same frame.
      function enter(sel, s) {
        const q = (a) => document.querySelectorAll(sel + " [" + a + "]");
        q("data-at").forEach((el) => {
          const at = parseFloat(el.dataset.at);
          tl.fromTo(el, { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.2, ease: "back.out(2)" }, at);
        });
        q("data-until").forEach((el) => tl.set(el, { opacity: 0, visibility: "hidden" }, parseFloat(el.dataset.until)));
        // Highlighter sweep: data-sweep = "t0:t1"
        q("data-sweep").forEach((el) => {
          const [a, b] = el.dataset.sweep.split(":").map(Number);
          tl.fromTo(el, { scaleX: 0 }, { scaleX: 1, duration: b - a, ease: "none" }, a);
        });
        // Pan/zoom: data-keys = [[t, y, scale], ...]; glides into each key, arriving at t
        q("data-keys").forEach((el) => {
          const k = JSON.parse(el.dataset.keys);
          tl.set(el, { y: k[0][1], scale: k[0][2] }, s);
          for (let i = 1; i < k.length; i++) {
            const d = Math.min(0.6, k[i][0] - k[i - 1][0]);
            tl.to(el, { y: k[i][1], scale: k[i][2], duration: d, ease: "power2.inOut" }, k[i][0] - d);
          }
        });
      }
      function cap(sel, s, e) {
        tl.set(sel, { opacity: 1, visibility: "visible" }, s);
        tl.fromTo(sel + " span", { scale: 0.88 }, { scale: 1, duration: 0.08, ease: "back.out(3)" }, s);
        tl.set(sel, { opacity: 0, visibility: "hidden" }, e);
      }
%JS%
%EXTRA_JS%
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
