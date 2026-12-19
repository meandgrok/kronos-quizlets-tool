/* DADQUIZ - kronos.dad - start, doing, done, set down, carry over, star shelf. */
(() => {
  const $ = (id) => document.getElementById(id);
  const stage = $("stage");
  let tab = "doing";
  let timer = null;

  const el = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "on") for (const [ev, fn] of Object.entries(v)) n.addEventListener(ev, fn);
      else if (k === "class") n.className = v;
      else n.setAttribute(k, v);
    }
    for (const k of kids) n.append(k);
    return n;
  };
  const say = (t) => { $("status").textContent = t || ""; };
  const stars = (n) => el("span", { class: "stars" }, "\u2605".repeat(Math.max(0, n || 0)));

  async function api(path, body) {
    const r = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
    const j = await r.json();
    if (j.ok === false) throw new Error(j.error || "did not save");
    return j;
  }

  function since(iso) {
    const ms = Date.now() - new Date(iso).getTime();
    const m = Math.max(0, Math.floor(ms / 60000));
    const h = Math.floor(m / 60);
    return h ? `${h}h ${String(m % 60).padStart(2, "0")}m so far` : `${m}m so far`;
  }
  const when = (iso) => new Date(iso).toLocaleString([], { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });

  function picks(label, words, state, key) {
    const row = el("div", { class: "picks" }, el("span", { class: "lbl" }, label));
    for (const w of words) {
      const b = el("button", { type: "button", on: { click: () => {
        state[key] = state[key] === w ? "" : w;
        row.querySelectorAll("button").forEach((x) => x.classList.toggle("on", x.textContent === state[key]));
      } } }, w);
      row.append(b);
    }
    return row;
  }

  function doneForm(item) {
    clearInterval(timer);
    const st = { how: "", effort: "", difficulty: "" };
    const did = el("textarea", { placeholder: "what you did" });
    did.value = item.activity;
    const howLine = el("input", { type: "text", placeholder: "how it went (optional line)" });
    const proud = el("input", { type: "text", placeholder: "proud of: the bit worth a star" });
    stage.textContent = "";
    stage.append(
      el("h2", {}, `Done: ${item.activity}`),
      el("form", { class: "done", on: { submit: async (e) => {
        e.preventDefault();
        try {
          const j = await api("/api/done", { id: item.id, did: did.value, how: st.how, how_line: howLine.value,
            proud: proud.value, effort: st.effort, difficulty: st.difficulty });
          gold(j.item);
        } catch (err) { say(err.message); }
      } } },
        el("span", { class: "picks" }, el("span", { class: "lbl" }, "what you did")), did,
        picks("how it went", ["smooth", "bumpy", "messy", "surprising"], st, "how"), howLine,
        el("span", { class: "picks" }, el("span", { class: "lbl" }, "proud of")), proud,
        picks("effort", ["light", "steady", "big"], st, "effort"),
        picks("difficulty", ["easy", "medium", "hard"], st, "difficulty"),
        el("div", { class: "act-row" }, el("button", { type: "submit", class: "go" }, "done"),
          el("button", { type: "button", class: "quiet", on: { click: () => show("doing") } }, "not yet"))));
  }

  function gold(item) {
    stage.textContent = "";
    stage.append(el("div", { class: "gold" }, stars(item.stars),
      el("p", {}, item.stars === 1 ? "A gold star." : `${item.stars} gold stars.`),
      el("p", { class: "act-meta" }, (item.star_reasons || []).join(" \u00b7 "))));
    setTimeout(() => show("doing"), 2200);
  }

  function setDownForm(item) {
    const why = el("input", { type: "text", placeholder: "why (optional)" });
    stage.textContent = "";
    stage.append(el("h2", {}, `Set down: ${item.activity}`),
      el("form", { class: "start", on: { submit: async (e) => {
        e.preventDefault();
        try { await api("/api/setdown", { id: item.id, why: why.value }); show("doing"); } catch (err) { say(err.message); }
      } } }, why, el("div", { class: "act-row" }, el("button", { type: "submit", class: "go" }, "set down"),
        el("button", { type: "button", class: "quiet", on: { click: () => show("doing") } }, "keep it open"))));
  }

  async function carry(item) {
    const t = new Date(); t.setDate(t.getDate() + 1);
    const def = `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, "0")}-${String(t.getDate()).padStart(2, "0")}`;
    const to = window.prompt("Carry to which day? (YYYY-MM-DD)", def);
    if (to === null) return;
    try { await api("/api/carry", { id: item.id, to }); show("doing"); } catch (err) { say(err.message); }
  }

  function card(item) {
    const live = el("span", { class: "act-meta", "data-since": item.started }, since(item.started));
    const meta = [`started ${when(item.started)}`];
    if (item.carried_to) meta.push(`carried to ${item.carried_to}`);
    const row = el("div", { class: "act-row" });
    if (item.status === "doing") {
      row.append(el("button", { type: "button", class: "done-btn", on: { click: () => doneForm(item) } }, "done"),
        el("button", { type: "button", on: { click: () => setDownForm(item) } }, "set down"),
        el("button", { type: "button", on: { click: () => carry(item) } }, "carry over"));
    } else {
      row.append(el("button", { type: "button", on: { click: async () => {
        try { await api("/api/pickup", { id: item.id }); show("doing"); } catch (err) { say(err.message); } } } }, "pick back up"),
        el("button", { type: "button", on: { click: () => carry(item) } }, "carry over"));
    }
    return el("div", { class: "act" }, el("div", { class: "act-title" }, item.activity),
      item.intent ? el("div", { class: "proud" }, item.intent) : "",
      el("div", { class: "act-meta" }, meta.join(" \u00b7 ")),
      item.status === "doing" ? live : "", row);
  }

  async function showDoing() {
    const j = await api("/api/doing");
    const act = el("input", { type: "text", placeholder: "what are you starting?", required: "required" });
    const intent = el("input", { type: "text", placeholder: "intent: why, or what done looks like (optional)" });
    stage.append(el("form", { class: "start", on: { submit: async (e) => {
      e.preventDefault();
      try { await api("/api/start", { activity: act.value, intent: intent.value }); show("doing"); } catch (err) { say(err.message); }
    } } }, act, intent, el("button", { type: "submit", class: "go" }, "start")));
    if (j.doing.length) { stage.append(el("h2", {}, "doing")); j.doing.forEach((i) => stage.append(card(i))); }
    if (j.set_down.length) { stage.append(el("h2", {}, "set down")); j.set_down.forEach((i) => stage.append(card(i))); }
    timer = setInterval(() => document.querySelectorAll("[data-since]").forEach((n) => { n.textContent = since(n.dataset.since); }), 30000);
  }

  async function showShelf() {
    const j = await api("/api/shelf");
    const t = j.tally;
    stage.append(el("div", { class: "tally" },
      el("div", {}, el("b", {}, String(t.today)), el("span", {}, "today")),
      el("div", {}, el("b", {}, String(t.week)), el("span", {}, "this week")),
      el("div", {}, el("b", {}, String(t.moon)), el("span", {}, "this moon")),
      el("div", {}, el("b", {}, String(t.total)), el("span", {}, "all stars"))));
    stage.append(el("p", { class: "act-meta" }, `moon since ${j.moon_since} \u00b7 now ${j.moon_phase}`));
    if (j.days.length) {
      stage.append(el("h2", {}, "by day"));
      const d = el("div", { class: "days" });
      j.days.forEach((x) => d.append(el("span", {}, `${x.day} `, stars(x.stars))));
      stage.append(d);
    }
    stage.append(el("h2", {}, "recent dones"));
    if (!j.recent.length) stage.append(el("p", { class: "act-meta" }, "nothing done yet"));
    j.recent.forEach((i) => stage.append(el("div", { class: "act" }, el("div", { class: "act-title" }, i.activity, " ", stars(i.stars)),
      i.proud_of ? el("div", { class: "proud" }, i.proud_of) : "",
      el("div", { class: "act-meta" }, [`done ${when(i.done)}`, i.duration, i.how_it_went].filter(Boolean).join(" \u00b7 ")))));
  }

  async function show(which) {
    tab = which;
    clearInterval(timer);
    say("");
    document.querySelectorAll(".tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === tab));
    stage.textContent = "";
    try { await (tab === "shelf" ? showShelf() : showDoing()); } catch (err) { say(err.message); }
  }

  document.querySelectorAll(".tabs button").forEach((b) => b.addEventListener("click", () => show(b.dataset.tab)));
  show("doing");
})();
