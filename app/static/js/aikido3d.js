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

  // ---------- Animations-Szenen ----------
  // Jede Szene ist {duration: seconds, loop: bool, build(s, t)}.
  // build() rezeichnet die Szene basierend auf t in [0..1].
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = (t) => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;

  const ANIM = {
    'tenkan': {
      duration: 2.6, loop: true,
      build: (s, t) => {
        const te = ease(t);
        // Drehung um den hinteren Fuß; nage rotiert um ~180°.
        // hinterer Fuß bei Welt = [-0.22, 0, -0.25]
        const pivot = [-0.22, 0, -0.25];
        // Anfangs: Figur am Ursprung, facing 0 (schaut nach +Z)
        // Über den Bogen schiebt sich die Figur entlang der Drehung
        const ang = lerp(0, Math.PI, te);
        const r = 0.30; // Abstand Hüft­zentrum zum Drehpunkt
        const cx = pivot[0] + r * Math.sin(ang);
        const cz = pivot[2] + r * (1 - Math.cos(ang));
        s.figures = [makeFigure({
          pos: [cx, 0, cz], facing: ang,
          frontFoot: t < 0.5 ? 'right' : 'left',
          color: COL.nage, softColor: COL.nageSoft, label: 'nage (dreht)',
        })];
        // Drehpunkt-Markierung
        s.arcs.push({ center: [pivot[0], 0.02, pivot[2]], radius: 0.55,
                      startDeg: 0, endDeg: 180, color: COL.accent, dashed: true });
        s.title = 'tenkan — Drehung um die Achse';
        s.caption = `Schritt durch die Drehung · ${(t * 100).toFixed(0)}%`;
      },
    },

    'irimi': {
      duration: 2.2, loop: true,
      build: (s, t) => {
        const te = ease(t);
        // uke greift von vorn-links, statisch
        s.figures = [
          makeFigure({ pos: [-0.9, 0, -0.5], facing: Math.PI / 2.3, frontFoot: 'right',
                       armPose: 'reach-right',
                       color: COL.uke, softColor: COL.ukeSoft, label: 'uke (greift)' }),
        ];
        // nage bewegt sich von hinten-rechts diagonal in die offene Seite hinein
        const startPos = [+0.95, 0, +0.55];
        const endPos = [-0.30, 0, -0.10];
        const np = [lerp(startPos[0], endPos[0], te), 0, lerp(startPos[2], endPos[2], te)];
        s.figures.push(makeFigure({
          pos: np, facing: -Math.PI / 2 - 0.3, frontFoot: 'left',
          color: COL.nage, softColor: COL.nageSoft, label: 'nage',
        }));
        s.arrows.push({ from: [startPos[0], 0.1, startPos[2]],
                        to: [np[0], 0.1, np[2]], color: COL.accent, width: 2.2 });
        s.title = 'irimi — Eintrittsschritt';
        s.caption = `Entschlossen in die Linie · ${(t * 100).toFixed(0)}%`;
      },
    },

    'tai-sabaki': {
      duration: 2.8, loop: true,
      build: (s, t) => {
        const te = ease(t);
        // Wandel von hidari-hanmi (links vorn) zu migi-hanmi (rechts vorn) mit Schritt
        const x = lerp(-0.6, +0.6, te);
        const facing = lerp(Math.PI / 2, Math.PI / 2 + 0.4, te);
        const frontFoot = t < 0.5 ? 'right' : 'left';
        s.figures = [makeFigure({
          pos: [x, 0, lerp(0, -0.2, te)], facing, frontFoot,
          color: COL.nage, softColor: COL.nageSoft, label: 'nage',
        })];
        // Schleifenpfeil entlang des Wegs
        s.arrows.push({ from: [-0.55, 0.05, 0], to: [+0.55, 0.05, -0.15],
                        color: COL.accent, width: 1.8 });
        s.title = 'tai-sabaki — Körperarbeit insgesamt';
        s.caption = `Position, Richtung, Stand · ${(t * 100).toFixed(0)}%`;
      },
    },

    'shomen-uchi': {
      duration: 1.8, loop: true,
      build: (s, t) => {
        // 0..0.4 = arm hoch, 0.4..1.0 = arm runter
        // Wir bauen die Figur manuell mit dynamischer Hand-Position.
        const W = 0.22, HW = 0.16;
        // arm raise: hand goes from [0.3, 1.05, 0.05] -> [0.05, 1.95, 0.1] -> [0.05, 0.55, +0.85]
        const phases = [
          { tMax: 0.4, from: [W+0.08, 1.05, 0.05], to: [0.05, 1.95, 0.1] },
          { tMax: 1.0, from: [0.05, 1.95, 0.1], to: [0.05, 0.55, +0.85] },
        ];
        let hand;
        if (t <= phases[0].tMax) {
          const tt = ease(t / phases[0].tMax);
          hand = phases[0].from.map((v, i) => lerp(v, phases[0].to[i], tt));
        } else {
          const tt = ease((t - phases[0].tMax) / (1 - phases[0].tMax));
          hand = phases[1].from.map((v, i) => lerp(v, phases[1].to[i], tt));
        }
        // Figur basteln (vereinfacht — wir nutzen makeFigure neutrale Pose und überschreiben rechte Hand)
        const fig = makeFigure({
          pos: [0, 0, 0], facing: 0, frontFoot: 'right', armPose: 'neutral',
          color: COL.uke, softColor: COL.ukeSoft, label: 'uke schlägt',
        });
        fig.joints.rhand = hand;
        s.figures = [fig];
        if (t > 0.4) {
          // Schlagspur als Pfeil
          s.arrows.push({ from: [0.05, 1.95, 0.1], to: hand,
                          color: COL.accent, width: 2.2 });
        }
        s.title = 'shomen-uchi — gerader Schlag von oben';
        s.caption = (t < 0.4 ? 'Schwertarm hoch …' : 'Schlag nach unten') + ` · ${(t * 100).toFixed(0)}%`;
      },
    },

    'yokomen-uchi': {
      duration: 1.8, loop: true,
      build: (s, t) => {
        const W = 0.22;
        const phases = [
          { tMax: 0.4, from: [W+0.08, 1.05, 0.05], to: [0.55, 1.78, -0.05] },
          { tMax: 1.0, from: [0.55, 1.78, -0.05], to: [-0.28, 1.20, +0.55] },
        ];
        let hand;
        if (t <= phases[0].tMax) {
          const tt = ease(t / phases[0].tMax);
          hand = phases[0].from.map((v, i) => lerp(v, phases[0].to[i], tt));
        } else {
          const tt = ease((t - phases[0].tMax) / (1 - phases[0].tMax));
          hand = phases[1].from.map((v, i) => lerp(v, phases[1].to[i], tt));
        }
        const fig = makeFigure({
          pos: [0, 0, 0], facing: 0, frontFoot: 'right', armPose: 'neutral',
          color: COL.uke, softColor: COL.ukeSoft, label: 'uke schlägt',
        });
        fig.joints.rhand = hand;
        s.figures = [fig];
        if (t > 0.4) {
          s.arrows.push({ from: [0.55, 1.78, -0.05], to: hand, color: COL.accent, width: 2.2 });
        }
        s.title = 'yokomen-uchi — diagonaler Seitenschlag';
        s.caption = (t < 0.4 ? 'Arm seitlich hoch …' : 'Schlag diagonal') + ` · ${(t * 100).toFixed(0)}%`;
      },
    },

    'tsuki': {
      duration: 1.4, loop: true,
      build: (s, t) => {
        const W = 0.22;
        const phases = [
          { tMax: 0.45, from: [W+0.08, 1.05, 0.05], to: [-0.10, 1.15, -0.15] },
          { tMax: 1.0,  from: [-0.10, 1.15, -0.15], to: [0.05, 1.15, +0.95] },
        ];
        let hand;
        if (t <= phases[0].tMax) {
          const tt = ease(t / phases[0].tMax);
          hand = phases[0].from.map((v, i) => lerp(v, phases[0].to[i], tt));
        } else {
          const tt = ease((t - phases[0].tMax) / (1 - phases[0].tMax));
          hand = phases[1].from.map((v, i) => lerp(v, phases[1].to[i], tt));
        }
        const fig = makeFigure({
          pos: [0, 0, 0], facing: 0, frontFoot: 'right', armPose: 'neutral',
          color: COL.uke, softColor: COL.ukeSoft, label: 'uke stößt',
        });
        fig.joints.rhand = hand;
        s.figures = [fig];
        if (t > 0.5) {
          s.arrows.push({ from: hand, to: [hand[0], hand[1], hand[2] + 0.45],
                          color: COL.accent, width: 2.2 });
        }
        s.title = 'tsuki — gerader Stoß';
        s.caption = (t < 0.45 ? 'Ausholen …' : 'Stoß nach vorn') + ` · ${(t * 100).toFixed(0)}%`;
      },
    },

    'katate-dori': {
      duration: 2.6, loop: true,
      build: (s, t) => {
        // Phase 1 (0..0.5): uke greift heran. Phase 2 (0.5..1): Kontakt etabliert.
        const startUkeX = +1.35;
        const endUkeX = +0.85;
        const ukeX = t < 0.5 ? lerp(startUkeX, endUkeX, ease(t / 0.5)) : endUkeX;
        const ukeReach = t < 0.5 ? 'reach-right' : 'reach-right';
        s.figures = [
          makeFigure({ pos: [-0.85, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
                       armPose: 'reach-right',
                       color: COL.nage, softColor: COL.nageSoft, label: 'nage' }),
          makeFigure({ pos: [ukeX, 0, 0], facing: -Math.PI / 2, frontFoot: 'right',
                       armPose: ukeReach,
                       color: COL.uke, softColor: COL.ukeSoft, label: 'uke (greift)' }),
        ];
        const nageHand = [-0.60, 1.05, +0.05];
        const ukeHand = [ukeX - 0.25, 1.05, +0.05];
        if (t >= 0.5) {
          s.arrows.push({ from: ukeHand, to: nageHand, color: COL.accent, width: 2.5 });
        } else {
          s.arrows.push({ from: ukeHand, to: nageHand, color: COL.accent, width: 1.2 });
        }
        s.title = 'katate-dori — Handgelenksgriff entsteht';
        s.caption = (t < 0.5 ? 'uke greift heran' : 'Griff etabliert') + ` · ${(t * 100).toFixed(0)}%`;
      },
    },

    'shiho-nage': {
      duration: 3.4, loop: true,
      build: (s, t) => {
        // Vereinfachte Phasen-Animation:
        // 0..0.25: katate-dori Kontakt
        // 0.25..0.55: nage führt Arm hoch (Schwertlinie) — uke wird gestreckt
        // 0.55..1.0: nage senkt Arm, uke fällt rückwärts
        const te = t;
        // nage standpunkt
        const nageX = lerp(-0.85, -0.40, Math.min(1, te / 0.6));
        const nageFacing = lerp(Math.PI / 2, Math.PI, Math.min(1, te / 0.6));
        // uke standpunkt + lehne
        const ukeX = lerp(+0.85, +0.10, te);
        const ukeLean = te > 0.55 ? (te - 0.55) / 0.45 : 0; // 0 → 1
        s.figures = [
          makeFigure({ pos: [nageX, 0, 0], facing: nageFacing, frontFoot: 'right',
                       armPose: 'shomen',
                       color: COL.nage, softColor: COL.nageSoft, label: 'nage' }),
          makeFigure({ pos: [ukeX, ukeLean * -0.3, 0],
                       facing: -Math.PI / 2 - ukeLean * 0.8,
                       frontFoot: 'right',
                       armPose: 'pose-uke-reach',
                       color: COL.uke, softColor: COL.ukeSoft, label: 'uke' }),
        ];
        // Bogen-Spur des Arms (idealisiert)
        s.arcs.push({ center: [nageX + 0.05, 0.05, 0], radius: 0.7,
                      startDeg: 0, endDeg: lerp(0, 180, te),
                      color: COL.accent, dashed: true });
        s.title = 'shiho-nage — Vier-Richtungen-Wurf';
        s.caption = (te < 0.25 ? 'Kontakt' :
                    te < 0.55 ? 'Arm hoch, Schwertlinie' :
                    'Senken — Rückwärtsfall') + ` · ${(t * 100).toFixed(0)}%`;
      },
    },

    'ai-hanmi-katate-dori': {
      duration: 2.2, loop: true,
      build: (s, t) => {
        // Wie katate-dori, aber explizit beide rechts vorn markiert
        const startUkeX = +1.35;
        const ukeX = t < 0.5 ? lerp(startUkeX, +0.85, ease(t / 0.5)) : +0.85;
        s.figures = [
          makeFigure({ pos: [-0.85, 0, 0], facing: Math.PI / 2, frontFoot: 'right',
                       armPose: 'reach-right', markedSide: 'right',
                       color: COL.nage, softColor: COL.nageSoft, label: 'nage' }),
          makeFigure({ pos: [ukeX, 0, 0], facing: -Math.PI / 2, frontFoot: 'right',
                       armPose: 'reach-right', markedSide: 'right',
                       color: COL.uke, softColor: COL.ukeSoft, label: 'uke' }),
        ];
        const nageHand = [-0.60, 1.05, +0.05];
        const ukeHand = [ukeX - 0.25, 1.05, +0.05];
        s.arrows.push({ from: ukeHand, to: nageHand, color: COL.accent, width: 2.2 });
        s.title = 'ai-hanmi katate-dori (Kreuzgriff)';
        s.caption = `gleiche Seite vorn · ${(t * 100).toFixed(0)}%`;
      },
    },

    'irimi-tenkan': {
      duration: 3.0, loop: true,
      build: (s, t) => {
        // Phase 1 (0..0.4): irimi-Schritt vorwärts
        // Phase 2 (0.4..1.0): tenkan-Drehung
        if (t < 0.4) {
          const tt = ease(t / 0.4);
          const np = [lerp(0, -0.30, tt), 0, lerp(0, -0.10, tt)];
          s.figures = [makeFigure({
            pos: np, facing: 0, frontFoot: 'right',
            color: COL.nage, softColor: COL.nageSoft, label: 'nage (irimi)',
          })];
          s.arrows.push({ from: [0, 0.1, 0], to: [np[0], 0.1, np[2]],
                          color: COL.accent, width: 2 });
          s.caption = `1) eintreten · ${(t * 100).toFixed(0)}%`;
        } else {
          const tt = ease((t - 0.4) / 0.6);
          const pivot = [-0.50, 0, -0.30];
          const ang = lerp(0, Math.PI, tt);
          const r = 0.30;
          const cx = pivot[0] + r * Math.sin(ang);
          const cz = pivot[2] + r * (1 - Math.cos(ang));
          s.figures = [makeFigure({
            pos: [cx, 0, cz], facing: ang,
            frontFoot: tt < 0.5 ? 'right' : 'left',
            color: COL.nage, softColor: COL.nageSoft, label: 'nage (tenkan)',
          })];
          s.arcs.push({ center: [pivot[0], 0.02, pivot[2]], radius: 0.45,
                        startDeg: 0, endDeg: 180, color: COL.accent, dashed: true });
          s.caption = `2) drehen · ${(t * 100).toFixed(0)}%`;
        }
        s.title = 'irimi-tenkan — Eintreten, dann drehen';
      },
    },

    'tai-no-henko': {
      duration: 2.6, loop: true,
      build: (s, t) => {
        const te = ease(t);
        // uke statisch, greift nages Handgelenk
        s.figures = [
          makeFigure({ pos: [+0.85, 0, 0], facing: -Math.PI / 2, frontFoot: 'right',
                       armPose: 'reach-right',
                       color: COL.uke, softColor: COL.ukeSoft, label: 'uke' }),
        ];
        // nage tritt leicht, dreht Hüfte → endet seitlich neben uke
        const startNage = [-0.85, 0, 0];
        const endNage = [-0.20, 0, +0.50];
        const np = [lerp(startNage[0], endNage[0], te), 0, lerp(startNage[2], endNage[2], te)];
        const facing = lerp(Math.PI / 2, Math.PI, te);
        s.figures.push(makeFigure({
          pos: np, facing, frontFoot: te < 0.5 ? 'right' : 'left',
          armPose: 'reach-right',
          color: COL.nage, softColor: COL.nageSoft, label: 'nage',
        }));
        const nageHand = [np[0] + Math.sin(facing) * 0.3, 1.05, np[2] - Math.cos(facing) * 0.0];
        const ukeHand = [+0.60, 1.05, +0.05];
        s.arrows.push({ from: ukeHand, to: nageHand, color: COL.accent, width: 2 });
        s.title = 'tai-no-henko — Grund-Drehübung';
        s.caption = `Drehen, Kontakt bleibt · ${(t * 100).toFixed(0)}%`;
      },
    },
  };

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
      // Animation state
      this.anim = ANIM[sceneId] || null;
      this.t = 0;
      this.playing = !!this.anim;
      this.speed = 1.0;
      this._lastFrame = 0;
      this._raf = 0;
      // Build initial frame
      if (this.anim) {
        this._rebuildAt(0);
      } else {
        const fn = SCENES[sceneId];
        if (fn) fn(this);
        else { this.caption = `Keine 3D-Szene für »${sceneId}«.`; }
      }
      this._bind();
      this._injectControls();
      this.render();
      if (this.anim && this.playing) this._startLoop();
    }
    _rebuildAt(t) {
      this.figures = []; this.arrows = []; this.arcs = [];
      this.title = ''; this.caption = '';
      this.t = Math.max(0, Math.min(1, t));
      this.anim.build(this, this.t);
    }
    _startLoop() {
      const tick = (now) => {
        if (!this.playing) { this._raf = 0; return; }
        const dt = this._lastFrame ? (now - this._lastFrame) / 1000 : 0;
        this._lastFrame = now;
        let nt = this.t + (dt * this.speed) / this.anim.duration;
        if (nt > 1) nt = this.anim.loop ? (nt - Math.floor(nt)) : 1;
        this._rebuildAt(nt);
        this.render();
        if (this.anim.loop || this.t < 1) {
          this._raf = requestAnimationFrame(tick);
        } else {
          this.playing = false;
          this._updateControlsState();
          this._raf = 0;
        }
      };
      this._lastFrame = 0;
      this._raf = requestAnimationFrame(tick);
    }
    _stopLoop() { if (this._raf) cancelAnimationFrame(this._raf); this._raf = 0; }
    play() { if (!this.anim) return; this.playing = true; this._lastFrame = 0; this._updateControlsState(); this._startLoop(); }
    pause() { this.playing = false; this._stopLoop(); this._updateControlsState(); }
    toggle() { this.playing ? this.pause() : this.play(); }
    seek(t01) { if (!this.anim) return; this.pause(); this._rebuildAt(t01); this.render(); }
    setSpeed(v) { this.speed = v; }
    _injectControls() {
      if (!this.anim) return;
      const c = this.canvas;
      const wrap = document.createElement('div');
      wrap.className = 'scene-controls';
      wrap.innerHTML = `
        <button type="button" class="sc-play" title="Abspielen / Pause">⏸</button>
        <input type="range" class="sc-seek" min="0" max="1000" value="0" step="1" title="Position">
        <select class="sc-speed" title="Geschwindigkeit">
          <option value="0.5">0.5×</option>
          <option value="1" selected>1×</option>
          <option value="1.5">1.5×</option>
          <option value="2">2×</option>
        </select>
        <span class="sc-status muted small">▶</span>`;
      // Einfügen direkt nach dem Canvas
      c.insertAdjacentElement('afterend', wrap);
      this.controls = wrap;
      const btn = wrap.querySelector('.sc-play');
      const seek = wrap.querySelector('.sc-seek');
      const speed = wrap.querySelector('.sc-speed');
      btn.addEventListener('click', () => this.toggle());
      seek.addEventListener('input', () => this.seek(seek.value / 1000));
      speed.addEventListener('change', () => this.setSpeed(parseFloat(speed.value)));
      this._updateControlsState();
      // Synchronisiere Seek-Slider mit Animation
      this._tickerSync = setInterval(() => {
        if (!this.controls) return;
        seek.value = Math.round(this.t * 1000);
        const status = wrap.querySelector('.sc-status');
        if (status) status.textContent = this.playing ? '▶' : '⏸';
      }, 100);
    }
    _updateControlsState() {
      if (!this.controls) return;
      const btn = this.controls.querySelector('.sc-play');
      if (btn) btn.textContent = this.playing ? '⏸' : '▶';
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
