// Aikido 3D — Mini-Canvas-Renderer für didaktische Figuren, mit Maus/Touch-Rotation.
// Keine externe Library, kein Asset, vanilla JS. Alles lokal.
// Verwendung: <canvas data-scene="ai-hanmi" width="440" height="320" class="diagram3d">
//
// Koordinatensystem:  y = oben, x = rechts (aus Kamerasicht), z = nach vorn (weg vom Start-Beobachter).
// Jede Figur hat einen lokalen Koordinatenraum (schaut +Z) und wird per `facing` um die Y-Achse rotiert.
//
(function () {
  'use strict';

  const COL = {
    nage: '#26568f', nageSoft: '#dae4f2',
    uke: '#6b4a20', ukeSoft: '#ebdfcb',
    accent: '#912020', arrow: '#3a3a3a', arc: '#912020',
    inactive: '#b8b3aa', floor: '#efe7d5', grid: '#d5c9af',
    bg: '#faf8f5', hint: '#888',
  };

  // ---------- 3D -> 2D Projektion ----------
  function project(p, s) {
    const [x, y, z] = p;
    // Rotation um Y (yaw)
    const cy = Math.cos(s.yaw), sy = Math.sin(s.yaw);
    let x1 = x * cy - z * sy;
    let z1 = x * sy + z * cy;
    // Rotation um X (pitch)
    const cp = Math.cos(s.pitch), sp = Math.sin(s.pitch);
    let y1 = y * cp - z1 * sp;
    let z2 = y * sp + z1 * cp;
    // Perspektive
    const focal = 4.6;
    const distance = 6.5;
    const depth = focal + z2 + distance;
    const scale = (focal / depth) * s.unit;
    return { x: s.cx + x1 * scale, y: s.cy - y1 * scale, z: z2, s: scale };
  }

  // ---------- Figur-Builder ----------
  // spec: { pos, facing, frontFoot, color, softColor, markedSide, label, armPose }
  // armPose: 'neutral' | 'shomen' | 'yokomen' | 'tsuki' | 'grab-front' | 'grab-shoulder' |
  //          'grab-chest' | 'grab-back-wrists' | 'pose-uke-reach'
  function makeFigure(spec) {
    const { pos, facing, frontFoot = null, color, softColor,
            markedSide = null, markedHand = null, label = '',
            armPose = 'neutral' } = spec;

    const W = 0.22;   // Schulterbreite (half)
    const HW = 0.16;  // Hüftbreite (half)
    const STEP = 0.35;
    const FB = 0.20;  // front-foot forward offset
    const RB = 0.25;  // rear-foot back offset

    // Füße
    let lfoot, rfoot;
    if (frontFoot === 'right') {
      rfoot = [+W, 0, +FB]; lfoot = [-W, 0, -RB];
    } else if (frontFoot === 'left') {
      lfoot = [-W, 0, +FB]; rfoot = [+W, 0, -RB];
    } else {
      lfoot = [-W, 0, 0]; rfoot = [+W, 0, 0];
    }

    // Hände (default: seitlich hängend)
    let lhand = [-W - 0.08, 1.02, 0.05];
    let rhand = [+W + 0.08, 1.02, 0.05];

    switch (armPose) {
      case 'shomen':   // rechter Arm hoch über dem Kopf
        rhand = [+0.05, 1.95, 0.1]; break;
      case 'yokomen':  // rechter Arm seitlich hoch
        rhand = [+0.55, 1.78, -0.05]; break;
      case 'tsuki':    // rechter Arm gerade nach vorn
        rhand = [+0.05, 1.15, +0.6]; break;
      case 'grab-front':   // beide Hände vor dem Körper (greifend)
        lhand = [-0.08, 1.05, +0.4]; rhand = [+0.08, 1.05, +0.4]; break;
      case 'grab-shoulder':  // rechte Hand vor/greifend Richtung Partner-Schulter
        rhand = [+0.05, 1.45, +0.45]; lhand = [-W - 0.05, 1.02, 0.05]; break;
      case 'grab-chest':
        rhand = [+0.05, 1.2, +0.45]; lhand = [-W - 0.05, 1.02, 0.05]; break;
      case 'grab-back-wrists':  // uke hinter nage greift beide Handgelenke
        lhand = [-W - 0.05, 1.0, +0.35]; rhand = [+W + 0.05, 1.0, +0.35]; break;
      case 'reach-right':       // arm nach vorn ausgestreckt zum Greifen
        rhand = [+W + 0.05, 1.05, +0.30]; break;
      case 'pose-uke-reach':
        lhand = [-W - 0.05, 1.0, +0.28]; break;
    }

    const joints = {
      head:  [0, 1.65, 0.04],
      neck:  [0, 1.4, 0],
      hip:   [0, 0.88, 0],
      lsh:   [-W, 1.4, 0],       rsh:   [+W, 1.4, 0],
      lhp:   [-HW, 0.9, 0],      rhp:   [+HW, 0.9, 0],
      lhand, rhand,
      lfoot, rfoot,
    };

    // Rotation um Y (facing) + Translation an position
    const ca = Math.cos(facing), sa = Math.sin(facing);
    const worldJoints = {};
    for (const k of Object.keys(joints)) {
      const [x, y, z] = joints[k];
      worldJoints[k] = [
        pos[0] + (x * ca + z * sa),
        pos[1] + y,
        pos[2] + (-x * sa + z * ca),
      ];
    }
    return {
      joints: worldJoints, color, softColor, markedSide, markedHand,
      label, labelPos: [pos[0], 0, pos[2]],
    };
  }

  // ---------- Zeichnen ----------
  function drawFloor(ctx, s) {
    ctx.strokeStyle = COL.grid; ctx.lineWidth = 1;
    const N = 3;
    for (let i = -N; i <= N; i++) {
      const a = project([i * 0.5, 0, -N * 0.5], s), b = project([i * 0.5, 0, N * 0.5], s);
      const c = project([-N * 0.5, 0, i * 0.5], s), d = project([N * 0.5, 0, i * 0.5], s);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(c.x, c.y); ctx.lineTo(d.x, d.y); ctx.stroke();
    }
    // Koordinaten-Referenz (kleines Kreuz am Ursprung)
    const o = project([0, 0.01, 0], s);
    ctx.fillStyle = COL.grid;
    ctx.beginPath(); ctx.arc(o.x, o.y, 2, 0, Math.PI * 2); ctx.fill();
  }

  function drawFigure(ctx, fig, s) {
    const P = {};
    for (const k of Object.keys(fig.joints)) P[k] = project(fig.joints[k], s);

    ctx.strokeStyle = fig.color; ctx.fillStyle = fig.softColor; ctx.lineWidth = 1.6;

    // Torso (Viereck Schultern-Hüften)
    ctx.beginPath();
    ctx.moveTo(P.lsh.x, P.lsh.y);
    ctx.lineTo(P.rsh.x, P.rsh.y);
    ctx.lineTo(P.rhp.x, P.rhp.y);
    ctx.lineTo(P.lhp.x, P.lhp.y);
    ctx.closePath();
    ctx.fill(); ctx.stroke();

    // Hals + Kopf
    ctx.beginPath(); ctx.moveTo(P.neck.x, P.neck.y); ctx.lineTo(P.head.x, P.head.y); ctx.stroke();
    const headR = Math.max(4, P.head.s * 0.12);
    ctx.beginPath(); ctx.arc(P.head.x, P.head.y, headR, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    // Arme
    ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(P.lsh.x, P.lsh.y); ctx.lineTo(P.lhand.x, P.lhand.y); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(P.rsh.x, P.rsh.y); ctx.lineTo(P.rhand.x, P.rhand.y); ctx.stroke();

    // Beine
    ctx.beginPath(); ctx.moveTo(P.lhp.x, P.lhp.y); ctx.lineTo(P.lfoot.x, P.lfoot.y); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(P.rhp.x, P.rhp.y); ctx.lineTo(P.rfoot.x, P.rfoot.y); ctx.stroke();

    // Füße (mit Markierung)
    const leftCol = fig.markedSide === 'left' ? COL.accent : '#333';
    const rightCol = fig.markedSide === 'right' ? COL.accent : '#333';
    const fr = 5.5;
    ctx.fillStyle = leftCol;
    ctx.beginPath(); ctx.arc(P.lfoot.x, P.lfoot.y, fr, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rightCol;
    ctx.beginPath(); ctx.arc(P.rfoot.x, P.rfoot.y, fr, 0, Math.PI * 2); ctx.fill();

    // Hände
    const leftHandCol = fig.markedHand === 'left' ? COL.accent : fig.color;
    const rightHandCol = fig.markedHand === 'right' ? COL.accent : fig.color;
    ctx.fillStyle = leftHandCol;
    ctx.beginPath(); ctx.arc(P.lhand.x, P.lhand.y, 3.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rightHandCol;
    ctx.beginPath(); ctx.arc(P.rhand.x, P.rhand.y, 3.5, 0, Math.PI * 2); ctx.fill();

    // Blickrichtung: Pfeilchen vom Kopf nach +Z (vorn)
    const headFwd = [fig.joints.head[0] + Math.sin(0) * 0, fig.joints.head[1], fig.joints.head[2]];
    // tatsächliche Blickrichtung ergibt sich aus Facing; wir ziehen einen Pfeil in lokaler +Z-Richtung
    // Zugriff auf Blickrichtung hier nicht mehr ohne weiteres, daher weglassen und über Label klar machen.

    // Label
    if (fig.label) {
      const L = project(fig.labelPos, s);
      ctx.fillStyle = fig.color; ctx.font = '11px system-ui,-apple-system,sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(fig.label, L.x, L.y + 16);
    }
  }

  function drawArrow3D(ctx, from, to, s, color = COL.arrow, width = 2) {
    const A = project(from, s), B = project(to, s);
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = width;
    ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(B.x, B.y); ctx.stroke();
    const dx = B.x - A.x, dy = B.y - A.y;
    const L = Math.hypot(dx, dy) || 1;
    const ux = dx / L, uy = dy / L;
    const h = 10;
    ctx.beginPath();
    ctx.moveTo(B.x, B.y);
    ctx.lineTo(B.x - ux * h - uy * h * 0.55, B.y - uy * h + ux * h * 0.55);
    ctx.lineTo(B.x - ux * h + uy * h * 0.55, B.y - uy * h - ux * h * 0.55);
    ctx.closePath(); ctx.fill();
  }

  function drawArc3DY(ctx, center, radius, startDeg, endDeg, s, color = COL.arc, dashed = true, segs = 30) {
    ctx.strokeStyle = color; ctx.lineWidth = 2;
    if (dashed) ctx.setLineDash([5, 4]); else ctx.setLineDash([]);
    ctx.beginPath();
    let last = null;
    for (let i = 0; i <= segs; i++) {
      const t = startDeg + (endDeg - startDeg) * (i / segs);
      const r = t * Math.PI / 180;
      const p = project([center[0] + Math.cos(r) * radius, center[1], center[2] + Math.sin(r) * radius], s);
      if (i === 0) ctx.moveTo(p.x, p.y); else ctx.lineTo(p.x, p.y);
      last = p;
    }
    ctx.stroke(); ctx.setLineDash([]);
    // Pfeilspitze am Ende
    if (last) {
      const tLast = endDeg * Math.PI / 180;
      const tanx = -Math.sin(tLast) * radius;
      const tanz = Math.cos(tLast) * radius;
      const tip = project([center[0] + tanx * 0.0 + Math.cos(tLast) * radius, center[1], center[2] + Math.sin(tLast) * radius], s);
      const preT = (endDeg - 6) * Math.PI / 180;
      const pre = project([center[0] + Math.cos(preT) * radius, center[1], center[2] + Math.sin(preT) * radius], s);
      const dx = tip.x - pre.x, dy = tip.y - pre.y;
      const L = Math.hypot(dx, dy) || 1;
      const ux = dx / L, uy = dy / L;
      const h = 8;
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.moveTo(tip.x, tip.y);
      ctx.lineTo(tip.x - ux * h - uy * h * 0.55, tip.y - uy * h + ux * h * 0.55);
      ctx.lineTo(tip.x - ux * h + uy * h * 0.55, tip.y - uy * h - ux * h * 0.55);
      ctx.closePath(); ctx.fill();
    }
  }

  function drawTitleAndHint(ctx, s) {
    if (s.title) {
      ctx.fillStyle = '#333'; ctx.font = '600 13px system-ui'; ctx.textAlign = 'center';
      ctx.fillText(s.title, ctx.canvas.width / 2, 20);
    }
    if (s.caption) {
      ctx.fillStyle = '#555'; ctx.font = '11px system-ui'; ctx.textAlign = 'center';
      ctx.fillText(s.caption, ctx.canvas.width / 2, 38);
    }
    ctx.fillStyle = COL.hint; ctx.font = '10px system-ui'; ctx.textAlign = 'right';
    ctx.fillText('↻ ziehen zum Drehen · Doppelklick = Reset',
                 ctx.canvas.width - 8, ctx.canvas.height - 8);
  }

  // ---------- Szenen-Definitionen ----------
  // Jede Szene befüllt s.figures / s.arrows / s.arcs / s.title / s.caption.
  const SCENES = {
    'uke': (s) => { setupUkeNage(s, false); s.title = 'uke — der Angreifer'; s.caption = 'Rot markiert: uke (Angreifer).'; },
    'nage': (s) => { setupUkeNage(s, true); s.title = 'nage — der Ausführende'; s.caption = 'Rot markiert: nage (Verteidiger).'; },
    'tori': (s) => { setupUkeNage(s, true); s.title = 'tori — in manchen Linien synonym zu nage'; s.caption = 'Rot markiert: nage/tori.'; },

    'migi': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: 0, frontFoot: null,
        color: COL.nage, softColor: COL.nageSoft,
        markedSide: 'right', markedHand: 'right', label: 'migi = rechts',
      })];
      s.title = 'migi — rechts'; s.caption = 'Rote Markierung: rechte Körperseite.';
    },
    'hidari': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: 0, frontFoot: null,
        color: COL.nage, softColor: COL.nageSoft,
        markedSide: 'left', markedHand: 'left', label: 'hidari = links',
      })];
      s.title = 'hidari — links'; s.caption = 'Rote Markierung: linke Körperseite.';
    },

    'hanmi': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: 0, frontFoot: 'right',
        color: COL.nage, softColor: COL.nageSoft, markedSide: 'right', label: 'migi-hanmi',
      })];
      s.title = 'hanmi — Arbeitsstellung'; s.caption = 'Ein Fuß vorn, einer hinten. Hier: rechter Fuß vorn.';
    },

    'ai-hanmi': (s) => {
      s.figures = [
        makeFigure({ pos: [-0.85, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
                     color: COL.nage, softColor: COL.nageSoft, markedSide: 'right', label: 'nage' }),
        makeFigure({ pos: [+0.85, 0, 0], facing: -Math.PI / 2, frontFoot: 'right',
                     color: COL.uke, softColor: COL.ukeSoft, markedSide: 'right', label: 'uke' }),
      ];
      s.title = 'ai-hanmi — gleiche Seite vorn';
      s.caption = 'Beide haben den rechten Fuß vorn (rot).';
    },
    'ai-hanmi-katate-dori': (s) => {
      SCENES['ai-hanmi'](s);
      const handN = [-0.60, 1.02, +0.05], handU = [+0.60, 1.02, +0.05];
      s.arrows.push({ from: handU, to: handN, color: COL.accent, width: 2.5 });
      s.title = 'ai-hanmi katate-dori'; s.caption = 'Kreuzgriff: ukes rechte Hand greift nages rechte Hand.';
    },

    'gyaku-hanmi': (s) => {
      s.figures = [
        makeFigure({ pos: [-0.85, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
                     color: COL.nage, softColor: COL.nageSoft, markedSide: 'right', label: 'nage' }),
        makeFigure({ pos: [+0.85, 0, 0], facing: -Math.PI / 2, frontFoot: 'left',
                     color: COL.uke, softColor: COL.ukeSoft, markedSide: 'left', label: 'uke' }),
      ];
      s.title = 'gyaku-hanmi — entgegengesetzte Seite vorn';
      s.caption = 'nage rechts vorn, uke links vorn (oder umgekehrt).';
    },
    'gyaku-hanmi-katate-dori': (s) => {
      SCENES['gyaku-hanmi'](s);
      s.title = 'gyaku-hanmi katate-dori'; s.caption = 'Parallelgriff: ukes linke Hand greift nages rechte Hand.';
    },

    'mae': (s) => {
      s.figures = [makeFigure({
        pos: [-0.8, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
        color: COL.nage, softColor: COL.nageSoft, label: 'nage',
      })];
      s.arrows.push({ from: [-0.55, 0.1, 0], to: [+1.1, 0.1, 0], color: COL.accent, width: 2.5 });
      s.title = 'mae — vorn / nach vorn'; s.caption = 'Pfeil zeigt die Blickrichtung / Bewegung nach vorn.';
    },
    'ushiro': (s) => {
      s.figures = [makeFigure({
        pos: [+0.8, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
        color: COL.nage, softColor: COL.nageSoft, label: 'nage',
      })];
      s.arrows.push({ from: [+0.55, 0.1, 0], to: [-1.1, 0.1, 0], color: COL.accent, width: 2.5 });
      s.title = 'ushiro — hinten / nach hinten'; s.caption = 'Pfeil zeigt die Richtung nach hinten.';
    },

    'omote': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: -Math.PI / 2, frontFoot: 'right',
        color: COL.uke, softColor: COL.ukeSoft, label: 'uke',
      })];
      // Pfeil vor uke: Bogen von hinten-links außen um vorn-links
      s.arcs.push({ center: [0, 0.05, 0], radius: 0.8, startDeg: 210, endDeg: 330, color: COL.nage, dashed: false });
      s.title = 'omote — auf ukes Vorderseite';
      s.caption = 'nage bewegt sich vor uke hinein (Pfeil).';
    },
    'ura': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: -Math.PI / 2, frontFoot: 'right',
        color: COL.uke, softColor: COL.ukeSoft, label: 'uke',
      })];
      s.arcs.push({ center: [0, 0.05, 0], radius: 0.8, startDeg: 30, endDeg: 150, color: COL.nage, dashed: false });
      s.title = 'ura — auf ukes Rückseite';
      s.caption = 'nage dreht auf die Rückseite von uke (Pfeil).';
    },

    'irimi': (s) => {
      s.figures = [
        makeFigure({ pos: [-0.9, 0, -0.5], facing: Math.PI / 2.3, frontFoot: 'right',
                     color: COL.uke, softColor: COL.ukeSoft, label: 'uke (greift)' }),
        makeFigure({ pos: [+0.9, 0, +0.5], facing: -Math.PI / 2 - 0.3, frontFoot: 'left',
                     color: COL.nage, softColor: COL.nageSoft, label: 'nage' }),
      ];
      // Eintrittspfeil nage → neben uke
      s.arrows.push({ from: [+0.7, 0.1, +0.35], to: [-0.45, 0.1, -0.2], color: COL.accent, width: 2.5 });
      s.title = 'irimi — entschlossen eintreten';
      s.caption = 'Nage geht in die offene Seite ukes hinein, nicht weg.';
    },

    'tenkan': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: 0, frontFoot: 'right',
        color: COL.nage, softColor: COL.nageSoft, label: 'nage',
      })];
      // Drehpunkt markieren (rechter Fuß vorn in lokal-Z → Weltkoordinaten)
      // Drehpunkt ist der hintere (linke) Fuß bei [-W, 0, -RB] in lokal = [-0.22, 0, -0.25] in Welt
      // Wir stellen einen Bogen um den hinteren Fuß dar.
      const pivot = [-0.22, 0.02, -0.25];
      s.arcs.push({ center: pivot, radius: 0.65, startDeg: 10, endDeg: 170, color: COL.accent, dashed: true });
      // Endstellung als "Geister-Figur"
      s.figures.push(makeFigure({
        pos: [pivot[0] - 0.3, 0, pivot[2] + 0.55], facing: Math.PI, frontFoot: 'left',
        color: COL.inactive, softColor: '#eee', label: '(nach der Drehung)',
      }));
      s.title = 'tenkan — Drehung um die eigene Achse';
      s.caption = 'Hinterer Fuß = Drehpunkt (rot). Kreisbogen = Drehspur.';
    },
    'irimi-tenkan': (s) => { SCENES['tenkan'](s); s.title = 'irimi-tenkan'; s.caption = 'Erst eintreten, dann drehen.'; },
    'tai-no-henko': (s) => { SCENES['tenkan'](s); s.title = 'tai-no-henko — Grund-Drehübung'; s.caption = 'Aus katate-dori: Körper dreht, Kontakt bleibt.'; },

    'tai-sabaki': (s) => {
      s.figures = [
        makeFigure({ pos: [-0.9, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
                     color: COL.inactive, softColor: '#eee', label: 'vorher' }),
        makeFigure({ pos: [+0.9, 0, -0.3], facing: Math.PI / 2 + 0.4, frontFoot: 'left',
                     color: COL.nage, softColor: COL.nageSoft, label: 'nachher' }),
      ];
      s.arrows.push({ from: [-0.55, 0.1, 0.0], to: [+0.55, 0.1, -0.2], color: COL.accent, width: 2 });
      s.title = 'tai-sabaki — Körperarbeit gesamt';
      s.caption = 'Oberbegriff: Position + Richtung + Stand ändern sich.';
    },

    'shomen-uchi': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: 0, frontFoot: 'right', armPose: 'shomen',
        color: COL.uke, softColor: COL.ukeSoft, label: 'uke schlägt',
      })];
      // Schlagpfeil senkrecht nach unten-vorn
      s.arrows.push({ from: [0.05, 1.85, 0.15], to: [0.05, 0.8, +0.6], color: COL.accent, width: 2.5 });
      s.title = 'shomen-uchi — gerader Schlag von oben';
      s.caption = 'Senkrecht auf Stirn/Mittellinie.';
    },
    'yokomen-uchi': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: 0, frontFoot: 'right', armPose: 'yokomen',
        color: COL.uke, softColor: COL.ukeSoft, label: 'uke schlägt',
      })];
      s.arrows.push({ from: [0.55, 1.7, -0.05], to: [-0.25, 1.3, +0.5], color: COL.accent, width: 2.5 });
      s.title = 'yokomen-uchi — diagonaler Seitenschlag';
      s.caption = 'Diagonale Linie zu Schläfe / Hals.';
    },
    'tsuki': (s) => {
      s.figures = [makeFigure({
        pos: [0, 0, 0], facing: 0, frontFoot: 'right', armPose: 'tsuki',
        color: COL.uke, softColor: COL.ukeSoft, label: 'uke stößt',
      })];
      s.arrows.push({ from: [0.05, 1.15, +0.6], to: [0.05, 1.15, +1.3], color: COL.accent, width: 2.5 });
      s.title = 'tsuki — gerader Stoß';
      s.caption = 'Gerade Linie, meist zur Körpermitte (chudan).';
    },

    'katate-dori': (s) => {
      setupTwoFigures(s, 'reach-right', 'reach-right');
      const nageHand = [-0.60, 1.05, +0.05];
      const ukeHand = [+0.60, 1.05, +0.05];
      s.arrows.push({ from: ukeHand, to: nageHand, color: COL.accent, width: 2.5 });
      s.title = 'katate-dori — 1 Hand auf 1 Handgelenk'; s.caption = 'Grundgriff.';
    },
    'morote-dori': (s) => {
      setupTwoFigures(s, 'reach-right', 'grab-front');
      const nageHand = [-0.60, 1.05, +0.05];
      s.arrows.push({ from: [+0.55, 1.12, 0.0], to: nageHand, color: COL.accent, width: 2 });
      s.arrows.push({ from: [+0.55, 0.98, 0.0], to: nageHand, color: COL.accent, width: 2 });
      s.title = 'morote-dori — 2 Hände auf 1 Handgelenk'; s.caption = 'Oft als Kraftprobe verstanden.';
    },
    'ryote-dori': (s) => {
      setupTwoFigures(s, 'grab-front', 'grab-front');
      const h = 1.05;
      s.arrows.push({ from: [+0.55, h, +0.1], to: [-0.55, h, +0.1], color: COL.accent, width: 2 });
      s.arrows.push({ from: [+0.55, h, -0.1], to: [-0.55, h, -0.1], color: COL.accent, width: 2 });
      s.title = 'ryote-dori — beide Handgelenke gegriffen'; s.caption = '2 Hände auf 2 Hände.';
    },
    'kata-dori': (s) => {
      setupTwoFigures(s, 'grab-shoulder', 'neutral');
      const nageShoulder = [-0.65, 1.4, 0.0];
      s.arrows.push({ from: [+0.55, 1.45, +0.2], to: nageShoulder, color: COL.accent, width: 2 });
      s.title = 'kata-dori — Schultergriff';
    },
    'mune-dori': (s) => {
      setupTwoFigures(s, 'grab-chest', 'neutral');
      const nageChest = [-0.6, 1.2, 0.0];
      s.arrows.push({ from: [+0.55, 1.2, +0.2], to: nageChest, color: COL.accent, width: 2 });
      s.title = 'mune-dori — Brust-/Revers-Griff';
    },
    'ushiro-ryote-dori': (s) => {
      s.figures = [
        makeFigure({ pos: [0, 0, -0.8], facing: 0, frontFoot: null, armPose: 'grab-back-wrists',
                     color: COL.uke, softColor: COL.ukeSoft, label: 'uke (hinten)' }),
        makeFigure({ pos: [0, 0, +0.2], facing: 0, frontFoot: 'right',
                     color: COL.nage, softColor: COL.nageSoft, label: 'nage' }),
      ];
      s.arrows.push({ from: [-0.27, 1.02, -0.45], to: [-0.30, 1.02, +0.20], color: COL.accent, width: 2 });
      s.arrows.push({ from: [+0.27, 1.02, -0.45], to: [+0.30, 1.02, +0.20], color: COL.accent, width: 2 });
      s.title = 'ushiro-ryote-dori — beide Handgelenke von hinten';
      s.caption = 'uke greift nage von hinten.';
    },
  };

  function setupUkeNage(s, nageFocus) {
    s.figures = [
      makeFigure({ pos: [-0.85, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
                   color: nageFocus ? COL.accent : COL.nage,
                   softColor: nageFocus ? '#f7d7d7' : COL.nageSoft,
                   label: nageFocus ? 'nage (Verteidiger)' : 'nage' }),
      makeFigure({ pos: [+0.85, 0, 0], facing: -Math.PI / 2, frontFoot: 'right',
                   armPose: 'reach-right',
                   color: nageFocus ? COL.uke : COL.accent,
                   softColor: nageFocus ? COL.ukeSoft : '#f7d7d7',
                   label: nageFocus ? 'uke' : 'uke (Angreifer)' }),
    ];
    s.arrows.push({ from: [+0.55, 1.05, +0.1], to: [-0.55, 1.05, +0.1], color: COL.accent, width: 2 });
  }

  function setupTwoFigures(s, nagePose, ukePose) {
    s.figures = [
      makeFigure({ pos: [-0.85, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
                   armPose: nagePose, color: COL.nage, softColor: COL.nageSoft, label: 'nage' }),
      makeFigure({ pos: [+0.85, 0, 0], facing: -Math.PI / 2, frontFoot: 'right',
                   armPose: ukePose, color: COL.uke, softColor: COL.ukeSoft, label: 'uke' }),
    ];
  }

  // ---------- Scene-Klasse ----------
  class Aikido3D {
    constructor(canvas, sceneId) {
      this.canvas = canvas;
      this.ctx = canvas.getContext('2d');
      this.sceneId = sceneId;
      this.unit = Math.min(canvas.width, canvas.height) * 0.62;
      this.cx = canvas.width / 2;
      this.cy = canvas.height * 0.65;
      this.yaw = -0.55;
      this.pitch = 0.38;
      this.figures = []; this.arrows = []; this.arcs = [];
      this.title = ''; this.caption = '';
      const fn = SCENES[sceneId];
      if (fn) fn(this);
      else { this.caption = `Keine 3D-Szene für »${sceneId}«.`; }
      this._bind();
      this.render();
    }
    _bind() {
      let down = false, lastX = 0, lastY = 0;
      const c = this.canvas;
      const start = (x, y) => { down = true; lastX = x; lastY = y; c.style.cursor = 'grabbing'; };
      const end = () => { down = false; c.style.cursor = 'grab'; };
      const move = (x, y) => {
        if (!down) return;
        this.yaw -= (x - lastX) * 0.01;
        this.pitch += (y - lastY) * 0.01;
        this.pitch = Math.max(-0.3, Math.min(1.35, this.pitch));
        lastX = x; lastY = y;
        this.render();
      };
      c.style.cursor = 'grab';
      c.addEventListener('mousedown', e => start(e.offsetX, e.offsetY));
      window.addEventListener('mouseup', end);
      window.addEventListener('mousemove', e => {
        if (!down) return;
        const r = c.getBoundingClientRect();
        move(e.clientX - r.left, e.clientY - r.top);
      });
      c.addEventListener('touchstart', e => {
        const t = e.touches[0], r = c.getBoundingClientRect();
        start(t.clientX - r.left, t.clientY - r.top);
      }, { passive: true });
      c.addEventListener('touchend', end);
      c.addEventListener('touchmove', e => {
        const t = e.touches[0], r = c.getBoundingClientRect();
        move(t.clientX - r.left, t.clientY - r.top);
        e.preventDefault();
      }, { passive: false });
      c.addEventListener('dblclick', () => { this.yaw = -0.55; this.pitch = 0.38; this.render(); });
    }
    render() {
      const { ctx, canvas } = this;
      ctx.fillStyle = COL.bg; ctx.fillRect(0, 0, canvas.width, canvas.height);
      drawFloor(ctx, this);
      // Figuren Z-sortiert (painter's algorithm)
      const zFor = (o) => project(o.joints ? o.joints.hip : o.center || [0, 0, 0], this).z;
      const items = [
        ...this.figures.map(f => ({ kind: 'fig', obj: f, z: zFor(f) })),
        ...this.arrows.map(a => ({ kind: 'arr', obj: a,
          z: (project(a.from, this).z + project(a.to, this).z) / 2 })),
        ...this.arcs.map(a => ({ kind: 'arc', obj: a, z: project(a.center, this).z })),
      ].sort((x, y) => y.z - x.z);
      for (const it of items) {
        if (it.kind === 'fig') drawFigure(ctx, it.obj, this);
        else if (it.kind === 'arr') drawArrow3D(ctx, it.obj.from, it.obj.to, this, it.obj.color, it.obj.width || 2);
        else if (it.kind === 'arc') drawArc3DY(ctx, it.obj.center, it.obj.radius, it.obj.startDeg, it.obj.endDeg, this, it.obj.color, it.obj.dashed);
      }
      drawTitleAndHint(ctx, this);
    }
  }

  // ---------- Auto-Init ----------
  function init() {
    document.querySelectorAll('canvas[data-scene]').forEach(c => new Aikido3D(c, c.dataset.scene));
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();

  // exports
  window.Aikido3D = Aikido3D;
  window.AIKIDO_SCENES = Object.keys(SCENES);
})();
