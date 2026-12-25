/* What reaches the other company? Results follow ADK 2.17.1 as measured with RemoteA2aAgent. */
(function () {
  var FACTS = ["The part number", "The quantity", "The technician's name and site", "The contract number", "What your own stock check said"];
  var WAYS = {
    line: { label: "My code writes one line", cross: [1, 1, 0, 0, 0], right: "two", why: "Only what the line has room for can leave: a part and a quantity." },
    note: { label: "The desk agent writes a note", cross: [1, 1, 2, 2, 2], right: "maybe", why: "The model decides what goes in the note. It may leave the private parts out, but nothing stops it from adding them." },
    talk: { label: "Hand over the conversation", cross: [1, 1, 1, 1, 1], right: "all", why: "ADK's default handover sends the conversation so far, including tool results. Asking to keep a number private changes nothing." }
  };
  if (typeof module !== "undefined") { module.exports = { WAYS: WAYS, FACTS: FACTS }; return; }
  var root = document.getElementById("crossing");
  if (!root) return;
  root.innerHTML = "<h4>What will the supplier read?</h4>" +
    "<label>How the desk asks the supplier<select data-k=\"way\">" + Object.keys(WAYS).map(function (k) { return '<option value="' + k + '">' + WAYS[k].label + "</option>"; }).join("") + "</select></label>" +
    '<p class="cost-foot">Mei gives a name, a site, a contract number, a part and a quantity. The desk has already checked its own stock. Guess first:</p>' +
    '<div class="rec-pick"><button type="button" class="btn" data-g="two">Only part and quantity</button><button type="button" class="btn" data-g="all">All five facts</button><button type="button" class="btn" data-g="maybe">Nobody can promise</button></div>' +
    '<ol class="rec-list" hidden></ol><div class="cost-out" aria-live="polite" hidden></div>' +
    '<p class="cost-foot">Measured on ADK 2.17.1 on 25 December 2026.</p>';
  var way = root.querySelector("select"), list = root.querySelector(".rec-list"), out = root.querySelector(".cost-out");
  way.addEventListener("change", function () { list.hidden = out.hidden = true; });
  root.querySelector(".rec-pick").addEventListener("click", function (e) {
    var b = e.target.closest("[data-g]");
    if (!b) return;
    var w = WAYS[way.value], says = ["Stays home", "Goes out", "Unsure"];
    list.innerHTML = FACTS.map(function (f, i) { return '<li class="' + ["", "rec-a", "rec-g"][w.cross[i]] + '"><b class="rec-who">' + says[w.cross[i]] + "</b><span>" + f + "</span></li>"; }).join("");
    out.innerHTML = "<strong>" + (b.dataset.g === w.right ? "Yes, you saw it." : "Not this time.") + "</strong> " + w.why;
    list.hidden = out.hidden = false;
  });
})();
