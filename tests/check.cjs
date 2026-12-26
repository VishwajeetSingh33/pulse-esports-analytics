const { JSDOM } = require("jsdom"),
  fs = require("fs"),
  assert = require("node:assert/strict");
const win = new JSDOM(fs.readFileSync("docs/index.html", "utf8"), {
  runScripts: "dangerously",
}).window;
const $ = (q) => win.document.querySelector(q);
const cases = [
  [
    "Why did viewership decline during the semifinals, and which matches experienced the highest audience drop-off?",
    0,
    [
      "20.55%",
      "M03 (46.05%)",
      "M09 (37.5%)",
      "M13 (27.8%)",
      "70.57%",
      "5.22%",
      "Hypothesis",
    ],
  ],
  ["What is our peak concurrent audience?", 1, ["5,509", "M15", "26"]],
  ["Average watch time?", 2, ["33.36", "100,000"]],
  ["How many distinct viewers?", 3, ["35,739"]],
  ["Top tournament by total watch hours?", 4, ["Mumbai", "14,004.5"]],
  ["Top game by engagement?", 5, ["Siege", "5.01"]],
  ["Which team leads in chat?", 6, ["Volt", "5.87"]],
  ["Compare ad click through rates", 7, ["3.69%", "1.99%"]],
  ["Stall incidence by device?", 8, ["13.81%", "8.94%"]],
  ["Overall completion rate?", 9, ["38.78%"]],
];
let log = [];
for (let [q, i, values] of cases) {
  $("#question").value = q;
  $("form").dispatchEvent(new win.Event("submit", { cancelable: true }));
  const response = $("#answer").textContent;
  assert.equal($("#examples").selectedIndex, i, q);
  for (const value of values) assert.ok(response.includes(value), value);
  log.push({ q, response, result: "PASS" });
}
assert.equal(win.search("What was total ad revenue?"), -1);
for (let i = 0; i < 3; i++) {
  win.document.querySelectorAll("nav button")[i].click();
  for (let cup of $("#cup").options)
    for (let stage of $("#stage").options) {
      $("#cup").value = cup.value;
      $("#stage").value = stage.value;
      win.draw();
      assert.ok(!/NaN|undefined|Infinity/.test($("body").textContent));
      assert.ok(win.document.querySelectorAll("tr").length > 1);
    }
}
console.log(
  "10 benchmark questions, unsupported revenue and 60 page/filter cases passed",
);
fs.writeFileSync("tests/verified.json", JSON.stringify(log, null, 2));
