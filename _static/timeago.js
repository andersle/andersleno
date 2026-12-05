// Replace the text of <time class="timeago" datetime="..."> elements
// with a relative time such as "3 years ago".
document.addEventListener("DOMContentLoaded", () => {
  const units = [
    ["year", 365 * 24 * 3600],
    ["month", 30 * 24 * 3600],
    ["day", 24 * 3600],
    ["hour", 3600],
    ["minute", 60],
  ];
  const formatter = new Intl.RelativeTimeFormat("en", { numeric: "auto" });
  document.querySelectorAll("time.timeago").forEach((element) => {
    const raw = element.getAttribute("datetime") || "";
    const date = new Date(raw.trim().replace(" ", "T"));
    if (Number.isNaN(date.getTime())) {
      return;
    }
    const seconds = (date.getTime() - Date.now()) / 1000;
    element.title = raw;
    for (const [unit, size] of units) {
      if (Math.abs(seconds) >= size) {
        element.textContent = formatter.format(Math.round(seconds / size), unit);
        return;
      }
    }
    element.textContent = "just now";
  });
});
