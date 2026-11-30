(function () {
  const SC = (window.SCENES = window.SCENES || {});
  const R = window.RIG;
  const { C, E, P, mix, fig, inkFill, rr, ln, circle, text, breathe, pulse, lp, seg, sparks, tickBadge, words } = R;
  const HOME = -95;

  function waveform(g, t, energy) {
    rr(g, -28, -113, 88, 48, 3);
    inkFill(g, '#2b2b2b', 1.2);
    for (let i = 0; i < 14; i++) {
      const h = 5 + Math.abs(Math.sin(t * 3.8 + i * 0.83)) * (13 + energy * 11);
      ln(g, -21 + i * 6, -89 - h / 2, -21 + i * 6, -89 + h / 2, 2.4, i % 4 === 0 ? C.butterHi : '#f4f4f4');
    }
  }

  function scissors(g, k) {
    const open = 5 * (1 - k);
    circle(g, 73, -66 - open, 3);
    inkFill(g, C.paper, 1.2);
    circle(g, 73, -56 + open, 3);
    inkFill(g, C.paper, 1.2);
    ln(g, 76, -64 - open, 88, -54 + k * 5, 1.8);
    ln(g, 76, -58 + open, 88, -68 - k * 5, 1.8);
  }

  function clip(g, k) {
    if (k <= 0.01) {
      return;
    }
    g.save();
    g.translate(121, -91);
    g.scale(k, k);
    rr(g, -25, -45, 50, 88, 5);
    inkFill(g, C.paper, 1.5);
    rr(g, -19, -37, 38, 43, 3);
    inkFill(g, C.butterSoft, 1.1, C.umber);
    words(g, -14, -26, 28, 8, C.umber, 1.8);
    words(g, -14, -17, 22, 5, C.umber, 1.8);
    rr(g, -19, 13, 38, 16, 3);
    inkFill(g, C.butter, 1, C.umber);
    text(g, 'READY', 0, 24, 8, C.umber);
    g.restore();
    tickBadge(g, 147, -137, k, 7);
  }

  SC['peakcut-live-clipping'] = {
    dur: 6,
    width: 380,
    label: 'A stick figure runs a live recorder which keeps recording while a finished vertical clip comes out.',
    draw(g, S) {
      const T = S.on ? S.u * this.dur : -1;
      const t = S.t;
      const fade = T < 0 ? 0 : 1 - seg(T, this.dur - 0.45, this.dur);
      const pull = T < 0 ? 0 : E.soft(seg(T, 0.35, 0.65)) * (1 - E.soft(seg(T, 0.95, 1.25)));
      const grip = T < 0 ? 0 : E.soft(seg(T, 0.15, 0.4)) * (1 - E.soft(seg(T, 1.05, 1.35)));
      const wait = T < 0 ? 0 : E.soft(seg(T, 1.05, 1.35)) * (1 - E.soft(seg(T, 2.8, 3.1)));
      const cheer = T < 0 ? 0 : E.back(seg(T, 3.05, 3.45)) * (1 - E.soft(seg(T, 4.15, 4.55)));
      const energy = T < 0 ? 0 : Math.sin(Math.PI * seg(T, 0.8, 3.0));
      const snip = T < 0 ? 0 : Math.sin(Math.PI * seg(T, 1.9, 2.35));
      const clipK = T < 0 ? 0 : E.back(seg(T, 2.45, 2.9)) * fade;
      const knob = [-62, -73 + pull * 18];
      let pose = breathe(P({ hF: [12, -60], hB: [-4, -52] }), t);
      if (T < 0) {
        pose = mix(pose, P({ hF: [10, -96], head: [7, -116], hB: [-4, -54] }), pulse(t, 5.6, 2, 2));
      } else {
        pose = mix(pose, P({ hF: lp(knob, HOME, 0, 1), hB: [-4, -54], head: [9, -114], chest: [3, -90] }), grip);
        pose = mix(pose, P({ hF: [10, -96], head: [7, -116], hB: [-4, -54] }), wait);
        pose = mix(pose, P({ hF: [14, -132], hB: [-10, -130], head: [3, -118] }), cheer);
      }

      ln(g, -33, -43, -38, 0, 2.2);
      ln(g, 65, -43, 70, 0, 2.2);
      rr(g, -45, -150, 125, 108, 6);
      inkFill(g, C.paper, 1.7);
      rr(g, -33, -141, 48, 18, 9);
      inkFill(g, C.redInk, 1, C.redInk);
      circle(g, -23, -132, 2.5 + Math.sin(t * 5) * 0.35);
      g.fillStyle = '#ffffff';
      g.fill();
      text(g, 'LIVE', -4, -128.5, 8.5, '#ffffff');
      text(g, 'recording', 67, -130, 8, C.muted, 'right');
      waveform(g, t, energy);
      ln(g, 80, -74, 91, -74, 3);
      scissors(g, snip);
      ln(g, -53, -38, -53, 0, 2.2);
      ln(g, -53, -42, knob[0], knob[1], 3, C.woodDk);
      rr(g, knob[0] - 5, knob[1] - 5, 10, 10, 4);
      inkFill(g, pull > 0.4 ? C.butterHi : C.butter, 1.3, C.umber);
      clip(g, clipK);
      fig(g, pose, HOME, 0, { wave: S.wave, wt: S.wt });
      sparks(g, 121, -145, seg(T, 2.55, 3.25), 16, 7, C.umber);
    },
  };
})();
