/* Does the desk still know? One fact, three places to keep it, six moments later. Follows ADK 2.17.1 and Memory Bank's documented behaviour. */
(function () {
  var WHEN = { same: "The same chat goes on", restart: "Program restarts, then same chat", fresh: "A new chat, next week", other: "A different technician asks", cutnew: "Memory deleted, then a new chat", cutold: "Memory deleted, then the old chat" };
  function places(file, note, bank, when) {
    var same = when === "same", old = same || when === "restart" || when === "cutold", cut = when.indexOf("cut") === 0, mine = when !== "other";
    return [
      { name: "The chat", has: old && (same || file), why: !mine ? "Each person has their own chats." : !old ? "This is a different chat, so it starts empty." : same ? "Everything said in this chat is still there." : file ? "The chat was saved in a file, so it carries on, with the fact in it." : "The chat lived in the program, and went with it." },
      { name: "The note", has: note && mine && (same || file), why: !note ? "No tool saved a note." : !mine ? "The note belongs to the first technician." : same || file ? "A \"user:\" note follows the person into every chat." + (cut ? " Deleting the memory did not touch it." : "") : "Notes are kept in the same place as chats, so it went too." },
      { name: "Memory Bank", has: bank && mine && !cut, why: !bank ? "Memory Bank is not in use." : !mine ? "Memories are kept apart for each person." : cut ? "Deleted. The desk no longer gets it, though you can restore it for up to 48 hours." : "It is stored outside the program, for this person." }
    ];
  }
  function knows(list) { return list.some(function (p) { return p.has; }); }
  if (typeof module !== "undefined") { module.exports = { places: places, knows: knows, WHEN: WHEN }; return; }
  var root = document.getElementById("remember");
  if (!root) return;
  var guess = null;
  function tick(k, t, on) { return '<label class="fd-rule"><input type="checkbox"' + (on ? " checked" : "") + ' data-k="' + k + '"><span>' + t + "</span></label>"; }
  root.innerHTML = "<h4>Does the desk still know?</h4><p>A technician says: \"My site is closed on Thursdays.\"</p>" +
    tick("file", "Chats are saved in a file", true) + tick("note", "A tool saves it as a note about the person", false) + tick("bank", "Memory Bank keeps it as a memory", true) +
    '<div class="cost-grid"><label>What happens next<select data-k="when">' + Object.keys(WHEN).map(function (k) { return '<option value="' + k + '">' + WHEN[k] + "</option>"; }).join("") + "</select></label></div>" +
    '<div class="rec-pick"><button type="button" class="btn" data-g="1">It still knows</button><button type="button" class="btn" data-g="0">It does not know</button></div>' +
    '<ol class="rec-list"></ol><div class="cost-out" aria-live="polite"></div>' +
    '<p class="cost-foot">Assumes Memory Bank judged the fact worth keeping. It does not keep everything.</p>';
  function el(k) { return root.querySelector('[data-k="' + k + '"]'); }
  function draw() {
    var list = places(el("file").checked, el("note").checked, el("bank").checked, el("when").value), yes = knows(list), from = list.filter(function (p) { return p.has; }).map(function (p) { return p.name.toLowerCase().replace("memory bank", "Memory Bank"); });
    root.querySelector(".rec-list").innerHTML = guess === null ? "" : list.map(function (p) {
      return '<li class="' + (p.has ? "rec-a" : "") + '"><b class="rec-who">' + p.name + "</b><span>" + (p.has ? "has it" : "does not have it") + "<small>" + p.why + "</small></span></li>";
    }).join("");
    root.querySelector(".cost-out").innerHTML = guess === null ? "Choose the settings, then guess." :
      "<strong>" + (guess === yes ? "Right." : "Not this time.") + "</strong> " + (yes ? "The desk still knows, from " + from.join(" and ") + "." : "The desk does not know. If it answers anyway, it is guessing.");
  }
  root.addEventListener("change", function () { guess = null; draw(); });
  root.addEventListener("click", function (e) { var b = e.target.closest("[data-g]"); if (b) { guess = b.dataset.g === "1"; draw(); } });
  draw();
})();
