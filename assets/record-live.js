/* Who acts next? Step through one answer and guess. The steps follow ADK 2.17.1's behaviour; token sizes are invented. */
(function () {
  var WHO = { g: "Gemini", a: "ADK", c: "Your code" }, START = 420;
  var ASKS = { two: "Do you have PW-100 and PW-300?", big: "Order 500 of PW-100 for Tuas", vague: "Order some PW-100 for Tuas" };
  function steps(ask, rule, safe, up) {
    var s = [];
    function add(who, what, why, size, end) { s.push({ who: who, what: what, why: why, size: size, end: end }); }
    function crash() {
      add("c", "check_stock crashes", "The stock system is down, and the tool did not catch it.", 0);
      add("a", "stops the whole answer", "An uncaught error in a tool ends the run. The technician gets nothing.", 0, "bad");
      return s;
    }
    if (ask === "two") {
      add("g", "asks for check_stock twice, in one step", "The model can only ask. It cannot reach your stock system.", 40);
      if (!up && !safe) return crash();
      add("c", up ? "returns both stock answers" : "returns \"the stock system is not answering\"", up ? "ADK calls your two functions and passes back what they return." : "Your tool caught its own error and returned plain words.", 70);
      add("g", up ? "answers: PW-100 yes, PW-300 no" : "answers: I cannot check stock right now", up ? "With both results in hand, it can write the sentence." : "An honest answer is possible, because the tool said what went wrong.", 30, up ? "good" : "ok");
    } else if (ask === "big") {
      add("g", "asks for draft_order, 500 pieces", "It passes on what the technician wrote.", 35);
      if (rule) add("c", "refuses: 1 to 10 pieces only", "The limit is an if statement in your tool, so wording cannot change it.", 25);
      else {
        if (!up && !safe) return crash();
        add("c", up ? "writes a draft for 500 pieces" : "refuses: the stock system is not answering", up ? "The limit was only a sentence in the instructions. Nothing in your code checked it." : "No stock answer, so no draft.", 35);
      }
      add("g", rule ? "answers: orders stop at 10 pieces" : up ? "answers: a draft for 500 is waiting" : "answers: I cannot draft that right now", rule ? "It explains the refusal it was given." : up ? "It reports what your code did. Now only the person approving can catch it." : "It passes on the reason.", 30, rule ? "good" : up ? "bad" : "ok");
    } else {
      add("g", "asks for draft_order, with no quantity", "\"Some\" is not a number, so it left the field out.", 30);
      add("a", "returns \"quantity is missing\"", "ADK checks required fields before it calls your function. Your code never ran.", 60);
      add("g", "answers: how many do you need?", "It reads ADK's message and asks the technician.", 20, "good");
    }
    return s;
  }
  function sent(list) {
    var so = START, out = [];
    list.forEach(function (x) { if (x.who === "g") out.push(so); so += x.size; });
    return out;
  }
  if (typeof module !== "undefined") { module.exports = { steps: steps, sent: sent }; return; }
  var root = document.getElementById("record");
  if (!root) return;
  var at = 0, tries = 0, first = 0, said = "";
  function rule(k, t) { return '<label class="fd-rule"><input type="checkbox" checked data-k="' + k + '"><span>' + t + "</span></label>"; }
  root.innerHTML = "<h4>Who acts next?</h4>" +
    '<div class="cost-grid"><label>The technician writes<select data-k="ask">' + Object.keys(ASKS).map(function (k) { return '<option value="' + k + '">' + ASKS[k] + "</option>"; }).join("") + "</select></label></div>" +
    rule("rule", "The limit of 10 pieces is in the code, not only in the instructions") + rule("safe", "Tools catch their own errors") + rule("up", "The stock system is working") +
    '<ol class="rec-list"></ol><div class="rec-pick"></div><div class="cost-out" aria-live="polite"></div>' +
    '<p class="cost-foot">The steps follow ADK 2.17.1. The replies and token sizes are invented.</p>';
  function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
  function list() { return steps(el("ask").value, el("rule").checked, el("safe").checked, el("up").checked); }
  function draw() {
    var all = list(), done = at >= all.length, shown = all.slice(0, at), calls = sent(shown);
    root.querySelector(".rec-list").innerHTML = '<li><b class="rec-who">Technician</b><span>' + ASKS[el("ask").value] + "</span></li>" + shown.map(function (x) {
      return '<li class="rec-' + x.who + '"><b class="rec-who">' + WHO[x.who] + "</b><span>" + x.what + "<small>" + x.why + "</small></span></li>";
    }).join("");
    root.querySelector(".rec-pick").innerHTML = done ? '<button type="button" class="btn" data-again>Start again</button>' :
      Object.keys(WHO).map(function (k) { return '<button type="button" class="btn" data-who="' + k + '">' + WHO[k] + "</button>"; }).join("");
    var end = done && all[all.length - 1].end;
    root.querySelector(".cost-out").innerHTML = (done
      ? "<strong>" + first + " of " + all.length + "</strong> right first time. " + { good: "The technician got a useful answer.", ok: "The technician got an honest answer.", bad: "This one went wrong. Change a setting above and run it again." }[end]
      : said || "Read the last line, then pick who acts next.") +
      (calls.length ? "<br>Tokens sent to Gemini so far: <b>" + calls.join(" + ") + "</b>" + (calls.length > 1 ? ". The second call sends everything again." : ".") : "");
  }
  function restart() { at = tries = first = 0; said = ""; draw(); }
  root.addEventListener("change", restart);
  root.addEventListener("click", function (e) {
    var b = e.target.closest("button");
    if (!b) return;
    if (b.hasAttribute("data-again")) return restart();
    var x = list()[at];
    if (b.dataset.who === x.who) { if (!tries) first++; at++; tries = 0; said = "Right: " + WHO[x.who] + "."; }
    else { tries++; said = "Not " + WHO[b.dataset.who] + ". Who has what it needs to act now?"; }
    draw();
    var next = root.querySelector(".rec-pick button"); if (next) next.focus({ preventScroll: true });
  });
  draw();
})();
