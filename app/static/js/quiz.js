// Quiz-Frontend: holt Fragen vom /api/question-Endpoint, sendet Antworten an /api/answer.
(function () {
  const modeGrid = document.querySelector('.mode-grid');
  const levelSel = document.getElementById('levelFilter');
  const catSel = document.getElementById('categoryFilter');
  const area = document.getElementById('quiz-area');
  const promptEl = document.getElementById('quiz-prompt');
  const hintEl = document.getElementById('quiz-hint');
  const inputArea = document.getElementById('quiz-input-area');
  const submitBtn = document.getElementById('quiz-submit');
  const nextBtn = document.getElementById('quiz-next');
  const stopBtn = document.getElementById('quiz-stop');
  const feedbackEl = document.getElementById('quiz-feedback');
  const progressEl = document.getElementById('quiz-progress');
  const summaryEl = document.getElementById('quiz-summary');
  const summaryText = document.getElementById('summary-text');

  let currentMode = null;
  let currentQuestion = null;
  let session = { id: null, answered: 0, correct: 0, close: 0, started: null };

  if (!modeGrid) return;

  modeGrid.querySelectorAll('.mode-btn').forEach(b => {
    b.addEventListener('click', () => startSession(b.dataset.mode, b));
  });
  submitBtn.addEventListener('click', submitAnswer);
  nextBtn.addEventListener('click', nextQuestion);
  stopBtn.addEventListener('click', stopSession);

  async function startSession(mode, btn) {
    modeGrid.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentMode = mode;
    session = { id: null, answered: 0, correct: 0, close: 0, started: Date.now() };
    summaryEl.hidden = true;
    area.hidden = false;
    try {
      const r = await fetch('/api/session/start', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mode, level: levelFilterValue(), category: catFilterValue() }),
      });
      const j = await r.json();
      session.id = j.session_id;
    } catch (_) {}
    nextQuestion();
  }

  async function nextQuestion() {
    nextBtn.hidden = true;
    submitBtn.hidden = false;
    feedbackEl.classList.remove('visible', 'correct', 'close', 'wrong', 'empty');
    feedbackEl.innerHTML = '';
    promptEl.textContent = 'Lade …';
    hintEl.textContent = '';
    inputArea.innerHTML = '';
    try {
      const r = await fetch('/api/question', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mode: currentMode, level: levelFilterValue(), category: catFilterValue(),
        }),
      });
      currentQuestion = await r.json();
      renderQuestion(currentQuestion);
    } catch (e) {
      promptEl.textContent = 'Fehler beim Laden der Frage.';
    }
    updateProgress();
  }

  function renderQuestion(q) {
    promptEl.textContent = q.prompt;
    hintEl.textContent = q.hint || (q.hint_category ? 'Kategorie: ' + q.hint_category : '');
    inputArea.innerHTML = '';
    const m = q.mode;
    if (m === 'meaning_to_term' || m === 'scenario') {
      const i = mkInput('text', 'antwort', 'z. B. ai-hanmi');
      inputArea.appendChild(i);
      i.focus();
    } else if (m === 'term_to_meaning') {
      const t = mkTextarea('antwort', 'Kurze Erklärung in 1–2 Sätzen …');
      inputArea.appendChild(t);
      t.focus();
    } else if (m === 'contrast') {
      const t = mkTextarea('antwort', 'Worin unterscheiden sich die beiden Begriffe?');
      inputArea.appendChild(t);
      t.focus();
    } else if (m === 'mc_meaning_to_term' || m === 'lr_drill') {
      q.options.forEach(o => {
        const b = document.createElement('button');
        b.className = 'mc-option';
        b.dataset.optionId = o.id;
        b.textContent = o.term;
        b.addEventListener('click', () => {
          inputArea.querySelectorAll('.mc-option').forEach(e => e.classList.remove('selected'));
          b.classList.add('selected');
        });
        inputArea.appendChild(b);
      });
    } else if (m === 'mc_term_to_meaning') {
      q.options.forEach(o => {
        const b = document.createElement('button');
        b.className = 'mc-option';
        b.dataset.optionId = o.id;
        b.textContent = o.text;
        b.addEventListener('click', () => {
          inputArea.querySelectorAll('.mc-option').forEach(e => e.classList.remove('selected'));
          b.classList.add('selected');
        });
        inputArea.appendChild(b);
      });
    } else if (m === 'true_false') {
      ['wahr', 'falsch'].forEach(v => {
        const b = document.createElement('button');
        b.className = 'mc-option';
        b.dataset.truth = v === 'wahr' ? 'true' : 'false';
        b.textContent = v;
        b.addEventListener('click', () => {
          inputArea.querySelectorAll('.mc-option').forEach(e => e.classList.remove('selected'));
          b.classList.add('selected');
        });
        inputArea.appendChild(b);
      });
    }
  }

  async function submitAnswer() {
    if (!currentQuestion) return;
    const payload = {
      mode: currentQuestion.mode,
      question: currentQuestion.prompt,
      session_id: session.id,
      meta: currentQuestion.meta,
    };
    const m = currentQuestion.mode;
    if (m === 'meaning_to_term' || m === 'scenario') {
      const v = inputArea.querySelector('input[name=antwort]');
      payload.answer = v ? v.value : '';
      payload.expected_term_id = currentQuestion.expected_term_id;
    } else if (m === 'term_to_meaning') {
      const v = inputArea.querySelector('textarea[name=antwort]');
      payload.answer = v ? v.value : '';
      payload.expected_term_id = currentQuestion.expected_term_id;
    } else if (m === 'contrast') {
      const v = inputArea.querySelector('textarea[name=antwort]');
      payload.answer = v ? v.value : '';
      payload.expected_pair = currentQuestion.expected_pair;
    } else if (m === 'mc_meaning_to_term' || m === 'mc_term_to_meaning' || m === 'lr_drill') {
      const sel = inputArea.querySelector('.mc-option.selected');
      payload.selected_id = sel ? sel.dataset.optionId : null;
      payload.expected_term_id = currentQuestion.expected_term_id;
      payload.answer = sel ? sel.textContent : '';
    } else if (m === 'true_false') {
      const sel = inputArea.querySelector('.mc-option.selected');
      payload.selected_truth = sel ? (sel.dataset.truth === 'true') : null;
      payload.expected_truth = currentQuestion.expected_truth;
      payload.expected_term_id = currentQuestion.expected_term_id;
      payload.answer = sel ? sel.textContent : '';
    }
    const r = await fetch('/api/answer', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const res = await r.json();
    renderFeedback(res);
    session.answered += 1;
    if (res.verdict === 'correct') session.correct += 1;
    else if (res.verdict === 'close') session.close += 1;
    updateProgress();
    submitBtn.hidden = true;
    nextBtn.hidden = false;
    nextBtn.focus();
  }

  function renderFeedback(res) {
    feedbackEl.classList.add('visible');
    feedbackEl.classList.add(res.verdict);
    const verdictText = {
      correct: 'Richtig',
      close: 'Fast richtig',
      wrong: 'Nicht ganz',
      empty: 'Keine Antwort erfasst',
    }[res.verdict] || res.verdict;
    const html = [];
    html.push(`<h4>${verdictText}</h4>`);
    if (res.canonical_answer) {
      html.push(`<p>Korrekte Form: <span class="canonical">${escapeHtml(res.canonical_answer)}</span></p>`);
    }
    if (res.explanation) {
      html.push(`<p>${escapeHtml(res.explanation).replace(/\n/g, '<br>')}</p>`);
    }
    if (res.contrasts && res.contrasts.length) {
      html.push('<div class="contrasts"><strong>Oft verwechselt mit:</strong><ul>');
      res.contrasts.forEach(c => {
        html.push(`<li><a href="/term/${c.id}"><strong>${escapeHtml(c.term)}</strong></a> — ${escapeHtml(c.short_definition_de || '')}</li>`);
      });
      html.push('</ul></div>');
    }
    if (res.follow_up) {
      html.push(`<p class="followup">${escapeHtml(res.follow_up)}</p>`);
    }
    feedbackEl.innerHTML = html.join('');
    // Aussprache der kanonischen Form, sofern Audio aktiviert
    if (res.canonical_answer && window.aikidoSpeak && window.aikidoAudioEnabled && window.aikidoAudioEnabled()) {
      // Nur den japanischen Begriff sprechen, nicht z.B. "wahr/falsch"
      const looksJapanese = /^[a-zäöüß\-\s]+$/i.test(res.canonical_answer) && res.canonical_answer.length <= 40;
      if (looksJapanese) setTimeout(() => window.aikidoSpeak(res.canonical_answer, 'ja-JP'), 200);
    }
    // Mark MC correctness visually
    const mc = inputArea.querySelectorAll('.mc-option');
    if (mc.length) {
      mc.forEach(el => {
        if (el.dataset.optionId === (res.matched_term_id || res.canonical_answer)) {
          // not precise enough; fall back: highlight selected
        }
      });
      // highlight selected and correct
      const selected = inputArea.querySelector('.mc-option.selected');
      if (selected) {
        if (res.verdict === 'correct') selected.classList.add('correct');
        else selected.classList.add('wrong');
      }
      if (currentQuestion.mode !== 'true_false') {
        mc.forEach(el => {
          if (el.dataset.optionId === currentQuestion.expected_term_id) {
            el.classList.add('correct');
          }
        });
      }
      mc.forEach(el => el.disabled = true);
    }
  }

  function updateProgress() {
    if (!progressEl) return;
    progressEl.textContent = `Beantwortet: ${session.answered} · Richtig: ${session.correct}${session.close ? ' · Fast: ' + session.close : ''}`;
  }

  async function stopSession() {
    if (session.id) {
      try { await fetch('/api/session/' + session.id + '/end', { method: 'POST' }); } catch (_) {}
    }
    area.hidden = true;
    summaryEl.hidden = false;
    const pct = session.answered ? Math.round((session.correct / session.answered) * 100) : 0;
    summaryText.textContent = `Session: ${session.answered} Fragen, ${session.correct} richtig (${pct}%)${session.close ? ', ' + session.close + ' fast richtig' : ''}.`;
  }

  function mkInput(type, name, placeholder) {
    const i = document.createElement('input');
    i.type = type; i.name = name; i.placeholder = placeholder;
    i.addEventListener('keydown', e => { if (e.key === 'Enter') submitAnswer(); });
    return i;
  }
  function mkTextarea(name, placeholder) {
    const t = document.createElement('textarea');
    t.name = name; t.placeholder = placeholder;
    t.addEventListener('keydown', e => {
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) submitAnswer();
    });
    return t;
  }
  function levelFilterValue() {
    const v = levelSel && levelSel.value;
    return v ? parseInt(v, 10) : null;
  }
  function catFilterValue() {
    return (catSel && catSel.value) || null;
  }
  function escapeHtml(s) {
    return String(s || '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }
})();
