/* Pull the plug: stop an order job somewhere, carry on, and see which steps run again. Follows ADK 2.17.1 as measured with a resumable app and saved sessions. */
(function () {
  var NAMES = { read: "Gemini reads the message", check: "Check the request", look: "The two lookups", decide: "Decide", ask: "Ask a person", hear: "Hear the answer", again: "Check stock again", place: "Write the order", refuse: "Refuse", aside: "Put it aside" };
  var JOBS = { small: "Order 2 pieces", big: "Order 5 pieces, and a person says yes", no: "Order 5 pieces, and a person says no", huge: "Order 500 pieces" };
  var PATH = { small: "read check look decide place", big: "read check look decide ask hear again place", no: "read check look decide ask hear aside", huge: "read check refuse" };
  var CUTS = { none: "It is never cut off", look: "During the lookups", place: "Just after the order is written" };
  function play(job, cut, number) {
    var todo = PATH[job].split(" "), runs = [[]], cutDone = false, written = 0;
    for (var i = 0; i < todo.length; i++) {
      var s = todo[i], now = runs[runs.length - 1], dies = s === cut && !cutDone;
      now.push(s + (dies ? "!" : ""));
      if (s === "place") written = number ? 1 : written + 1;
      if (dies) { cutDone = true; runs.push([]); i--; }
      else if (s === "ask") runs.push([]);
    }
    return { runs: runs, orders: written, cut: cutDone };
  }
  if (typeof module !== "undefined") { module.exports = { play: play, PATH: PATH, CUTS: CUTS }; return; }
  var root = document.getElementById("carry");
  if (!root) return;
  var guess = null;
  function pick(k, o) { return '<select data-k="' + k + '">' + Object.keys(o).map(function (x) { return '<option value="' + x + '">' + o[x] + "</option>"; }).join("") + "</select>"; }
  root.innerHTML = "<h4>Pull the plug</h4>" +
    '<div class="cost-grid"><label>The job' + pick("job", JOBS) + "</label><label>The program is cut off" + pick("cut", CUTS) + "</label></div>" +
    '<label class="fd-rule"><input type="checkbox" data-k="number"><span>The order step checks the order number first</span></label>' +
    "<p>You carry on after every stop. How many orders exist at the end?</p>" +
    '<div class="rec-pick">' + [0, 1, 2].map(function (n) { return '<button type="button" class="btn" data-g="' + n + '">' + ["None", "One", "Two"][n] + "</button>"; }).join("") + "</div>" +
    '<ol class="rec-list"></ol><div class="cost-out" aria-live="polite"></div>' +
    '<p class="cost-foot">Assumes the part is in stock and nothing was ordered for this site before.</p>';
  function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
  function draw() {
    var r = play(el("job").value, el("cut").value, el("number").checked), list = root.querySelector(".rec-list"), out = root.querySelector(".cost-out");
    if (guess === null) { list.innerHTML = ""; out.innerHTML = "Choose a job and a moment, then guess."; return; }
    var seen = {};
    list.innerHTML = r.runs.map(function (run, i) {
      var last = run[run.length - 1], died = last.slice(-1) === "!", text = run.map(function (s) {
        var k = s.replace("!", ""), t = NAMES[k] + (seen[k] ? " (<b>again</b>)" : ""); seen[k] = 1; return t;
      }).join(", then ");
      return '<li class="' + (i ? "rec-a" : "") + '"><b class="rec-who">' + (i ? "Carry on" : "First run") + "</b><span>" + text.replace(/, then (\w)/g, function (m, c) { return ", then " + c.toLowerCase(); }) + "<small>" +
        (died ? "Cut off here. This step was never saved as finished." : last === "ask" ? "It stops here by itself and waits. Nothing is running." : "Finished.") + "</small></span></li>";
    }).join("");
    var n = ["No order exists", "One order exists", "Two orders exist"][r.orders];
    out.innerHTML = "<strong>" + (guess === r.orders ? "Right." : "Not this time.") + "</strong> " + n + ". " +
      (r.orders === 2 ? "The step ran twice, and nothing noticed. Tick the box and try again." : el("cut").value !== "none" && !r.cut ? "This job never reaches that moment." : r.cut && el("cut").value === "place" ? "The step ran twice, but it found its own order number and wrote nothing new." : "Gemini read the message only once.");
  }
  root.addEventListener("change", function () { guess = null; draw(); });
  root.addEventListener("click", function (e) { var b = e.target.closest("[data-g]"); if (b) { guess = +b.dataset.g; draw(); } });
  draw();
})();
