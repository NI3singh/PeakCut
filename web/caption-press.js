(function () {
  const SC = (window.SCENES = window.SCENES || {});
  const R = window.RIG;
  const { C, E, P, mix, fig, inkFill, rr, ln, text, breathe, pulse, lp, seg, sparks, tickBadge, words } = R;
  const HOME = -150;
  const FRAMES = [-48, 22, 92];

  function frame(g, x, k) {
    rr(g, x - 24, -136, 48, 84, 4);
    inkFill(g, C.paper, 1.3);
    rr(g, x - 19, -108, 38, 24, 2);
    inkFill(g, C.sky, 1, C.faint);
    ln(g, x - 15, -89, x - 3, -102, 1.5, C.muted);
    ln(g, x - 3, -102, x + 12, -88, 1.5, C.muted);
    if (k > 0.01) {
      g.save();
      g.globalAlpha *= Math.min(1, k);
      text(g, 'THE HOOK', x, -120, 7, C.umber);
      rr(g, x - 20, -80, 40, 17, 3);
      inkFill(g, C.butter, 1, C.umber);
      text(g, 'GREAT!', x, -68.5, 8.5, C.umber);
      g.restore();
    } else {
      words(g, x - 17, -72, 34, 3 + x, C.faint, 2);
    }
  }

  function press(g, x, a) {
    if (a <= 0.01) {
      return;
    }
    g.save();
    g.globalAlpha *= a;
    ln(g, x, -151, x, -102, 4, C.steel);
    rr(g, x - 22, -105, 44, 10, 3);
    inkFill(g, C.butterHi, 1.4, C.umber);
    text(g, 'STYLE', x, -98, 7.5, C.umber);
    g.restore();
  }

  SC['peakcut-caption-press'] = {
    dur: 6.2,
    width: 380,
    label: 'A stick figure pulls a lever and a caption press gives three clips the same hook and highlighted caption style.',
    draw(g, S) {
      const T = S.on ? S.u * this.dur : -1;
      const t = S.t;
      const fade = T < 0 ? 0 : 1 - seg(T, this.dur - 0.45, this.dur);
      const pull = T < 0 ? 0 : E.soft(seg(T, 0.35, 0.65)) * (1 - E.soft(seg(T, 0.95, 1.25)));
      const grip = T < 0 ? 0 : E.soft(seg(T, 0.15, 0.4)) * (1 - E.soft(seg(T, 1.05, 1.35)));
      const wait = T < 0 ? 0 : E.soft(seg(T, 1.05, 1.35)) * (1 - E.soft(seg(T, 3.65, 3.95)));
      const cheer = T < 0 ? 0 : E.back(seg(T, 3.9, 4.3)) * (1 - E.soft(seg(T, 4.8, 5.2)));
      const stampA = T < 0 ? 0 : E.soft(seg(T, 0.85, 1.1)) * (1 - E.soft(seg(T, 3.55, 3.9)));
      const stampX = -48 + 140 * E.soft(seg(T, 1.05, 3.45));
      const knob = [-118, -73 + pull * 18];
      let pose = breathe(P({ hF: [12, -60], hB: [-4, -52] }), t);
      if (T < 0) {
        pose = mix(pose, P({ hF: [10, -96], head: [7, -116], hB: [-4, -54] }), pulse(t, 6.2, 2.4, 2));
      } else {
        pose = mix(pose, P({ hF: lp(knob, HOME, 0, 1), hB: [-4, -54], head: [9, -114], chest: [3, -90] }), grip);
        pose = mix(pose, P({ hF: [10, -96], head: [7, -116], hB: [-4, -54] }), wait);
        pose = mix(pose, P({ hF: [14, -132], hB: [-10, -130], head: [3, -118] }), cheer);
      }

      ln(g, -80, -150, -80, 0, 2.2);
      ln(g, 126, -150, 126, 0, 2.2);
      rr(g, -85, -157, 216, 9, 3);
      inkFill(g, C.steel, 1.4);
      text(g, 'ONE STYLE', 23, -150, 8, C.muted);
      ln(g, -112, -38, -112, 0, 2.2);
      ln(g, -112, -42, knob[0], knob[1], 3, C.woodDk);
      rr(g, knob[0] - 5, knob[1] - 5, 10, 10, 4);
      inkFill(g, pull > 0.4 ? C.butterHi : C.butter, 1.3, C.umber);
      FRAMES.forEach((x, i) => frame(g, x, T < 0 ? 0 : seg(T, 1.25 + i * 0.72, 1.55 + i * 0.72) * fade));
      press(g, stampX, stampA);
      fig(g, pose, HOME, 0, { wave: S.wave, wt: S.wt });
      tickBadge(g, 139, -157, T < 0 ? 0 : seg(T, 3.35, 3.7) * fade, 7);
      sparks(g, 93, -151, seg(T, 3.35, 4.0), 17, 7, C.umber);
    },
  };
})();
