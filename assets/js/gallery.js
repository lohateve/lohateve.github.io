/* 照片集燈箱：左右切換、Esc、鍵盤、滑動、焦點管理 */
(function () {
  "use strict";
  document.documentElement.classList.add("js");

  var gridImgs = document.querySelectorAll(".photo-grid__item img");
  for (var g = 0; g < gridImgs.length; g++) {
    (function (img) {
      function show() {
        img.classList.add("is-in");
      }
      if (img.complete && img.naturalWidth) show();
      else {
        img.addEventListener("load", show, { once: true });
        img.addEventListener("error", show, { once: true });
      }
    })(gridImgs[g]);
  }

  var items = Array.prototype.slice.call(document.querySelectorAll("[data-gallery]"));
  if (!items.length) return;

  var box = document.createElement("div");
  box.className = "lb";
  box.setAttribute("role", "dialog");
  box.setAttribute("aria-modal", "true");
  box.setAttribute("aria-label", "照片預覽");
  box.setAttribute("tabindex", "-1");
  box.innerHTML =
    '<button type="button" class="lb-btn lb-close" aria-label="關閉">×</button>' +
    '<button type="button" class="lb-btn lb-prev" aria-label="上一張">‹</button>' +
    '<div class="lb-stage"><img alt=""></div>' +
    '<button type="button" class="lb-btn lb-next" aria-label="下一張">›</button>' +
    '<p class="lb-cap"></p>';
  document.body.appendChild(box);

  var img = box.querySelector("img");
  var cap = box.querySelector(".lb-cap");
  var btnClose = box.querySelector(".lb-close");
  var btnPrev = box.querySelector(".lb-prev");
  var btnNext = box.querySelector(".lb-next");
  var i = 0;
  var lastFocus = null;
  var startX = 0;
  var startY = 0;

  function srcOf(el) {
    if (el.tagName === "A") return el.getAttribute("href") || "";
    return el.currentSrc || el.src || "";
  }

  function altOf(el) {
    return (
      el.getAttribute("data-caption") ||
      (el.querySelector && el.querySelector("img") && el.querySelector("img").alt) ||
      el.alt ||
      ""
    );
  }

  function preload(index) {
    var el = items[(index + items.length) % items.length];
    if (!el) return;
    var s = srcOf(el);
    if (!s) return;
    var pre = new Image();
    pre.src = s;
  }

  function show(index) {
    i = (index + items.length) % items.length;
    var el = items[i];
    img.src = srcOf(el);
    img.alt = altOf(el);
    cap.textContent = altOf(el);
    var many = items.length > 1;
    btnPrev.hidden = !many;
    btnNext.hidden = !many;
    if (many) {
      preload(i + 1);
      preload(i - 1);
    }
  }

  function focusables() {
    return Array.prototype.slice.call(
      box.querySelectorAll('button:not([hidden]), [href], [tabindex]:not([tabindex="-1"])')
    ).filter(function (el) {
      return !el.disabled && el.offsetParent !== null;
    });
  }

  function open(index) {
    lastFocus = document.activeElement;
    show(index);
    box.classList.add("is-open");
    document.body.classList.add("lb-on");
    requestAnimationFrame(function () {
      btnClose.focus();
    });
  }

  function close() {
    if (!box.classList.contains("is-open")) return;
    box.classList.remove("is-open");
    document.body.classList.remove("lb-on");
    img.src = "";
    if (lastFocus && typeof lastFocus.focus === "function") {
      lastFocus.focus();
    }
  }

  items.forEach(function (el, idx) {
    el.addEventListener("click", function (e) {
      e.preventDefault();
      open(idx);
    });
  });

  btnClose.addEventListener("click", function (e) {
    e.stopPropagation();
    close();
  });
  btnPrev.addEventListener("click", function (e) {
    e.stopPropagation();
    show(i - 1);
  });
  btnNext.addEventListener("click", function (e) {
    e.stopPropagation();
    show(i + 1);
  });
  box.addEventListener("click", function (e) {
    if (e.target === box) close();
  });

  document.addEventListener("keydown", function (e) {
    if (!box.classList.contains("is-open")) return;
    if (e.key === "Escape") {
      e.preventDefault();
      close();
      return;
    }
    if (e.key === "ArrowLeft") {
      e.preventDefault();
      show(i - 1);
      return;
    }
    if (e.key === "ArrowRight") {
      e.preventDefault();
      show(i + 1);
      return;
    }
    if (e.key === "Tab") {
      var list = focusables();
      if (!list.length) return;
      var first = list[0];
      var last = list[list.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  box.addEventListener(
    "touchstart",
    function (e) {
      if (!e.changedTouches || !e.changedTouches.length) return;
      startX = e.changedTouches[0].clientX;
      startY = e.changedTouches[0].clientY;
    },
    { passive: true }
  );
  box.addEventListener(
    "touchend",
    function (e) {
      if (!box.classList.contains("is-open")) return;
      if (!e.changedTouches || !e.changedTouches.length) return;
      var dx = e.changedTouches[0].clientX - startX;
      var dy = e.changedTouches[0].clientY - startY;
      if (Math.abs(dx) < 50 || Math.abs(dx) < Math.abs(dy)) return;
      if (dx < 0) show(i + 1);
      else show(i - 1);
    },
    { passive: true }
  );
})();
