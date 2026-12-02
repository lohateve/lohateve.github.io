/* 導覽選單（窄屏） */
(function () {
  "use strict";
  var panel = document.getElementById("nav-panel");
  var openBtn = document.querySelector(".nav__toggle");
  var closeBtn = document.querySelector(".nav__close");
  if (!panel || !openBtn) return;
  function close() {
    panel.classList.remove("is-open");
    openBtn.setAttribute("aria-expanded", "false");
    document.body.classList.remove("nav-open");
  }
  function open() {
    panel.classList.add("is-open");
    openBtn.setAttribute("aria-expanded", "true");
    document.body.classList.add("nav-open");
    if (closeBtn) closeBtn.focus();
  }
  openBtn.addEventListener("click", open);
  if (closeBtn) closeBtn.addEventListener("click", close);
  panel.querySelectorAll("a").forEach(function (a) {
    a.addEventListener("click", close);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") close();
  });
})();
