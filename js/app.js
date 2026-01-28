/**
 * Main application logic for the Guided Journal app.
 * Manages the step-by-step flow: Type -> Motivation -> Writing -> Save
 */

(function () {
  // ---- State ----
  let selectedType = null;
  let selectedMotivation = null;
  let currentPromptIndex = 0;
  let currentPrompts = [];
  let activeFilter = "all";

  // ---- DOM References ----
  const steps = {
    type: document.getElementById("step-type"),
    motivation: document.getElementById("step-motivation"),
    writing: document.getElementById("step-writing"),
    saved: document.getElementById("step-saved"),
    history: document.getElementById("step-history"),
  };

  const els = {
    typeGrid: document.getElementById("type-grid"),
    motivationHeading: document.getElementById("motivation-heading"),
    motivationSubtitle: document.getElementById("motivation-subtitle"),
    motivationOptions: document.getElementById("motivation-options"),
    sessionBadge: document.getElementById("session-badge"),
    motivationBadge: document.getElementById("motivation-badge"),
    guidedPrompt: document.getElementById("guided-prompt"),
    btnNextPrompt: document.getElementById("btn-next-prompt"),
    textarea: document.getElementById("journal-textarea"),
    wordCount: document.getElementById("word-count"),
    btnSave: document.getElementById("btn-save"),
    btnNewEntry: document.getElementById("btn-new-entry"),
    btnPastEntries: document.getElementById("btn-past-entries"),
    btnNewAfterSave: document.getElementById("btn-new-after-save"),
    btnViewEntries: document.getElementById("btn-view-entries"),
    entriesFilter: document.getElementById("entries-filter"),
    entriesList: document.getElementById("entries-list"),
    noEntries: document.getElementById("no-entries"),
    btnStartFirst: document.getElementById("btn-start-first"),
  };

  // ---- Navigation ----
  function showStep(stepKey) {
    Object.values(steps).forEach((s) => s.classList.remove("active"));
    steps[stepKey].classList.add("active");

    // Update nav buttons
    els.btnNewEntry.classList.toggle("active", stepKey !== "history");
    els.btnPastEntries.classList.toggle("active", stepKey === "history");
  }

  // ---- Step 1: Render Journal Types ----
  function renderTypeCards() {
    els.typeGrid.innerHTML = "";
    JOURNAL_TYPES.forEach((type) => {
      const card = document.createElement("button");
      card.className = "type-card";
      card.setAttribute("aria-label", type.name + " journaling");
      card.innerHTML =
        '<span class="type-card-icon">' + type.icon + '</span>' +
        '<div class="type-card-title">' + type.name + '</div>' +
        '<div class="type-card-desc">' + type.description + '</div>';
      card.addEventListener("click", function () {
        selectType(type);
      });
      els.typeGrid.appendChild(card);
    });
  }

  function selectType(type) {
    selectedType = type;
    renderMotivationStep();
    showStep("motivation");
  }

  // ---- Step 2: Render Motivation Options ----
  function renderMotivationStep() {
    els.motivationHeading.textContent =
      "You chose " + selectedType.name + " journaling. What\u2019s bringing you here today?";
    els.motivationSubtitle.textContent =
      "Your motivation helps us pick the right prompts for your session.";

    els.motivationOptions.innerHTML = "";
    selectedType.motivations.forEach(function (mot) {
      var btn = document.createElement("button");
      btn.className = "motivation-option";
      btn.innerHTML =
        '<span class="motivation-label">' + mot.label + '</span>' +
        '<span class="motivation-desc">' + mot.description + '</span>';
      btn.addEventListener("click", function () {
        selectMotivation(mot);
      });
      els.motivationOptions.appendChild(btn);
    });
  }

  function selectMotivation(motivation) {
    selectedMotivation = motivation;
    currentPromptIndex = 0;
    currentPrompts = selectedType.prompts[motivation.id] || [];
    renderWritingStep();
    showStep("writing");
  }

  // ---- Step 3: Render Writing Step ----
  function renderWritingStep() {
    els.sessionBadge.textContent = selectedType.icon + " " + selectedType.name;
    els.motivationBadge.textContent = selectedMotivation.label;
    els.textarea.value = "";
    updateWordCount();
    showCurrentPrompt();
  }

  function showCurrentPrompt() {
    if (currentPrompts.length === 0) {
      els.guidedPrompt.textContent = "Write whatever comes to mind.";
      els.btnNextPrompt.style.display = "none";
      return;
    }
    els.guidedPrompt.textContent = currentPrompts[currentPromptIndex];
    els.btnNextPrompt.style.display = "inline-block";
    els.btnNextPrompt.textContent =
      currentPromptIndex < currentPrompts.length - 1
        ? "Next Prompt (" + (currentPromptIndex + 1) + "/" + currentPrompts.length + ")"
        : "Back to First Prompt";
  }

  function nextPrompt() {
    currentPromptIndex = (currentPromptIndex + 1) % currentPrompts.length;
    showCurrentPrompt();
  }

  function updateWordCount() {
    var text = els.textarea.value.trim();
    var count = text === "" ? 0 : text.split(/\s+/).length;
    els.wordCount.textContent = count + (count === 1 ? " word" : " words");
    els.btnSave.disabled = count === 0;
  }

  // ---- Step 4: Save Entry ----
  function saveEntry() {
    var text = els.textarea.value.trim();
    if (!text) return;

    JournalStorage.save({
      type: selectedType.id,
      typeName: selectedType.name,
      typeIcon: selectedType.icon,
      motivation: selectedMotivation.id,
      motivationLabel: selectedMotivation.label,
      prompt: currentPrompts[currentPromptIndex] || "",
      text: text,
    });

    showStep("saved");
  }

  // ---- Past Entries ----
  function renderHistory() {
    var entries = activeFilter === "all"
      ? JournalStorage.getAll()
      : JournalStorage.getByType(activeFilter);

    renderFilterButtons();

    if (entries.length === 0) {
      els.entriesList.style.display = "none";
      els.noEntries.style.display = "block";
      return;
    }

    els.entriesList.style.display = "flex";
    els.noEntries.style.display = "none";
    els.entriesList.innerHTML = "";

    entries.forEach(function (entry) {
      var card = document.createElement("div");
      card.className = "entry-card";

      var dateStr = new Date(entry.date).toLocaleDateString("en-US", {
        weekday: "short",
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });

      var preview = entry.text.length > 200
        ? entry.text.substring(0, 200) + "..."
        : entry.text;

      card.innerHTML =
        '<div class="entry-card-header">' +
          '<div class="entry-card-meta">' +
            '<span class="entry-card-type">' +
              (entry.typeIcon || "") + " " + escapeHtml(entry.typeName) +
            '</span>' +
            '<span class="entry-card-date">' + dateStr + '</span>' +
          '</div>' +
        '</div>' +
        (entry.prompt
          ? '<div class="entry-card-prompt">"' + escapeHtml(entry.prompt) + '"</div>'
          : '') +
        '<div class="entry-card-preview">' + escapeHtml(preview) + '</div>' +
        '<div class="entry-card-actions">' +
          '<button class="btn-small btn-expand">Read More</button>' +
          '<button class="btn-delete">Delete</button>' +
        '</div>';

      // Expand
      card.querySelector(".btn-expand").addEventListener("click", function () {
        openEntryModal(entry, dateStr);
      });

      // Delete
      card.querySelector(".btn-delete").addEventListener("click", function () {
        if (confirm("Delete this journal entry? This cannot be undone.")) {
          JournalStorage.delete(entry.id);
          renderHistory();
        }
      });

      els.entriesList.appendChild(card);
    });
  }

  function renderFilterButtons() {
    var usedTypes = JournalStorage.getUsedTypes();
    els.entriesFilter.innerHTML = "";

    // "All" button
    var allBtn = document.createElement("button");
    allBtn.className = "filter-btn" + (activeFilter === "all" ? " active" : "");
    allBtn.textContent = "All";
    allBtn.dataset.filter = "all";
    allBtn.addEventListener("click", function () {
      activeFilter = "all";
      renderHistory();
    });
    els.entriesFilter.appendChild(allBtn);

    // Type filter buttons
    usedTypes.forEach(function (typeId) {
      var typeObj = JOURNAL_TYPES.find(function (t) { return t.id === typeId; });
      if (!typeObj) return;
      var btn = document.createElement("button");
      btn.className = "filter-btn" + (activeFilter === typeId ? " active" : "");
      btn.textContent = typeObj.icon + " " + typeObj.name;
      btn.dataset.filter = typeId;
      btn.addEventListener("click", function () {
        activeFilter = typeId;
        renderHistory();
      });
      els.entriesFilter.appendChild(btn);
    });
  }

  // ---- Entry Modal ----
  function openEntryModal(entry, dateStr) {
    // Create modal if it doesn't exist
    var modal = document.querySelector(".entry-expanded");
    if (!modal) {
      modal = document.createElement("div");
      modal.className = "entry-expanded";
      modal.innerHTML =
        '<div class="entry-expanded-content">' +
          '<button class="entry-expanded-close">&times;</button>' +
          '<div class="entry-card-meta" style="margin-bottom:12px;">' +
            '<span class="entry-card-type" id="modal-type"></span>' +
            '<span class="entry-card-date" id="modal-date"></span>' +
          '</div>' +
          '<div class="entry-card-prompt" id="modal-prompt"></div>' +
          '<div class="entry-expanded-body" id="modal-body"></div>' +
        '</div>';
      document.body.appendChild(modal);

      modal.querySelector(".entry-expanded-close").addEventListener("click", function () {
        modal.classList.remove("open");
      });
      modal.addEventListener("click", function (e) {
        if (e.target === modal) {
          modal.classList.remove("open");
        }
      });
    }

    document.getElementById("modal-type").textContent =
      (entry.typeIcon || "") + " " + entry.typeName;
    document.getElementById("modal-date").textContent = dateStr;
    document.getElementById("modal-prompt").textContent =
      entry.prompt ? '"' + entry.prompt + '"' : "";
    document.getElementById("modal-body").textContent = entry.text;

    modal.classList.add("open");
  }

  // ---- Utility ----
  function escapeHtml(str) {
    var div = document.createElement("div");
    div.appendChild(document.createTextNode(str));
    return div.innerHTML;
  }

  function resetFlow() {
    selectedType = null;
    selectedMotivation = null;
    currentPromptIndex = 0;
    currentPrompts = [];
    els.textarea.value = "";
    showStep("type");
  }

  // ---- Event Listeners ----
  els.btnNextPrompt.addEventListener("click", nextPrompt);
  els.textarea.addEventListener("input", updateWordCount);
  els.btnSave.addEventListener("click", saveEntry);

  els.btnNewEntry.addEventListener("click", resetFlow);
  els.btnPastEntries.addEventListener("click", function () {
    renderHistory();
    showStep("history");
  });

  els.btnNewAfterSave.addEventListener("click", resetFlow);
  els.btnViewEntries.addEventListener("click", function () {
    renderHistory();
    showStep("history");
  });

  if (els.btnStartFirst) {
    els.btnStartFirst.addEventListener("click", resetFlow);
  }

  // Back buttons
  document.querySelectorAll(".back-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.dataset.back;
      if (target === "step-type") showStep("type");
      else if (target === "step-motivation") showStep("motivation");
    });
  });

  // Keyboard shortcut: Ctrl/Cmd+Enter to save
  els.textarea.addEventListener("keydown", function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      if (!els.btnSave.disabled) {
        saveEntry();
      }
    }
  });

  // ---- Init ----
  renderTypeCards();
  els.btnSave.disabled = true;
})();
