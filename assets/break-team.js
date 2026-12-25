/* Break the team: how long you wait, what you are told, how many orders exist. Pauses follow ADK's defaults (1 s, doubling) without the random part. */
(function () {
  var QUICK = 3; // assumed seconds for an answer or an error
  function run(o) {
    var wait = 0, orders = 0, tries = 0, got = "none", n;
    for (n = 1; n <= o.tries; n++) {
      tries = n;
      if (n > 1) wait += Math.pow(2, n - 2);
      if (o.fail === "down") { wait += QUICK; continue; }
      if (o.fail === "slow") { wait += o.limit; continue; }
      if (o.fail === "zero") { wait += QUICK; if (o.backup) continue; got = "bad"; break; }
      if (o.fail === "three") { wait += QUICK; got = "bad"; break; }
      if (o.number && orders) { wait += QUICK; got = "ok"; break; }
      wait += o.limit; orders += 1;
    }
    var order = o.fail === "lost", told;
    if (got === "ok") told = "Confirmed. The supplier recognised the number.";
    else if (got === "bad") told = o.fail === "zero" ? "It arrives in 0 days. Wrong, and passed on." : "It arrives in 3 days. Wrong, but it looks normal, so your check lets it through.";
    else if (order) told = o.backup ? "Not known yet. Do not order again, ask the supplier." : "An error. So someone may well order again.";
    else told = o.backup ? "Supplier not reached. Last time it was 9 days, not confirmed today." : "An error.";
    return { wait: wait, tries: tries, orders: order ? orders : null, told: told, good: got === "ok" || (got === "none" && o.backup && orders < 2) };
  }
  if (typeof module !== "undefined") { module.exports = { run: run }; return; }
  var root = document.getElementById("breakteam");
  if (!root) return;
  function pick(k, label, opts, sel) {
    return "<label>" + label + '<select data-k="' + k + '">' + opts.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === sel ? " selected" : "") + ">" + x[1] + "</option>"; }).join("") + "</select></label>";
  }
  root.innerHTML = "<h4>Break the team</h4>" +
    pick("fail", "What goes wrong", [["slow", "The supplier never answers"], ["down", "The supplier fails at once"], ["zero", "It answers with nonsense: 0 days"], ["three", "It answers wrongly, but believably: 3 days"], ["lost", "It takes the order, but the reply is lost"]], "slow") +
    '<div class="cost-grid" style="margin-top:.8rem">' + pick("limit", "Time limit for each try", [[5, "5 seconds"], [12, "12 seconds"], [60, "60 seconds"]], 60) + pick("tries", "Number of tries", [[1, "1"], [2, "2"], [5, "5, ADK's default when you ask for retries"]], 1) + "</div>" +
    '<label class="fd-rule"><input type="checkbox" data-k="backup"><span>Check the answer in code, and have a backup answer</span></label>' +
    '<label class="fd-rule"><input type="checkbox" data-k="number"><span>Every try carries the same order number</span></label>' +
    '<ol class="rec-list"></ol><div class="cost-out" aria-live="polite"></div>' +
    '<p class="cost-foot">Computed, not measured. Pauses between tries are 1 second, doubling each time. An answer or an error is assumed to take 3 seconds.</p>';
  function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
  function draw() {
    var r = run({ fail: el("fail").value, limit: +el("limit").value, tries: +el("tries").value, backup: el("backup").checked, number: el("number").checked });
    root.querySelector(".rec-list").innerHTML = [["Tries", r.tries, ""], ["You hear", r.told, r.good ? "rec-a" : "rec-g"], ["Orders", r.orders === null ? "None. This was only a question." : r.orders + " in the supplier's book, for one job", ""]].map(function (x) {
      return '<li class="' + x[2] + '"><b class="rec-who">' + x[0] + "</b><span>" + x[1] + "</span></li>";
    }).join("");
    root.querySelector(".cost-out").innerHTML = "<strong>" + r.wait + " seconds</strong> until the technician hears something. " + (r.good ? "They can carry on." : r.orders > 1 ? "And nobody knows about the extra orders yet." : "They cannot rely on it.");
  }
  root.addEventListener("change", draw);
  draw();
})();
