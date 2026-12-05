// Arrow buttons for the row of recent posts on the front page. The row
// is an ordinary scrollable element, so it also works without this
// script (and with touch or the keyboard).
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll(".recent-posts").forEach(function (container) {
    var row = container.querySelector(".recent-posts-row");
    var previous = container.querySelector(".recent-posts-prev");
    var next = container.querySelector(".recent-posts-next");
    if (!row || !previous || !next) {
      return;
    }

    function update() {
      var end = row.scrollWidth - row.clientWidth;
      previous.hidden = row.scrollLeft <= 1;
      next.hidden = row.scrollLeft >= end - 1;
    }

    function step(direction) {
      var item = row.querySelector(".recent-posts-item");
      var gap = parseFloat(getComputedStyle(row).columnGap) || 0;
      var distance = item ? item.getBoundingClientRect().width + gap : row.clientWidth;
      row.scrollBy({ left: direction * distance, behavior: "smooth" });
    }

    previous.addEventListener("click", function () { step(-1); });
    next.addEventListener("click", function () { step(1); });
    row.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    container.classList.add("recent-posts-scripted");
    update();
  });
});
