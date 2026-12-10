<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <!-- Editorial format (formats/editorial/README.md). Driven by tools/fx.py + formats/editorial/editorial.py. -->
    <style>
      @font-face { font-family: "Inter"; src: url("assets/fonts/Inter.ttf"); font-weight: 100 900; }
      @font-face { font-family: "Montserrat"; src: url("assets/fonts/Montserrat.ttf"); font-weight: 100 900; }
      @font-face { font-family: "InstrumentSerif"; src: url("assets/fonts/InstrumentSerif.ttf"); font-weight: 400; }
      @font-face { font-family: "GeistPixel"; src: url("assets/fonts/GeistPixel-Square.ttf"); }
      @font-face { font-family: "GeistMono"; src: url("assets/fonts/GeistMono.ttf"); font-weight: 100 900; }
      @font-face { font-family: "Oswald"; src: url("assets/fonts/Oswald.ttf"); font-weight: 200 700; }
      @font-face { font-family: "Virgil"; src: url("assets/fonts/Virgil.woff2"); }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
      #root { position: relative; width: 1080px; height: 1920px; font-family: "Inter", sans-serif; overflow: hidden; background: #000; }

      /* Untimed stage wrapper lets whip-pan / blur transitions move plate + behind + matte together cleanly */
      #stage { position: absolute; inset: 0; width: 1080px; height: 1920px; transform-origin: 50% 50%; }
      #plate { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 0; }
      #behind { position: absolute; inset: 0; z-index: 1; pointer-events: none; }
      #personwrap { position: absolute; inset: 0; z-index: 2; pointer-events: none; }
      .person-matte { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }
      #grades { position: absolute; inset: 0; z-index: 3; pointer-events: none; }
      #fg { position: absolute; inset: 0; z-index: 4; pointer-events: none; }

      /* Captions */
      #caps { position: absolute; inset: 0; z-index: 10; pointer-events: none; }
      .cap { position: absolute; left: 0; right: 0; top: 1360px; padding: 0 70px; text-align: center; color: #fff; font-weight: 800; line-height: 1.15;
             -webkit-text-stroke: 12px #000; paint-order: stroke fill; text-shadow: 0 7px 0 rgba(0,0,0,.6); opacity: 0; visibility: hidden; }
      .cap span { display: inline-block; }

      %FX_CSS%
    </style>
  </head>
  <body>
    %FX_SVG%
    <div id="root" data-composition-id="main" data-start="0" data-duration="%DUR%" data-width="1080" data-height="1920">
      <div id="stage">
        <video id="plate" class="clip" src="assets/cut.mp4" data-start="0" data-media-start="0" data-duration="%DUR%" data-track-index="0" data-has-audio="true"></video>
        <div id="behind">
%BEHIND%
        </div>
        <div id="personwrap">
%MATTES%
        </div>
        <div id="grades">
%GRADES%
        </div>
      </div>
      <div id="fg">
%FG%
      </div>
      <div id="caps" class="clip" data-start="0" data-duration="%DUR%" data-track-index="30" data-track-kind="captions" data-layout-allow-overlap>
%CAPS%
      </div>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      function cap(sel, s, e) {
        tl.set(sel, { opacity: 1, visibility: "visible" }, s);
        tl.fromTo(sel + " span", { scale: 0.92, opacity: 0.5 }, { scale: 1, opacity: 1, duration: 0.08, ease: "power2.out" }, s);
        tl.set(sel, { opacity: 0, visibility: "hidden" }, e);
      }
      %FX_JS%
      wireFx("#root");
%JS%
%EXTRA_JS%
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
