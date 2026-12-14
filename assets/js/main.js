// Limba: cine are româna în browser și intră pe prima pagină în engleză e trimis o dată la cea în română.
// Alegerea făcută cu legătura de limbă din antet se ține minte și are întâietate.
(function () {
  var cheie = "ratres-limba";
  document.querySelectorAll("a.limba").forEach(function (a) {
    a.addEventListener("click", function () {
      try { localStorage.setItem(cheie, a.getAttribute("hreflang")); } catch (e) {}
    });
  });
  if (!document.documentElement.hasAttribute("data-acasa-en")) return;
  if (location.search.indexOf("lang=en") >= 0) {
    try { localStorage.setItem(cheie, "en"); } catch (e) {}
    return;
  }
  var ales = null;
  try { ales = localStorage.getItem(cheie); } catch (e) {}
  if (ales) { if (ales === "ro") location.replace("lang/ro/"); return; }
  var limbi = navigator.languages || [navigator.language || ""];
  if (limbi.length && /^ro\b/i.test(limbi[0])) location.replace("lang/ro/");
})();

// Prima pagină: căutarea din lista de exemplu, ca în Ratres. Fiecare cuvânt căutat trebuie să înceapă un cuvânt
// din nume, locație, categorie sau stare; numerele se potrivesc doar întregi, iar o locație scrisă întreagă
// („cutia 2”) înseamnă chiar locul acela. Diacriticele nu contează.
(function () {
  var input = document.getElementById("cauta");
  if (!input) return;
  var lista = document.getElementById("lista"), rez = document.getElementById("rezumat");
  var randuri = [].slice.call(lista.querySelectorAll("li"));
  var fara = function (s) { return s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); };
  var cuvinte = function (s) { return fara(s).split(/[^a-z0-9]+/).filter(Boolean); };
  var esc = function (s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var locuri = [];
  randuri.forEach(function (li) {
    var b = li.querySelector("b");
    li._nume = b.textContent;
    li._loc = li.getAttribute("data-loc");
    li._cuv = cuvinte(li.textContent);
    if (locuri.indexOf(li._loc) < 0) locuri.push(li._loc);
  });
  locuri.sort(function (a, b) { return b.length - a.length; });
  var gol = document.createElement("li");
  gol.className = "gol";
  gol.textContent = lista.getAttribute("data-gol");
  gol.hidden = true;
  lista.appendChild(gol);
  var t = function (k, n, loc) { return rez.getAttribute("data-" + k).replace("{n}", n).replace("{loc}", loc || ""); };
  var arata = function (anim) {
    var text = " " + cuvinte(input.value).join(" ") + " ", loc = null;
    locuri.some(function (l) { var x = " " + cuvinte(l).join(" ") + " "; if (text.indexOf(x) >= 0) { loc = l; text = text.replace(x, " "); return true; } return false; });
    var q = text.split(" ").filter(Boolean), gasite = [], unde = [];
    randuri.forEach(function (li) {
      var ok = (!loc || li._loc === loc) && q.every(function (w) {
        return li._cuv.some(function (x) { return /^\d+$/.test(w) ? x === w : x.indexOf(w) === 0; });
      });
      li.hidden = !ok;
      li.classList.remove("nou");
      if (ok) {
        if (anim) { li.style.setProperty("--i", gasite.length); void li.offsetWidth; li.classList.add("nou"); }
        gasite.push(li);
        if (unde.indexOf(li._loc) < 0) unde.push(li._loc);
      }
      li.querySelector("b").innerHTML = li._nume.split(" ").map(function (c) {
        return q.some(function (w) { return !/^\d+$/.test(w) && fara(c).indexOf(w) === 0; }) ? "<mark>" + esc(c) + "</mark>" : esc(c);
      }).join(" ");
    });
    gol.hidden = gasite.length > 0;
    if (!q.length && !loc) rez.textContent = t("total", randuri.length);
    else if (!gasite.length) rez.textContent = t("zero");
    else rez.textContent = (gasite.length === 1 ? t("unu") : t("mai", gasite.length))
      + (unde.length === 1 ? t(gasite.length === 1 ? "intr" : "toate", 0, unde[0]) : t("locuri", unde.length));
  };
  input.addEventListener("input", function () { arata(true); });
  document.querySelectorAll(".sugestii button").forEach(function (b) {
    b.addEventListener("click", function () { atins = true; input.value = b.textContent; arata(true); input.focus(); });
  });
  // la început, „ssd” se scrie singur, până când atingi câmpul
  var atins = false;
  input.addEventListener("focus", function () { atins = true; });
  var scrie = function (k) {
    if (atins) return;
    input.value = "ssd".slice(0, k);
    arata(k === 3);
    if (k < 3) setTimeout(function () { scrie(k + 1); }, 180);
  };
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) { input.value = "ssd"; arata(false); }
  else setTimeout(function () { scrie(1); }, 1200);
})();

// Comanda de instalare se poate copia; butonul apare doar unde merge copierea.
document.querySelectorAll(".copiaza").forEach(function (b) {
  if (!navigator.clipboard) return;
  b.hidden = false;
  var text = b.textContent;
  b.addEventListener("click", function () {
    navigator.clipboard.writeText(b.getAttribute("data-cmd")).then(function () {
      b.textContent = b.getAttribute("data-copiat");
      setTimeout(function () { b.textContent = text; }, 1800);
    }, function () {});
  });
});

// Sertarele se deschid cu mișcare doar când le tragi tu, nu la încărcarea paginii.
document.querySelectorAll("details.sertar").forEach(function (d) {
  d.addEventListener("toggle", function () { d.classList.add("anim"); });
});

// Lumina de pe dale urmează mouse-ul.
document.querySelectorAll(".dala").forEach(function (d) {
  d.addEventListener("pointermove", function (e) {
    var r = d.getBoundingClientRect();
    d.style.setProperty("--x", (e.clientX - r.left) + "px");
    d.style.setProperty("--y", (e.clientY - r.top) + "px");
  });
});

// Secțiunile apar pe rând, iar fereastra se așază pe raft pe măsură ce derulezi; nimic din toate astea la „mișcare redusă”.
(function () {
  if (!document.querySelector(".acasa") || matchMedia("(prefers-reduced-motion: reduce)").matches || !("IntersectionObserver" in window)) return;
  document.documentElement.classList.add("js");
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("vazut"); io.unobserve(e.target); } });
  }, { threshold: 0.12 });
  document.querySelectorAll(".apare").forEach(function (x) { io.observe(x); });
  var raft = document.querySelector(".pe-raft"), cadru = 0;
  if (!raft) return;
  var asaza = function () {
    var b = raft.getBoundingClientRect(), h = innerHeight;
    var p = Math.min(1, Math.max(0, (h - b.top) / (h * 0.8)));
    raft.style.setProperty("--inclinare", (20 * (1 - p)).toFixed(2) + "deg");
  };
  addEventListener("scroll", function () { cancelAnimationFrame(cadru); cadru = requestAnimationFrame(asaza); }, { passive: true });
  asaza();
})();
