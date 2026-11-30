(function () {
  const SC = (window.SCENES = window.SCENES || {});
  const R = window.RIG;
  const { C, E, P, mix, fig, inkFill, rr, ln, text, breathe, pulse, lp, seg, sparks, tickBadge, words } = R;
  const HOME = -155;
  const BOTS = [-42, 48];
  const DESKS = [-42, 48];

  function desk(g, x) {
    ln(g, x - 28, -46, x - 31, 0, 2);
    ln(g, x + 28, -46, x + 31, 0, 2);
    rr(g, x - 32, -51, 64, 6, 2);
    inkFill(g, C.wood, 1.4);
    rr(g, x - 19, -57, 38, 6, 1.5);
    inkFill(g, C.steel, 1.1);
    for (let i = 0; i < 4; i++) {
      ln(g, x - 14 + i * 9, -54, x - 10 + i * 9, -54, 1, C.muted);
    }
  }

  function clip(g, k) {
    rr(g, 105, -137, 54, 92, 5);
    inkFill(g, C.paper, 1.3, C.faint);
    if (k <= 0.01) {
      text(g, 'clip', 132, -88, 9, C.faint);
      return;
    }
    g.save();
    g.translate(132, -91);
    g.scale(k, k);
    rr(g, -27, -46, 54, 92, 5);
    inkFill(g, C.paper, 1.5);
    rr(g, -21, -39, 42, 48, 3);
    inkFill(g, C.butterSoft, 1.1, C.umber);
    words(g, -16, -28, 32, 4, C.umber, 1.8);
    words(g, -16, -19, 25, 7, C.umber, 1.8);
    rr(g, -21, 15, 42, 16, 3);
    inkFill(g, C.butter, 1.1, C.umber);
    text(g, 'CLIP', 0, 26, 9, C.umber);
    g.restore();
    tickBadge(g, 157, -139, k, 7);
  }

  SC['peakcut-two-judges'] = {
    dur: 6,
    width: 400,
    label: 'Two AI judges separately check the words and the reaction, then agree to make a clip.',
    draw(g, S) {
      const T = S.on ? S.u * this.dur : -1;
      const t = S.t;
      const fade = T < 0 ? 0 : 1 - seg(T, this.dur - 0.45, this.dur);
      const pull = T < 0 ? 0 : E.soft(seg(T, 0.35, 0.65)) * (1 - E.soft(seg(T, 0.95, 1.25)));
      const grip = T < 0 ? 0 : E.soft(seg(T, 0.15, 0.4)) * (1 - E.soft(seg(T, 1.05, 1.35)));
      const wait = T < 0 ? 0 : E.soft(seg(T, 1.1, 1.4)) * (1 - E.soft(seg(T, 3.0, 3.3)));
      const cheer = T < 0 ? 0 : E.back(seg(T, 3.25, 3.65)) * (1 - E.soft(seg(T, 4.25, 4.65)));
      const wordK = T < 0 ? 0 : seg(T, 1.55, 1.85) * fade;
      const reactionK = T < 0 ? 0 : seg(T, 2.4, 2.7) * fade;
      const clipK = T < 0 ? 0 : E.back(seg(T, 2.95, 3.35)) * fade;
      const knob = [-123, -72 + pull * 18];
      let pose = breathe(P({ hF: [12, -60], hB: [-4, -52] }), t);
      if (T < 0) {
        pose = mix(pose, P({ hF: [10, -96], head: [7, -116], hB: [-4, -54] }), pulse(t, 5.8, 2, 2));
      } else {
        pose = mix(pose, P({ hF: lp(knob, HOME, 0, 1), hB: [-4, -54], head: [9, -114], chest: [3, -90] }), grip);
        pose = mix(pose, P({ hF: [10, -96], head: [7, -116], hB: [-4, -54] }), wait);
        pose = mix(pose, P({ hF: [14, -132], hB: [-10, -130], head: [3, -118] }), cheer);
      }

      ln(g, -130, -38, -130, 0, 2.2);
      ln(g, -130, -42, knob[0], knob[1], 3, C.woodDk);
      rr(g, knob[0] - 5, knob[1] - 5, 10, 10, 4);
      inkFill(g, pull > 0.4 ? C.butterHi : C.butter, 1.3, C.umber);
      DESKS.forEach(desk.bind(null, g));
      clip(g, clipK);
      fig(g, pose, HOME, 0, { wave: S.wave, wt: S.wt });
      text(g, 'you', HOME, 16, 8.5, C.muted);

      BOTS.forEach((x, i) => {
        const done = i === 0 ? wordK : reactionK;
        const work = T < 0 ? pulse(t, 6 + i, 1 + i, 1.4) * 0.35 : E.soft(seg(T, 0.95 + i * 0.85, 1.2 + i * 0.85)) * (1 - E.soft(seg(T, 1.65 + i * 0.85, 1.9 + i * 0.85)));
        const bob = Math.sin(t * 20 + i) * 2 * work;
        const keyF = lp([x + 20, -58 + bob], x, 0, 1);
        const keyB = lp([x + 6, -58 - bob], x, 0, 1);
        const botPose = breathe(P({ hF: keyF, hB: keyB, head: [5, -116], chest: [3, -90] }), t + i);
        const thinking = T < 0 ? 0 : seg(T, 0.85 + i * 0.85, 1.0 + i * 0.85) * (1 - seg(T, 1.45 + i * 0.85, 1.6 + i * 0.85));
        if (thinking > 0.01) {
          g.save();
          g.globalAlpha *= thinking;
          text(g, '…', x, -139, 12, C.muted);
          g.restore();
        }
        fig(g, botPose, x, 0, {
          sx: 1,
          ink: i === 0 ? '#d97757' : '#3d7a8c',
          far: i === 0 ? '#e8b7a3' : '#a9c9d1',
          bot: {
            col: i === 0 ? '#d97757' : '#3d7a8c',
            dark: i === 0 ? '#a8553a' : '#2a5866',
            glow: work,
            blink: pulse(t, 4.3 + i, 1.2, 0.15) > 0.5,
            happy: done > 0.5,
          },
        });
        text(g, i === 0 ? 'words' : 'reaction', x, 16, 8.5, C.muted);
        tickBadge(g, x, -148, done, 7);
      });
      sparks(g, 132, -145, seg(T, 3.0, 3.7), 16, 7, C.umber);
    },
  };
})();
