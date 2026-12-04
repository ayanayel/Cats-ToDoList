/* =========================================================
   FARM QUESTS - script.js
   1. Pixel art helpers      4. Cat, butterfly, clouds, clock
   2. Pixel art data         5. Main while loop
   3. Tasks (add / remove)
   ========================================================= */

/* ---------- 1. PIXEL ART HELPERS ----------
   A sprite is an array of strings. Each letter is a colour. */
function drawGrid(canvas, rows, palette) {
  var ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  var y = 0;
  while (y < rows.length) {                       // rows
    var x = 0;
    while (x < rows[y].length) {                  // columns
      var c = rows[y][x];
      if (c !== "." && palette[c]) {
        ctx.fillStyle = palette[c];
        ctx.fillRect(x, y, 1, 1);
      }
      x++;
    }
    y++;
  }
}

function gridToSvg(rows, palette) {
  var out = "", y = 0;
  while (y < rows.length) {
    var x = 0;
    while (x < rows[y].length) {
      var c = rows[y][x];
      if (c !== "." && palette[c]) {
        out += '<rect x="' + x + '" y="' + y + '" width="1" height="1" fill="' + palette[c] + '"/>';
      }
      x++;
    }
    y++;
  }
  return '<svg viewBox="0 0 ' + rows[0].length + " " + rows.length +
         '" xmlns="http://www.w3.org/2000/svg">' + out + "</svg>";
}

/* ---------- 2. PIXEL ART DATA ---------- */
var COIN = ["..yyy..", ".yYYYy.", "yYYyYYy", "yYyyyYy", "yYYyYYy", ".yYYYy.", "..yyy.."];
var COIN_P = { y: "#c98a12", Y: "#ffd94a" };

var TURNIP = ["..g..g..", "...gg...", "..wwww..", ".wwwwww.", ".wwppww.", "..wppw..", "...pp..."];
var TURNIP_P = { g: "#4fa83a", w: "#f5eedc", p: "#b24fb0" };

var CLOUD = ["....www.......", "..wwwwwwww....", ".wwwwwwwwwwww.", "wwwwwwwwwwwwww"];
var CLOUD_P = { w: "#ffffff" };

var BFLY_A = ["bb...bb", "bbbkbbb", ".bbkbb.", "...k..."];
var BFLY_B = [".......", "..bkb..", "..bkb..", "...k..."];
var BFLY_P = { b: "#ff8fc2", k: "#3b1e0a" };

var CAT = [
  "........k...k.",
  "........kkkkkk",
  "kk......kgogok",
  "k.......koppok",
  ".kooooooooook.",
  "kodoodoodoodok",
  ".kooooooooook."
];
var CAT_LEGS = ["..kk..kk.kk.kk", "...kk.kk.kk.kk"];
var CAT_P = { k: "#2b1b3a", o: "#ff9f43", d: "#e5832b", g: "#3ee06b", p: "#ff6b9d" };

drawGrid(document.getElementById("coin"), COIN, COIN_P);

/* ---------- 3. TASKS: add + remove (with while loops) ---------- */
var tasks = [];
var nextId = 1;
var gold = 0;
var list = document.getElementById("list");
var countEl = document.getElementById("count");
var goldEl = document.getElementById("gold");

function save() {
  try {
    localStorage.setItem("farmQuests", JSON.stringify({ tasks: tasks, nextId: nextId, gold: gold }));
  } catch (e) {}
}

function load() {
  try {
    var d = JSON.parse(localStorage.getItem("farmQuests") || "null");
    if (d) {
      tasks = d.tasks || [];
      nextId = d.nextId || 1;
      gold = d.gold || 0;
    }
  } catch (e) {}
}

function render(newId) {
  list.textContent = "";
  if (tasks.length === 0) {
    var empty = document.createElement("div");
    empty.className = "empty";
    empty.textContent = "The field is empty. Plant something!";
    list.appendChild(empty);
  }

  var i = 0;
  while (i < tasks.length) {                      // draw every task
    var task = tasks[i];
    var li = document.createElement("li");
    if (task.id === newId) li.className = "pop";

    var icon = document.createElement("canvas");
    icon.width = 8;
    icon.height = 7;
    icon.style.cssText = "width:32px;height:28px";
    drawGrid(icon, TURNIP, TURNIP_P);

    var span = document.createElement("span");
    span.className = "txt";
    span.textContent = task.text;

    var btn = document.createElement("button");
    btn.textContent = "HARVEST";
    btn.setAttribute("aria-label", "Harvest " + task.text);
    btn.onclick = makeRemover(task.id, li);

    li.appendChild(icon);
    li.appendChild(span);
    li.appendChild(btn);
    list.appendChild(li);
    i++;
  }

  countEl.textContent = tasks.length + (tasks.length === 1 ? " crop growing" : " crops growing");
  goldEl.textContent = gold + "g";
}

function makeRemover(id, li) {
  return function () { removeTask(id, li); };
}

function addTask(text) {
  var t = { id: nextId++, text: text };
  tasks.push(t);
  save();
  render(t.id);
  say(pick(["Planted!", "Nice seed!", "Grow, grow!", "Mrrp!"]));
  doJump();
}

function removeTask(id, li) {
  var i = 0;
  while (i < tasks.length && tasks[i].id !== id) i++;   // find the task
  if (i < tasks.length) {
    tasks.splice(i, 1);
    gold += 10;
    if (li) {
      var f = document.createElement("div");
      f.className = "float";
      f.textContent = "+10g";
      li.appendChild(f);
    }
  }
  save();
  setTimeout(render, li ? 350 : 0);
  say(pick(["Harvested!", "Cha-ching!", "Yeet!", "Good farmer!"]));
  doSpin();
}

document.getElementById("f").onsubmit = function (ev) {
  ev.preventDefault();
  var input = document.getElementById("t");
  var value = input.value.trim();
  if (value) {
    addTask(value);
    input.value = "";
  }
  input.focus();
};

/* ---------- 4. CAT, BUTTERFLY, CLOUDS, CLOCK ---------- */
var cat = document.getElementById("cat");
var spr = document.getElementById("sprite");
var bubble = document.getElementById("say");
var bfly = document.getElementById("bfly");
var nightEl = document.getElementById("night");
var clockEl = document.getElementById("clock");
var sky = document.getElementById("sky");
var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

var catFrames = [
  gridToSvg(CAT.concat([CAT_LEGS[0]]), CAT_P),
  gridToSvg(CAT.concat([CAT_LEGS[1]]), CAT_P)
];
var S = { x: 20, dir: 1, speed: 60, state: "walk", t: 0, frame: 0, ft: 0, jump: 0, spin: 0, think: 2, bub: 0 };
var QUIPS = ["Meow", "Feed me", "*stares at crops*", "Zoomies!", "Chasing a butterfly", "Purrrr", "Water the plants!", "Nap time?"];

function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }
function say(text) { bubble.textContent = text; bubble.style.display = "block"; S.bub = 1.8; }
function doJump() { S.jump = 0.6; }
function doSpin() { S.spin = 0.6; }

/* clouds */
var clouds = [];
var c = 0;
while (c < 4) {
  var cv = document.createElement("canvas");
  cv.width = 14;
  cv.height = 4;
  var scale = 5 + (c % 2) * 3;
  cv.style.cssText = "width:" + (14 * scale) + "px;height:" + (4 * scale) + "px;opacity:.9";
  drawGrid(cv, CLOUD, CLOUD_P);
  sky.appendChild(cv);
  clouds.push({ el: cv, x: Math.random() * window.innerWidth, y: 20 + c * 50, v: 8 + c * 4, w: 14 * scale });
  c++;
}

/* butterfly */
var B = { t: 0, frame: 0, ft: 0 };

/* game clock: 1 in-game minute every 0.25 real seconds */
var game = { minutes: 6 * 60, day: 1 };

function fmtClock() {
  var h = Math.floor(game.minutes / 60);
  var m = Math.floor((game.minutes % 60) / 10) * 10;
  var ap = h >= 12 && h < 24 ? "PM" : "AM";
  var h12 = h % 12 === 0 ? 12 : h % 12;
  return "Day " + game.day + " " + h12 + ":" + (m < 10 ? "0" : "") + m + " " + ap;
}

function update(dt) {
  /* time of day + night shade */
  game.minutes += dt * 4;
  if (game.minutes >= 24 * 60) { game.minutes -= 24 * 60; game.day++; }
  var h = game.minutes / 60;
  var d = Math.cos((h - 13) / 24 * 2 * Math.PI);
  nightEl.style.opacity = (Math.min(1, Math.max(0, (0.2 - d) / 1.2)) * 0.4).toFixed(3);
  clockEl.textContent = fmtClock();

  /* clouds drift */
  var i = 0;
  while (i < clouds.length) {
    var cl = clouds[i];
    cl.x += cl.v * dt * (reduce ? 0.3 : 1);
    if (cl.x > window.innerWidth) cl.x = -cl.w;
    cl.el.style.transform = "translate(" + cl.x.toFixed(1) + "px," + cl.y + "px)";
    i++;
  }

  /* cat brain */
  var maxX = Math.max(0, window.innerWidth - 70);
  S.think -= dt;
  if (S.think <= 0) {
    var r = Math.random();
    if (r < 0.25) { S.state = "sit"; S.t = 1.5 + Math.random() * 1.5; }
    else if (r < 0.45) { doJump(); }
    else if (r < 0.6) { S.dir = -S.dir; }
    else if (r < 0.8) { say(pick(QUIPS)); }
    S.think = 1.5 + Math.random() * 2.5;
  }
  if (S.state === "sit") {
    S.t -= dt;
    if (S.t <= 0) S.state = "walk";
  } else {
    S.x += S.dir * S.speed * dt * (reduce ? 0.3 : 1);
    if (S.x > maxX) { S.x = maxX; S.dir = -1; }
    if (S.x < 0) { S.x = 0; S.dir = 1; }
    S.ft += dt;
    if (S.ft > 0.18) { S.ft = 0; S.frame = 1 - S.frame; spr.innerHTML = catFrames[S.frame]; }
  }
  var y = 0, rot = 0;
  if (S.jump > 0) { S.jump -= dt; y = -Math.sin(Math.max(S.jump, 0) / 0.6 * Math.PI) * 50; }
  if (S.spin > 0) { S.spin -= dt; rot = (1 - Math.max(S.spin, 0) / 0.6) * 360; }
  if (S.bub > 0) { S.bub -= dt; if (S.bub <= 0) bubble.style.display = "none"; }
  cat.style.transform = "translate(" + S.x.toFixed(1) + "px," + y.toFixed(1) + "px)";
  spr.style.transform = "scaleX(" + S.dir + ") rotate(" + rot.toFixed(0) + "deg)";
  bubble.style.transform = "translateX(-50%)";

  /* butterfly wanders */
  B.t += dt * (reduce ? 0.3 : 1);
  var bx = window.innerWidth * (0.5 + 0.42 * Math.sin(B.t * 0.35));
  var by = window.innerHeight * (0.6 + 0.12 * Math.sin(B.t * 1.3)) - 30;
  bfly.style.transform = "translate(" + bx.toFixed(1) + "px," + by.toFixed(1) + "px)";
  B.ft += dt;
  if (B.ft > 0.15) { B.ft = 0; B.frame = 1 - B.frame; drawGrid(bfly, B.frame ? BFLY_B : BFLY_A, BFLY_P); }
}

/* ---------- 5. MAIN LOOP: a real while loop ----------
   Each pass waits for the next animation frame, then updates. */
async function mainLoop() {
  var last = performance.now();
  var running = true;
  while (running) {
    var now = await new Promise(requestAnimationFrame);
    update(Math.min(now - last, 50) / 1000);
    last = now;
  }
}

load();
spr.innerHTML = catFrames[0];
drawGrid(bfly, BFLY_A, BFLY_P);
render();
mainLoop();
