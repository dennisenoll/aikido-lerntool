// Shared small helpers.
(function () {
  // Autofocus on first input with [autofocus]
  const af = document.querySelector('[autofocus]');
  if (af && document.activeElement !== af) af.focus();
})();
