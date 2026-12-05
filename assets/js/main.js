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
