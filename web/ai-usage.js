(function () {
  const SC = (window.SCENES = window.SCENES || {});
  const R = window.RIG;
  const { C, E, P, mix, fig, inkFill, rr, ln, poly, text, breathe, pulse, lp, seg, sparks, tickBadge } = R;
  const HOME = -85;
  const ROWS = [['video', '12k'], ['live', '3k'], ['hook', '1k']];

  function receipt(g, k) {
    if (k <= 0.01) {
      return;
    }
    const w = 66;
    const h = 69;
    g.save();
    g.beginPath();
    g.rect(-17, -72, w + 2, h * k + 2);
    g.clip();
    poly(g, [[-17, -72], [49, -72], [49, -3], ...Array.from({ length: 8 }, (_, i) => [49 - (i + 1) * (w / 8), -3 - (i % 2 ? 0 : 2)])], true);
    inkFill(g, C.paper, 1.2);
    text(g, 'AI CALLS', 16, -59, 8, C.umber);
    ROWS.forEach((row, i) => {
      text(g, row[0], -10, -44 + i * 12, 8, C.muted, 'left');
      text(g, row[1], 42, -44 + i * 12, 8, C.ink, 'right');
    });
    ln(g, -10, -15, 42, -15, 1, C.faint);
    text(g, '16k tokens', 42, -7, 8, C.umber, 'right');
    g.restore();
  }

  SC['peakcut-ai-usage'] = {
    dur: 6,
    width: 350,
    label: 'A stick figure pulls a lever and an AI usage machine prints a receipt listing every call and its tokens.',
    draw(g, S) {
      const T = S.on ? S.u * this.dur : -1;
      const t = S.t;
      const fade = T < 0 ? 0 : 1 - seg(T, this.dur - 0.45, this.dur);
      const pull = T < 0 ? 0 : E.soft(seg(T, 0.35, 0.65)) * (1 - E.soft(seg(T, 0.95, 1.25)));
      const grip = T < 0 ? 0 : E.soft(seg(T, 0.15, 0.4)) * (1 - E.soft(seg(T, 1.05, 1.35)));
      const wait = T < 0 ? 0 : E.soft(seg(T, 1.05, 1.35)) * (1 - E.soft(seg(T, 2.75, 3.05)));
      const cheer = T < 0 ? 0 : E.back(seg(T, 3.0, 3.4)) * (1 - E.soft(seg(T, 4.1, 4.5)));
      const printK = T < 0 ? 0 : E.out3(seg(T, 0.95, 2.75)) * fade;
      const doneK = T < 0 ? 0 : seg(T, 2.65, 3.0) * fade;
      const knob = [-52, -73 + pull * 18];
      let pose = breathe(P({ hF: [12, -60], hB: [-4, -52] }), t);
      if (T < 0) {
        pose = mix(pose, P({ hF: [10, -96], head: [7, -116], hB: [-4, -54] }), pulse(t, 6, 2.2, 2.1));
      } else {
        pose = mix(pose, P({ hF: lp(knob, HOME, 0, 1), hB: [-4, -54], head: [9, -114], chest: [3, -90] }), grip);
        pose = mix(pose, P({ hF: [10, -96], head: [7, -116], hB: [-4, -54] }), wait);
        pose = mix(pose, P({ hF: [14, -132], hB: [-10, -130], head: [3, -118] }), cheer);
      }

      ln(g, -26, -73, -30, 0, 2.2);
      ln(g, 59, -73, 63, 0, 2.2);
      rr(g, -35, -155, 105, 84, 6);
      inkFill(g, C.paper, 1.7);
      text(g, 'AI usage', 17, -139, 9, C.umber);
      for (let i = 0; i < 3; i++) {
        const active = T < 0 ? 0 : seg(T, 1.0 + i * 0.45, 1.25 + i * 0.45) * fade;
        rr(g, -22, -126 + i * 14, 78, 9, 2);
        inkFill(g, active > 0.2 ? C.butterSoft : C.chip, 1, active > 0.2 ? C.umber : C.faint);
        ln(g, -15, -121.5 + i * 14, 20 + i * 7, -121.5 + i * 14, 1.5, active > 0.2 ? C.umber : C.faint);
        tickBadge(g, 48, -121.5 + i * 14, active, 3.5);
      }
      rr(g, -20, -77, 72, 6, 2);
      inkFill(g, C.steel, 1.2);
      receipt(g, printK);
      ln(g, -43, -38, -43, 0, 2.2);
      ln(g, -43, -42, knob[0], knob[1], 3, C.woodDk);
      rr(g, knob[0] - 5, knob[1] - 5, 10, 10, 4);
      inkFill(g, pull > 0.4 ? C.butterHi : C.butter, 1.3, C.umber);
      fig(g, pose, HOME, 0, { wave: S.wave, wt: S.wt });
      tickBadge(g, 67, -157, doneK, 7);
      sparks(g, 16, -163, seg(T, 2.75, 3.45), 16, 7, C.umber);
    },
  };
})();
