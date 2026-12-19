/* MOMQUIZ - kronos.mom - six steps, submit, kept, close. */
(() => {
  const $ = (id) => document.getElementById(id);
  const fresh = () => ({ step: 0, bucket: "", texture: "", pick: "", now: "", finished: "", next: "" });
  let state = fresh();
  let buckets = {};
  const card = document.querySelector(".card");
  const cardHTML = card.innerHTML;

  const steps = [
    { label: "1 of 6 - mood", ask: "How are you?", key: "bucket", choices: () => Object.keys(buckets), big: true },
    { label: "2 of 6 - texture", ask: "Which word fits?", key: "texture", choices: () => (buckets[state.bucket] || {}).textures || [], big: true,
      hint: (w) => `${w} - ${state.bucket}`, own: true },
    { label: "3 of 6 - gut pick", ask: () => `Tap the ${((buckets[state.bucket] || {}).pick_type || "one")} that pulls you.`, key: "pick",
      choices: () => (buckets[state.bucket] || {}).picks || [] },
    { label: "4 of 6", ask: "What is happening right now?", key: "now", text: true },
    { label: "5 of 6", ask: "What did you just finish?", key: "finished", text: true },
    { label: "6 of 6", ask: "What did you want to do next?", key: "next", text: true },
  ];

  function choose(s, word) {
    if (state[s.key] !== word) {
      state[s.key] = word;
      if (s.key === "bucket") { state.texture = ""; state.pick = ""; }
    }
    state.step += 1;
    render();
  }

  async function useOwn(input) {
    const word = input.value.replace(/\s+/g, " ").trim().slice(0, 60);
    if (!word) { input.focus(); return; }
    $("status").textContent = "adding...";
    try {
      const r = await fetch("/api/texture", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ bucket: state.bucket, word }),
      });
      const j = await r.json();
      if (!j.ok) throw new Error(j.error || "word not added");
      const b = buckets[state.bucket];
      if (b && !b.textures.some((x) => x.toLowerCase() === j.word.toLowerCase())) b.textures.push(j.word);
      const kept = (b && b.textures.find((x) => x.toLowerCase() === j.word.toLowerCase())) || j.word;
      choose(steps[state.step], kept);
    } catch (e) {
      $("status").textContent = String(e.message || e);
    }
  }

  function render() {
    const s = steps[state.step];
    $("step").textContent = s.label;
    $("ask").textContent = typeof s.ask === "function" ? s.ask() : s.ask;
    $("status").textContent = "";
    $("back").style.visibility = state.step ? "visible" : "hidden";
    $("go").textContent = state.step === steps.length - 1 ? "submit" : "next";
    const stage = $("stage");
    stage.textContent = "";
    if (s.text) {
      const ta = document.createElement("textarea");
      ta.value = state[s.key];
      ta.title = "Ctrl+Enter for " + (state.step === steps.length - 1 ? "submit" : "next");
      ta.addEventListener("input", () => { state[s.key] = ta.value; });
      stage.append(ta);
      setTimeout(() => ta.focus(), 0);
      $("go").disabled = false;
      return;
    }
    const wrap = document.createElement("div");
    wrap.className = "choices";
    const hint = document.createElement("p");
    hint.className = "hint";
    for (const word of s.choices()) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "choice" + (s.big ? " big" : "") + (state[s.key] === word ? " on" : "");
      b.textContent = word;
      if (s.hint) {
        b.title = s.hint(word);
        b.addEventListener("mouseenter", () => { hint.textContent = s.hint(word); });
        b.addEventListener("mouseleave", () => { hint.textContent = ""; });
      }
      b.addEventListener("click", () => choose(s, word));
      wrap.append(b);
    }
    stage.append(wrap);
    if (s.own) {
      const ob = document.createElement("button");
      ob.type = "button";
      ob.className = "choice own";
      ob.textContent = "my word isn't here";
      wrap.append(ob);
      const row = document.createElement("div");
      row.className = "own-row";
      row.hidden = true;
      const input = document.createElement("input");
      input.type = "text";
      input.maxLength = 60;
      input.placeholder = "your word";
      input.setAttribute("aria-label", "your word");
      const use = document.createElement("button");
      use.type = "button";
      use.id = "use-own";
      use.className = "quiet";
      use.textContent = "use it";
      input.addEventListener("keydown", (e) => {
        if (e.key === "Enter") { e.preventDefault(); e.stopPropagation(); useOwn(input); }
      });
      use.addEventListener("click", () => useOwn(input));
      ob.addEventListener("click", () => { row.hidden = false; input.focus(); });
      row.append(input, use);
      stage.append(row);
    }
    stage.append(hint);
    $("go").disabled = !state[s.key];
  }

  function closeOrAgain() {
    const api = window.pywebview && window.pywebview.api;
    if (api && api.close) { api.close(); return; }
    window.close();
    // a plain browser tab usually refuses window.close(); offer a fresh quizlet instead
    setTimeout(() => {
      if (window.closed) return;
      const p = document.createElement("p");
      p.className = "kept-after";
      const again = document.createElement("button");
      again.type = "button";
      again.className = "again";
      again.textContent = "another";
      again.addEventListener("click", restart);
      p.append(again);
      card.append(p);
      again.focus();
    }, 400);
  }

  function restart() {
    state = fresh();
    card.innerHTML = cardHTML;
    wire();
    render();
  }

  async function submit() {
    $("go").disabled = true;
    $("status").textContent = "keeping...";
    try {
      const r = await fetch("/api/quizlet", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ bucket: state.bucket, texture: state.texture, pick: state.pick,
          now: state.now, finished: state.finished, next: state.next }),
      });
      const j = await r.json();
      if (!j.ok) throw new Error(j.error || "not kept");
      card.innerHTML = '<p class="kept">kept.</p>';
      setTimeout(closeOrAgain, 1400);
    } catch (e) {
      $("status").textContent = String(e.message || e);
      $("go").disabled = false;
    }
  }

  function advance() {
    if ($("go").disabled) return;
    if (state.step === steps.length - 1) return submit();
    state.step += 1;
    render();
  }

  function wire() {
    $("back").addEventListener("click", () => { if (state.step) { state.step -= 1; render(); } });
    $("go").addEventListener("click", advance);
  }

  // Enter = next/submit. In the writing boxes plain Enter stays a new line; Ctrl+Enter advances.
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Enter" || e.isComposing || !$("go")) return;
    const tag = (e.target && e.target.tagName) || "";
    if (tag === "TEXTAREA") {
      if (e.ctrlKey || e.metaKey) { e.preventDefault(); advance(); }
      return;
    }
    if (tag === "BUTTON" || tag === "INPUT") return; // buttons click themselves; the word box has its own Enter
    e.preventDefault();
    advance();
  });

  // live skin swap from the Surface (same message desk-embed.js handles)
  window.addEventListener("message", (e) => {
    const d = e.data || {};
    if (e.source !== window.parent || d.desk !== "cc.srf" || d.t !== "skin") return;
    if (window.__dsc) window.__dsc.apply(d.skin);
  });

  wire();
  fetch("/api/wheel").then((r) => r.json()).then((j) => { buckets = j.buckets || {}; render(); })
    .catch(() => { $("status").textContent = "wheel.yaml did not load"; });
})();