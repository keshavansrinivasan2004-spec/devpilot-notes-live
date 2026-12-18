const notesList = document.getElementById("notes-list");
const form = document.getElementById("note-form");
const formError = document.getElementById("form-error");
const searchInput = document.getElementById("search-input");
const filterPriority = document.getElementById("filter-priority");

async function loadNotes() {
  const params = new URLSearchParams();
  if (searchInput.value.trim()) params.set("q", searchInput.value.trim());
  if (filterPriority.value) params.set("priority", filterPriority.value);
  const res = await fetch(`/api/notes?${params.toString()}`);
  const data = await res.json();
  document.getElementById("stat-total").textContent = data.stats.total;
  document.getElementById("stat-pending").textContent = data.stats.pending;
  document.getElementById("stat-done").textContent = data.stats.completed;

  if (!data.items.length) {
    notesList.innerHTML = `<div class="empty">No notes match your filter yet. Add one above!</div>`;
    return;
  }

  notesList.innerHTML = "";
  for (const n of data.items) {
    const card = document.createElement("article");
    card.className = `note ${n.done ? "done" : ""}`;

    const content = document.createElement("div");
    const h3 = document.createElement("h3");
    h3.textContent = n.title;
    content.appendChild(h3);

    if (n.body) {
      const p = document.createElement("p");
      p.textContent = n.body;
      content.appendChild(p);
    }

    const meta = document.createElement("div");
    meta.className = "meta";
    const prio = document.createElement("span");
    prio.className = `pill pill-${n.priority}`;
    prio.textContent = n.priority;
    meta.appendChild(prio);
    for (const tag of n.tags || []) {
      const t = document.createElement("span");
      t.className = "pill pill-tag";
      t.textContent = `#${tag}`;
      meta.appendChild(t);
    }
    content.appendChild(meta);

    const actions = document.createElement("div");
    actions.className = "note-actions";
    const toggleBtn = document.createElement("button");
    toggleBtn.className = "btn-ghost";
    toggleBtn.textContent = n.done ? "Reopen" : "Done";
    toggleBtn.onclick = async () => {
      await fetch(`/api/notes/${encodeURIComponent(n.id)}/toggle`, { method: "PATCH" });
      await loadNotes();
    };
    const delBtn = document.createElement("button");
    delBtn.className = "btn-ghost btn-danger";
    delBtn.textContent = "Delete";
    delBtn.onclick = async () => {
      await fetch(`/api/notes/${encodeURIComponent(n.id)}`, { method: "DELETE" });
      await loadNotes();
    };
    actions.append(toggleBtn, delBtn);

    card.append(content, actions);
    notesList.appendChild(card);
  }
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  formError.classList.add("hidden");
  const payload = {
    title: document.getElementById("note-title").value,
    body: document.getElementById("note-body").value,
    priority: document.getElementById("note-priority").value,
    tags: document.getElementById("note-tags").value,
  };
  const res = await fetch("/api/notes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) {
    formError.textContent = data.error || "Could not create note";
    formError.classList.remove("hidden");
    return;
  }
  form.reset();
  await loadNotes();
});

searchInput.addEventListener("input", () => void loadNotes());
filterPriority.addEventListener("change", () => void loadNotes());
void loadNotes();
