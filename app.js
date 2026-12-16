/* 글쓰는 마케터, 김현아 — portfolio interactions */
(function () {
  "use strict";

  document.documentElement.classList.add("js-anim");

  /* ---------- header / mobile nav ---------- */
  var header = document.querySelector(".site-header");
  var menuBtn = document.querySelector(".menu-toggle");
  var nav = document.getElementById("site-nav");

  function onScroll() {
    if (!header) return;
    header.classList.toggle("is-scrolled", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  function closeNav() {
    if (!nav || !menuBtn) return;
    nav.classList.remove("is-open");
    menuBtn.setAttribute("aria-expanded", "false");
  }
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) closeNav();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeNav();
    });
  }

  /* ---------- reveal on scroll ---------- */
  var revealEls = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
    );
    revealEls.forEach(function (el) {
      io.observe(el);
    });
  } else {
    revealEls.forEach(function (el) {
      el.classList.add("is-visible");
    });
  }

  /* ---------- generic filter ---------- */
  function setupFilter(sectionSelector, listSelector, itemSelector, countEl, totalLabel) {
    var section = document.querySelector(sectionSelector);
    if (!section) return;
    var list = document.querySelector(listSelector);
    var count = document.querySelector(countEl);
    var chips = Array.prototype.slice.call(section.querySelectorAll(".chips .chip"));
    var items = Array.prototype.slice.call(list.querySelectorAll(itemSelector));

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var filter = chip.getAttribute("data-filter");
        chips.forEach(function (c) {
          var active = c === chip;
          c.classList.toggle("is-active", active);
          c.setAttribute("aria-pressed", active ? "true" : "false");
        });
        var shown = 0;
        items.forEach(function (item) {
          var cats = (item.getAttribute("data-cats") || item.getAttribute("data-cat") || "").split("|");
          var match = filter === "all" || cats.indexOf(filter) !== -1;
          item.hidden = !match;
          if (match) shown++;
        });
        if (count) {
          count.textContent = (filter === "all" ? totalLabel + " " : filter + " ") + shown + "건";
        }
      });
    });
  }

  setupFilter("#overview", "#career-list", ".career-item", "#career-count", "전체");
  setupFilter("#work", "#work-grid", ".work-card", "#work-count", "전체");

  /* ---------- portfolio modal ---------- */
  var modal = document.getElementById("work-modal");
  var panel = modal ? modal.querySelector(".modal-panel") : null;
  var modalCats = document.getElementById("modal-cats");
  var modalTitle = document.getElementById("modal-title");
  var modalBody = document.getElementById("modal-body");
  var modalFoot = document.getElementById("modal-foot");
  var lastFocus = null;

  var dataEl = document.getElementById("portfolio-data");
  var PORTFOLIO = [];
  try {
    PORTFOLIO = JSON.parse(dataEl.textContent);
  } catch (err) {
    PORTFOLIO = [];
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function buildRuns(container, runs) {
    (runs || []).forEach(function (run) {
      if (run.l && run.dead) {
        var span = document.createElement("span");
        span.className = "dead-link";
        span.textContent = run.t;
        span.appendChild(el("em", null, "접속 불가"));
        container.appendChild(span);
      } else if (run.l) {
        var a = document.createElement("a");
        a.href = run.l;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = run.t;
        container.appendChild(a);
      } else {
        container.appendChild(document.createTextNode(run.t));
      }
    });
  }

  function openModal(index) {
    var item = PORTFOLIO[index];
    if (!item || !modal) return;
    lastFocus = document.activeElement;

    modalCats.textContent = "";
    (item.cats || []).forEach(function (c) {
      modalCats.appendChild(el("span", null, c));
    });
    modalTitle.textContent = item.title;

    modalBody.textContent = "";
    var imgIndex = 0;
    (item.desc || []).forEach(function (block) {
      if (block.type === "p") {
        var p = el("p");
        buildRuns(p, block.runs);
        modalBody.appendChild(p);
      } else if (block.type === "divider") {
        modalBody.appendChild(el("hr"));
      } else if (block.type === "image") {
        var src = (item.images || [])[imgIndex++];
        if (!src) return;
        var img = document.createElement("img");
        img.src = src;
        img.alt = item.title + " 작업 이미지";
        img.loading = "lazy";
        img.decoding = "async";
        modalBody.appendChild(img);
      } else if (block.type === "file") {
        var file = document.createElement("a");
        file.className = "modal-file";
        file.href = block.href;
        file.setAttribute("download", "");
        file.appendChild(el("b", null, "첨부파일"));
        file.appendChild(document.createTextNode(block.name));
        modalBody.appendChild(file);
      }
    });

    modalFoot.textContent = "";
    if (item.url && item.linkDead) {
      var deadSpan = document.createElement("span");
      deadSpan.className = "dead-link modal-link";
      deadSpan.textContent = "작업 링크";
      deadSpan.appendChild(el("em", null, "접속 불가"));
      modalFoot.appendChild(deadSpan);
      modalFoot.appendChild(el("span", "modal-note", "원본 페이지가 닫혀 지금은 열리지 않습니다"));
    } else if (item.url) {
      var link = document.createElement("a");
      link.className = "modal-link";
      link.href = item.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = "작업 링크 보기 ↗";
      modalFoot.appendChild(link);
      modalFoot.appendChild(el("span", "modal-note", "새 창에서 열립니다"));
    }

    modal.hidden = false;
    document.body.classList.add("no-scroll");
    modalBody.scrollTop = 0;
    panel.scrollTop = 0;
    panel.focus();
  }

  function closeModal() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    document.body.classList.remove("no-scroll");
    if (lastFocus && typeof lastFocus.focus === "function") lastFocus.focus();
  }

  if (modal) {
    document.getElementById("work-grid").addEventListener("click", function (e) {
      var card = e.target.closest(".work-card");
      if (!card) return;
      openModal(parseInt(card.getAttribute("data-index"), 10));
    });

    modal.addEventListener("click", function (e) {
      if (e.target.closest("[data-close]")) closeModal();
    });

    document.addEventListener("keydown", function (e) {
      if (modal.hidden) return;
      if (e.key === "Escape") {
        closeModal();
        return;
      }
      if (e.key === "Tab") {
        var focusables = panel.querySelectorAll(
          'a[href], button:not([disabled]), img, [tabindex]:not([tabindex="-1"])'
        );
        if (!focusables.length) return;
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        if (e.shiftKey && (document.activeElement === first || document.activeElement === panel)) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    });
  }
})();
