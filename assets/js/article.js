(function () {
  var toc = document.querySelector(".toc");
  if (!toc) return;
  var btn = toc.querySelector(".toc-toggle");
  var mq = window.matchMedia("(max-width: 1279px)");
  function sync() {
    var small = mq.matches;
    toc.classList.toggle("is-collapsed", small);
    btn.setAttribute("aria-expanded", small ? "false" : "true");
  }
  sync();
  if (mq.addEventListener) mq.addEventListener("change", sync);
  btn.addEventListener("click", function () {
    if (!mq.matches) return;
    var c = toc.classList.toggle("is-collapsed");
    btn.setAttribute("aria-expanded", c ? "false" : "true");
  });
  toc.addEventListener("click", function (ev) {
    if (mq.matches && ev.target.closest("a")) {
      toc.classList.add("is-collapsed");
      btn.setAttribute("aria-expanded", "false");
    }
  });
  var links = [].slice.call(toc.querySelectorAll("a"));
  var map = {};
  links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
  if (!("IntersectionObserver" in window)) return;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (en.isIntersecting && map[en.target.id]) {
        links.forEach(function (a) { a.classList.remove("is-active"); });
        map[en.target.id].classList.add("is-active");
      }
    });
  }, { rootMargin: "-20% 0px -70% 0px" });
  Object.keys(map).forEach(function (id) {
    var el = document.getElementById(id);
    if (el) io.observe(el);
  });
})();
