/* One agent or three? Call counts follow ADK 2.17.1 as measured with single_turn specialists; token sizes are assumptions. */
(function () {
  var IN = 1.5, OUT = 7.5, SAY = 100, RESULT = 150;
  function count(k, chain, notes) {
    chain = chain && k > 1;
    var steps = chain ? 3 : 2, one = { calls: steps, turns: steps, sent: 0 }, team = { calls: steps + 2 * k, turns: steps + (chain ? 4 : 2), sent: 0 };
    var got = chain ? [0, k - 1, k] : [0, k];
    got.forEach(function (g) { one.sent += 250 + 3 * notes + g * RESULT; team.sent += 400 + g * RESULT; });
    team.sent += k * (2 * (150 + notes) + RESULT);
    [one, team].forEach(function (x) { x.cost = (x.sent * IN + x.calls * SAY * OUT) / 1000; });
    return { one: one, team: team };
  }
  if (typeof module !== "undefined") { module.exports = { count: count }; return; }
  var root = document.getElementById("teamcost");
  if (!root) return;
  function pick(k, o) { return '<select data-k="' + k + '">' + o.map(function (x) { return '<option value="' + x[0] + '">' + x[1] + "</option>"; }).join("") + "</select>"; }
  root.innerHTML = "<h4>What does the team cost?</h4>" +
    '<div class="cost-grid"><label>One request needs' + pick("k", [[1, "one of the three sources"], [2, "two of the three"], [3, "all three"]]) + "</label><label>Notes each source needs" +
    pick("n", [[100, "100 tokens, one small tool"], [1000, "1,000 tokens"], [5000, "5,000 tokens, many tools"], [20000, "20,000 tokens, a rule book"]]) + "</label></div>" +
    '<label class="fd-rule"><input type="checkbox" data-k="chain"><span>One lookup has to wait for another</span></label>' +
    '<ol class="rec-list"></ol><div class="cost-out" aria-live="polite"></div>' +
    '<p class="cost-foot">Call counts as measured on ADK 2.17.1. Token sizes are assumed. Prices for Gemini 3.8 Flash from 1 January 2027, without reuse discounts.</p>';
  function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
  function n(x) { return x.toLocaleString("en-US"); }
  function draw() {
    el("chain").disabled = el("k").value === "1";
    var r = count(+el("k").value, el("chain").checked, +el("n").value);
    root.querySelector(".rec-list").innerHTML = [["One agent", r.one, ""], ["Team of three", r.team, "rec-a"]].map(function (x) {
      return '<li class="' + x[2] + '"><b class="rec-who">' + x[0] + "</b><span>" + x[1].calls + " model calls, " + x[1].turns + " of them one after another<small>" + n(x[1].sent) + " tokens sent. About $" + x[1].cost.toFixed(2) + " for 1,000 requests.</small></span></li>";
    }).join("");
    var q = r.team.cost / r.one.cost, close = q > 0.9 && q < 1.12;
    root.querySelector(".cost-out").innerHTML = "<strong>" + (close ? "About the same." : q > 1 ? "One agent is cheaper." : "The team is cheaper.") + "</strong> " +
      (close ? "Cost does not decide this one." : q > 1 ? "The team costs " + q.toFixed(1) + " times as much." : "One agent costs " + (1 / q).toFixed(1) + " times as much, because it carries all the notes on every call.");
  }
  root.addEventListener("change", draw);
  draw();
})();
