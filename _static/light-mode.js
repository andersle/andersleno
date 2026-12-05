// The site is styled for light mode only and has no mode switcher.
// The theme remembers the mode per browser, so a visitor who selected
// dark mode on an earlier version of the site would otherwise be stuck
// with it. Reset the stored choice before the theme reads it.
(function () {
  var root = document.documentElement;
  root.dataset.mode = "light";
  root.dataset.theme = "light";
  try {
    localStorage.setItem("mode", "light");
    localStorage.setItem("theme", "light");
  } catch (error) {
    // Storage can be unavailable (e.g. private windows); nothing to reset.
  }
})();
