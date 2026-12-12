// Exercise manual page selection while the recording is in progress.
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const dir = process.argv[2] || path.resolve(__dirname, "../web");
const read = (file) => fs.readFileSync(path.join(dir, file), "utf8");
const html = read("index.html");

class Element {
  children = [];
  handlers = {};
  append(child) { this.children.push(child); }
  setAttribute(key, value) { this[key] = value; }
  addEventListener(key, callback) { this.handlers[key] = callback; }
}
const nodes = Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map((m) => [m[1], new Element()]));
const audio = html.match(/<audio [^>]*>/)[0];
assert.match(audio, /controls/);
assert.match(audio, /src="assets\/performance\.mp3"/);
assert.doesNotMatch(audio, /autoplay|loop/);
assert.ok(fs.statSync(path.join(dir, "assets/performance.mp3")).size > 0);
nodes.performance = Object.freeze({ currentTime: 34.67, paused: false, src: "assets/performance.mp3" });
const document = { getElementById: (id) => nodes[id], createElement: () => new Element() };
const window = {};
vm.runInNewContext(read("data.js") + "\n" + read("app.js"), { document, window });
const { choice, position, previous, next, visual, caption } = nodes;

assert.equal(nodes.strict.textContent, "47.04%");
assert.equal(nodes["strict-duration"].textContent, "42.57%");
assert.equal(nodes.aligned.textContent, "87.20%");
assert.equal(nodes["aligned-duration"].textContent, "81.73%");
assert.equal(choice.children.length, 72);
assert.equal(choice.value, "0");
for (let i = 0; i < 72; i++) {
  position.value = String(i);
  position.handlers.input();
  const expected = "assets/page-" + String(i + 1).padStart(2, "0") + ".svg";
  assert.equal(visual.src, expected);
  assert.equal(caption.href, expected);
  assert.equal(position["aria-valuetext"], "Page " + (i + 1) + " of 72");
  assert.equal(choice.value, String(i));
  assert.equal(previous.disabled, i === 0);
  assert.equal(next.disabled, i === 71);
  assert.ok(fs.existsSync(path.join(dir, expected)));
}
choice.value = "0";
choice.handlers.change();
assert.equal(position.value, "0");
next.handlers.click();
assert.equal(position.value, "1");
previous.handlers.click();
assert.equal(visual.src, "assets/page-01.svg");
assert.equal(nodes.performance.currentTime, 34.67);
console.log("Passed independent page navigation, score links, audio markup and F1 labels.");
