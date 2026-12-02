/* Web version of the PhD thesis: popovers for citations, footnotes and
   cross-references, a scroll-synced table of contents, and the mobile menu. */
(function () {
  "use strict";

  var pop = document.getElementById("thesis-popover");
  var hideTimer = null;
  var current = null;

  function contentFor(a) {
    var href = a.getAttribute("href") || "";
    if (a.classList.contains("cite")) {
      var li = document.getElementById("ref-" + a.getAttribute("data-ref"));
      return li ? { html: li.innerHTML, wide: false } : null;
    }
    if (a.hasAttribute("data-fn")) {
      var fn = document.getElementById("fn-" + a.getAttribute("data-fn"));
      if (!fn) return null;
      var c = fn.cloneNode(true);
      var back = c.querySelector(".fnback");
      if (back) back.remove();
      return { html: c.innerHTML, wide: false };
    }
    if (a.classList.contains("xref") && href.charAt(0) === "#") {
      var t = document.getElementById(decodeURIComponent(href.slice(1)));
      if (!t) return null;
      var fig = t.closest("figure, .equation, .tbox") || t;
      if (fig.tagName === "FIGURE") {
        var img = fig.querySelector("img");
        var cap = fig.querySelector("figcaption");
        var table = fig.querySelector("table");
        var html = "";
        if (img) html += '<img src="' + img.getAttribute("src") + '" alt="">';
        else if (table) html += '<div style="overflow:hidden;max-height:14rem">' + table.outerHTML + "</div>";
        if (cap) html += '<div class="pop-cap">' + cap.innerHTML + "</div>";
        return html ? { html: html, wide: true } : null;
      }
      if (fig.classList.contains("equation")) {
        return { html: fig.outerHTML, wide: true };
      }
      if (/^H[234]$/.test(t.tagName)) {
        var h = t.cloneNode(true);
        var hl = h.querySelector(".headerlink");
        if (hl) hl.remove();
        return { html: "<strong>" + h.innerHTML + "</strong>", wide: false };
      }
    }
    return null;
  }

  function show(a) {
    var c = contentFor(a);
    if (!c) return;
    clearTimeout(hideTimer);
    current = a;
    pop.innerHTML = c.html;
    pop.classList.toggle("wide", !!c.wide);
    pop.hidden = false;
    var r = a.getBoundingClientRect();
    var pw = pop.offsetWidth;
    var ph = pop.offsetHeight;
    var left = window.scrollX + r.left + r.width / 2 - pw / 2;
    left = Math.max(window.scrollX + 12, Math.min(left, window.scrollX + document.documentElement.clientWidth - pw - 12));
    var top = window.scrollY + r.bottom + 8;
    if (r.bottom + ph + 16 > window.innerHeight && r.top - ph - 8 > 0) {
      top = window.scrollY + r.top - ph - 8;
    }
    pop.style.left = left + "px";
    pop.style.top = top + "px";
  }

  function scheduleHide() {
    clearTimeout(hideTimer);
    hideTimer = setTimeout(function () {
      pop.hidden = true;
      current = null;
    }, 180);
  }

  var hoverCapable = window.matchMedia && window.matchMedia("(hover: hover)").matches;
  if (pop && hoverCapable) {
    document.addEventListener("mouseover", function (e) {
      var a = e.target.closest && e.target.closest(".thesis-content a.cite, .thesis-content sup.fnref a, .thesis-content a.xref");
      if (a && a !== current) show(a);
      else if (a) clearTimeout(hideTimer);
      else if (e.target.closest && e.target.closest("#thesis-popover")) clearTimeout(hideTimer);
    });
    document.addEventListener("mouseout", function (e) {
      var a = e.target.closest && e.target.closest(".thesis-content a.cite, .thesis-content sup.fnref a, .thesis-content a.xref, #thesis-popover");
      if (a) scheduleHide();
    });
    document.addEventListener("focusin", function (e) {
      var a = e.target.closest && e.target.closest(".thesis-content a.cite, .thesis-content sup.fnref a, .thesis-content a.xref");
      if (a) show(a);
    });
    document.addEventListener("focusout", scheduleHide);
  }

  // Wide tables: use the space next to the text column, then scroll if needed
  function fitTables() {
    document.querySelectorAll(".table-scroll").forEach(function (box) {
      var fig = box.closest("figure");
      if (fig) fig.classList.remove("is-wide");
      if (box.scrollWidth > box.clientWidth + 2 && fig) fig.classList.add("is-wide");
      box.classList.toggle("has-overflow", box.scrollWidth > box.clientWidth + 2);
    });
  }
  window.addEventListener("load", fitTables);
  window.addEventListener("resize", fitTables);

  // Flash the target of an in-page jump (figure, table, equation)
  function flashTarget() {
    if (!location.hash) return;
    var t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (!t) return;
    var el = t.closest("figure, .equation, .tbox");
    if (!el) return;
    el.classList.remove("highlight-target");
    void el.offsetWidth;
    el.classList.add("highlight-target");
  }
  window.addEventListener("hashchange", flashTarget);
  window.addEventListener("load", flashTarget);

  // Mobile contents toggle
  var sidebar = document.querySelector(".thesis-sidebar");
  var toggle = document.querySelector(".thesis-toc-toggle");
  if (sidebar && toggle) {
    toggle.addEventListener("click", function () {
      var open = sidebar.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    sidebar.addEventListener("click", function (e) {
      if (e.target.closest(".thesis-toc a") && sidebar.classList.contains("is-open")) {
        sidebar.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  // Scroll-synced table of contents
  var links = Array.prototype.slice.call(document.querySelectorAll(".thesis-toc a"));
  if (links.length && "IntersectionObserver" in window) {
    var byId = {};
    var heads = [];
    links.forEach(function (l) {
      var id = decodeURIComponent(l.getAttribute("href").slice(1));
      var h = document.getElementById(id);
      if (h) {
        byId[id] = l;
        heads.push(h);
      }
    });
    var active = null;
    function update() {
      var y = 120;
      var cur = heads[0];
      for (var i = 0; i < heads.length; i++) {
        if (heads[i].getBoundingClientRect().top - y <= 0) cur = heads[i];
        else break;
      }
      var l = cur && byId[cur.id];
      if (l !== active) {
        if (active) active.classList.remove("is-active");
        if (l) {
          l.classList.add("is-active");
          var nav = document.querySelector(".thesis-sidebar");
          if (nav && getComputedStyle(nav).position === "sticky" && nav.scrollHeight > nav.clientHeight) {
            var lr = l.getBoundingClientRect();
            var nr = nav.getBoundingClientRect();
            if (lr.top < nr.top + 40 || lr.bottom > nr.bottom - 40) {
              nav.scrollTop += lr.top - nr.top - nr.height / 3;
            }
          }
        }
        active = l;
      }
    }
    var ticking = false;
    window.addEventListener("scroll", function () {
      if (!ticking) {
        ticking = true;
        requestAnimationFrame(function () {
          update();
          ticking = false;
        });
      }
    }, { passive: true });
    update();
  }
})();
