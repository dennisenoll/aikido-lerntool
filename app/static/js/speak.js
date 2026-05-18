// Aussprache von Aikido-Begriffen via Web Speech API (kostenlos, lokal, im Browser).
// Bevorzugt japanische Stimme; Fallback auf deutsche / default.
(function () {
  'use strict';
  const supported = ('speechSynthesis' in window) && ('SpeechSynthesisUtterance' in window);
  if (!supported) {
    document.documentElement.classList.add('no-speech');
    return;
  }

  let voices = [];
  let jpVoice = null;
  let deVoice = null;

  function loadVoices() {
    voices = window.speechSynthesis.getVoices();
    jpVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith('ja')) || null;
    deVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith('de')) || null;
  }
  loadVoices();
  if (window.speechSynthesis.onvoiceschanged !== undefined) {
    window.speechSynthesis.onvoiceschanged = loadVoices;
  }

  function speak(text, lang = 'ja-JP') {
    if (!supported || !text) return;
    try {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = lang;
      u.rate = 0.9;
      u.pitch = 1.0;
      // bevorzugt Stimme passend zur Sprache
      if (lang.toLowerCase().startsWith('ja') && jpVoice) u.voice = jpVoice;
      else if (lang.toLowerCase().startsWith('de') && deVoice) u.voice = deVoice;
      window.speechSynthesis.speak(u);
    } catch (e) { /* still */ }
  }

  // Globaler Click-Handler für alle Aussprache-Buttons
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.speak-btn');
    if (!btn) return;
    e.preventDefault();
    e.stopPropagation();
    const text = btn.dataset.text || btn.getAttribute('aria-label') || '';
    const lang = btn.dataset.lang || 'ja-JP';
    speak(text, lang);
    btn.classList.add('speaking');
    setTimeout(() => btn.classList.remove('speaking'), 700);
  });

  // Auto-Sprechen, wenn andere Skripte das auslösen wollen
  window.aikidoSpeak = speak;

  // Audio-Toggle: localStorage-gesteuert
  window.aikidoAudioEnabled = () => localStorage.getItem('aikido_audio') !== 'off';
  window.aikidoToggleAudio = () => {
    const cur = window.aikidoAudioEnabled();
    localStorage.setItem('aikido_audio', cur ? 'off' : 'on');
    return !cur;
  };
})();
