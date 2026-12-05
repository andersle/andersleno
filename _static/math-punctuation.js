// A line can break between inline maths and the punctuation next to it,
// which leaves a full stop or a comma alone at the start of a line (or
// an opening bracket alone at the end of one). Keep them together.
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("span.math").forEach(function (math) {
    var before = math.previousSibling;
    var after = math.nextSibling;
    var opening =
      before && before.nodeType === Node.TEXT_NODE
        ? /[(\[]+$/.exec(before.textContent)
        : null;
    var closing =
      after && after.nodeType === Node.TEXT_NODE
        ? /^[.,;:!?)\]]+/.exec(after.textContent)
        : null;
    if (!opening && !closing) {
      return;
    }
    var wrapper = document.createElement("span");
    wrapper.className = "math-nowrap";
    math.parentNode.insertBefore(wrapper, math);
    if (opening) {
      before.textContent = before.textContent.slice(0, -opening[0].length);
      wrapper.appendChild(document.createTextNode(opening[0]));
    }
    wrapper.appendChild(math);
    if (closing) {
      after.textContent = after.textContent.slice(closing[0].length);
      wrapper.appendChild(document.createTextNode(closing[0]));
    }
  });
});
