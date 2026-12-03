/* HOME 待售輪播：scroll-snap，不自動播放 */
(function () {
  "use strict";
  function init(root) {
    var vp = root.querySelector(".carousel-viewport");
    var track = root.querySelector(".carousel-track");
    if (!vp || !track) return;
    var section = root.closest(".home-pick") || root.parentElement || root;
    var prev = section.querySelector(".carousel-btn[data-dir='-1']");
    var next = section.querySelector(".carousel-btn[data-dir='1']");

    function step() {
      var card = track.querySelector(".listing-card");
      if (!card) return vp.clientWidth;
      var styles = window.getComputedStyle(track);
      var gap = parseFloat(styles.columnGap || styles.gap) || 0;
      return card.getBoundingClientRect().width + gap;
    }
    function go(dir) {
      vp.scrollBy({ left: dir * step(), behavior: "smooth" });
    }
    function update() {
      var max = Math.max(0, vp.scrollWidth - vp.clientWidth - 2);
      if (prev) prev.disabled = vp.scrollLeft <= 2;
      if (next) next.disabled = vp.scrollLeft >= max;
    }
    if (prev) prev.addEventListener("click", function () { go(-1); });
    if (next) next.addEventListener("click", function () { go(1); });
    vp.addEventListener("scroll", update, { passive: true });
    vp.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        go(e.key === "ArrowRight" ? 1 : -1);
      }
    });
    window.addEventListener("resize", update);
    update();
  }
  document.querySelectorAll("[data-carousel]").forEach(init);
})();
