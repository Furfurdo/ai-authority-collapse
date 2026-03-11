const ui = {
  controlPanel: document.getElementById("controlPanel"),
  uiLang: document.getElementById("uiLang"),
  question: document.getElementById("question"),
  apiKey: document.getElementById("apiKey"),
  toggleKeyBtn: document.getElementById("toggleKeyBtn"),
  modelSelect: document.getElementById("modelSelect"),
  customModelField: document.getElementById("customModelField"),
  customModel: document.getElementById("customModel"),
  baseUrl: document.getElementById("baseUrl"),
  temperature: document.getElementById("temperature"),
  lang: document.getElementById("lang"),
  memoryMode: document.getElementById("memoryMode"),
  advancedBox: document.getElementById("advancedBox"),
  chips: Array.from(document.querySelectorAll(".chip")),

  sessionMeter: document.getElementById("sessionMeter"),
  progressText: document.getElementById("progressText"),
  meterFill: document.getElementById("meterFill"),
  nextSpeakerBadge: document.getElementById("nextSpeakerBadge"),

  startBtn: document.getElementById("startBtn"),
  stepBtn: document.getElementById("stepBtn"),
  endBtn: document.getElementById("endBtn"),
  summaryBtn: document.getElementById("summaryBtn"),
  resetBtn: document.getElementById("resetBtn"),
  downloadMdBtn: document.getElementById("downloadMdBtn"),
  downloadJsonBtn: document.getElementById("downloadJsonBtn"),
  statusBox: document.getElementById("statusBox"),
  errorBox: document.getElementById("errorBox"),
  emptyState: document.getElementById("emptyState"),
  resultBody: document.getElementById("resultBody"),
  metaBadges: document.getElementById("metaBadges"),
  stanceA: document.getElementById("stanceA"),
  stanceB: document.getElementById("stanceB"),
  roundList: document.getElementById("roundList"),
  summaryCard: document.getElementById("summaryCard"),
  summaryText: document.getElementById("summaryText"),
};

const I18N = {
  en: {
    title: "AI Authority Collapse",
    ui_language: "UI Language",
    subtitle: "Step-by-step AI vs AI debate in your browser.",
    hint_shortcut: "Shortcut: Ctrl + Enter to Start/Continue.",
    field_question: "Question",
    ph_question: "Example: Will AI replace programmers?",
    field_api_key: "API Key",
    ph_api_key: "OpenAI or Gemini key",
    api_key_not_saved: "For security, API key is only kept in memory for this tab and is never saved.",
    btn_show: "Show",
    btn_hide: "Hide",
    field_model: "Model",
    opt_custom: "Custom...",
    field_custom_model: "Custom Model",
    ph_custom_model: "Enter full model id",
    advanced_settings: "Advanced Settings",
    field_base_url: "Base URL (optional)",
    field_temperature: "Temperature (optional)",
    ph_temperature: "Leave empty for default",
    field_debate_lang: "Debate Language",
    opt_debate_lang_zh: "Chinese",
    opt_debate_lang_en: "English",
    field_memory: "Memory",
    opt_memory_dual: "dual (independent)",
    opt_memory_single: "single (shared)",
    btn_start: "Start New Debate (AI-A)",
    btn_running: "Debate Running",
    btn_continue: "Continue",
    btn_continue_with_speaker: "Continue ({speaker})",
    btn_end: "End Debate",
    btn_summary: "Generate Summary",
    btn_summary_done: "Summary Generated",
    btn_reset: "Reset Session",
    btn_download_md: "Download Markdown",
    btn_download_json: "Download JSON",
    result_title: "Result",
    empty_state: 'Click "Start New Debate (AI-A)" to begin. Continue as long as you want, then end and generate summary.',
    summary_title: "Summary",
    status_ready: "• Ready.",
    status_starting: "• Starting new debate and generating AI-A...",
    status_generating_next: "• Generating next message...",
    status_ending: "• Ending debate...",
    status_generating_summary: "• Generating summary...",
    status_ended: "• Debate ended. You can now generate summary.",
    status_summary_ready: "• Summary generated.",
    status_session_reset: "• Session reset.",
    status_session_cleared: "• Session cleared.",
    no_active_session: "No active session. Start a new debate first.",
    error_enter_question: "Please enter a question first.",
    error_choose_model: "Please choose a model or input a custom model.",
    error_failed: "Failed: {message}",
    progress_messages: "Messages: {current}",
    next_speaker: "Next: {speaker}",
    completed: "Ended",
    generated_event: "Generated {speaker} in Round {round}",
    badge_model: "model",
    badge_mode: "mode",
    badge_messages: "messages",
    badge_custom_endpoint: "custom endpoint",
    badge_ended: "ended",
    badge_summary: "summary",
    pending: "(pending)",
  },
  zh: {
    title: "AI 权威崩塌",
    ui_language: "界面语言",
    subtitle: "在浏览器里逐步观看 AI 与 AI 互相反驳。",
    hint_shortcut: "快捷键：Ctrl + Enter 可开始/继续。",
    field_question: "问题",
    ph_question: "例如：AI会不会取代程序员？",
    field_api_key: "API Key",
    ph_api_key: "OpenAI 或 Gemini key",
    api_key_not_saved: "为安全起见，API key 仅保存在当前标签页内存中，不会持久保存。",
    btn_show: "显示",
    btn_hide: "隐藏",
    field_model: "模型",
    opt_custom: "自定义...",
    field_custom_model: "自定义模型",
    ph_custom_model: "输入完整模型 ID",
    advanced_settings: "高级设置",
    field_base_url: "Base URL（可选）",
    field_temperature: "温度（可选）",
    ph_temperature: "留空使用默认",
    field_debate_lang: "辩论语言",
    opt_debate_lang_zh: "中文",
    opt_debate_lang_en: "英文",
    field_memory: "记忆模式",
    opt_memory_dual: "dual（独立）",
    opt_memory_single: "single（共享）",
    btn_start: "开始新辩论（AI-A）",
    btn_running: "辩论进行中",
    btn_continue: "继续",
    btn_continue_with_speaker: "继续（{speaker}）",
    btn_end: "结束辩论",
    btn_summary: "生成总结",
    btn_summary_done: "总结已生成",
    btn_reset: "重置会话",
    btn_download_md: "下载 Markdown",
    btn_download_json: "下载 JSON",
    result_title: "结果",
    empty_state: "点击“开始新辩论（AI-A）”开始。你可以一直点击继续，想结束时再手动结束并生成总结。",
    summary_title: "辩论总结",
    status_ready: "• 已就绪。",
    status_starting: "• 正在创建新辩论并生成 AI-A...",
    status_generating_next: "• 正在生成下一条发言...",
    status_ending: "• 正在结束辩论...",
    status_generating_summary: "• 正在生成总结...",
    status_ended: "• 辩论已结束。现在可以生成总结。",
    status_summary_ready: "• 总结已生成。",
    status_session_reset: "• 会话已重置。",
    status_session_cleared: "• 会话已清空。",
    no_active_session: "没有进行中的会话，请先开始新辩论。",
    error_enter_question: "请先输入问题。",
    error_choose_model: "请选择模型，或填写自定义模型。",
    error_failed: "失败：{message}",
    progress_messages: "消息数：{current}",
    next_speaker: "下一位：{speaker}",
    completed: "已结束",
    generated_event: "已生成 Round {round} 的 {speaker}",
    badge_model: "模型",
    badge_mode: "模式",
    badge_messages: "消息",
    badge_custom_endpoint: "自定义端点",
    badge_ended: "已结束",
    badge_summary: "含总结",
    pending: "（待生成）",
  },
};

let latestResult = null;
let latestMarkdown = "";
let latestResolved = { model: "", base_url: "", notices: [] };
let latestEvent = null;
let currentSessionId = "";
let busy = false;

const STORAGE_KEYS = {
  uiLang: "aac_ui_lang",
  modelSelect: "aac_model_select",
  customModel: "aac_custom_model",
  baseUrl: "aac_base_url",
  lang: "aac_lang",
  memoryMode: "aac_memory_mode",
  temperature: "aac_temperature",
  advancedOpen: "aac_advanced_open",
};

function currentUiLang() {
  return ui.uiLang.value === "zh" ? "zh" : "en";
}

function t(key, vars = {}) {
  const lang = currentUiLang();
  const base = I18N[lang][key] ?? I18N.en[key] ?? key;
  return base.replace(/\{(\w+)\}/g, (_m, name) => String(vars[name] ?? ""));
}

function selectedModel() {
  const selected = ui.modelSelect.value;
  if (selected === "__custom__") {
    return ui.customModel.value.trim();
  }
  return selected;
}

function isInProgress() {
  return Boolean(currentSessionId && latestResult && !latestResult.ended);
}

function isEnded() {
  return Boolean(currentSessionId && latestResult && latestResult.ended);
}

function canGenerateSummary() {
  return Boolean(isEnded() && !(latestResult.summary || "").trim());
}

function updateCustomModelVisibility() {
  const isCustom = ui.modelSelect.value === "__custom__";
  ui.customModelField.classList.toggle("hidden", !isCustom);
}

function restoreModelSelection(savedSelect, savedCustom) {
  const options = Array.from(ui.modelSelect.options).map((opt) => opt.value);
  if (!savedSelect) {
    ui.modelSelect.value = "gpt-4o-mini";
    return;
  }
  if (options.includes(savedSelect)) {
    ui.modelSelect.value = savedSelect;
    return;
  }
  ui.modelSelect.value = "__custom__";
  ui.customModel.value = savedSelect || savedCustom || "";
}

function updateToggleKeyBtnLabel() {
  ui.toggleKeyBtn.textContent = ui.apiKey.type === "password" ? t("btn_show") : t("btn_hide");
}

function applyI18n() {
  document.documentElement.lang = currentUiLang() === "zh" ? "zh-CN" : "en";

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (key) el.textContent = t(key);
  });

  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const key = el.getAttribute("data-i18n-placeholder");
    if (key) el.setAttribute("placeholder", t(key));
  });

  ui.chips.forEach((chip) => {
    const lang = currentUiLang();
    const label = chip.getAttribute(`data-label-${lang}`) || chip.getAttribute("data-label-en") || "";
    const q = chip.getAttribute(`data-q-${lang}`) || chip.getAttribute("data-q-en") || "";
    chip.textContent = label;
    chip.dataset.q = q;
  });

  updateToggleKeyBtnLabel();
  updateActionLabels();
  renderSessionMeter(latestResult);
}

function loadPersistedSettings() {
  // Security: never persist API key across page reloads.
  localStorage.removeItem("aac_api_key");
  sessionStorage.removeItem("aac_api_key");

  ui.uiLang.value = localStorage.getItem(STORAGE_KEYS.uiLang) || "zh";
  ui.apiKey.value = "";

  const savedSelect = localStorage.getItem(STORAGE_KEYS.modelSelect) || "gpt-4o-mini";
  const savedCustom = localStorage.getItem(STORAGE_KEYS.customModel) || "";
  restoreModelSelection(savedSelect, savedCustom);

  ui.baseUrl.value = localStorage.getItem(STORAGE_KEYS.baseUrl) || "";
  ui.lang.value = localStorage.getItem(STORAGE_KEYS.lang) || "zh";
  ui.memoryMode.value = localStorage.getItem(STORAGE_KEYS.memoryMode) || "dual";
  ui.temperature.value = localStorage.getItem(STORAGE_KEYS.temperature) || "";

  const advancedOpen = (localStorage.getItem(STORAGE_KEYS.advancedOpen) ?? "0") === "1";
  ui.advancedBox.open = advancedOpen;

  updateCustomModelVisibility();
  applyI18n();
}

function saveSettings() {
  localStorage.setItem(STORAGE_KEYS.uiLang, ui.uiLang.value);
  localStorage.setItem(STORAGE_KEYS.modelSelect, ui.modelSelect.value);
  localStorage.setItem(STORAGE_KEYS.customModel, ui.customModel.value.trim());
  localStorage.setItem(STORAGE_KEYS.baseUrl, ui.baseUrl.value.trim());
  localStorage.setItem(STORAGE_KEYS.lang, ui.lang.value);
  localStorage.setItem(STORAGE_KEYS.memoryMode, ui.memoryMode.value);
  localStorage.setItem(STORAGE_KEYS.temperature, ui.temperature.value.trim());
  localStorage.setItem(STORAGE_KEYS.advancedOpen, ui.advancedBox.open ? "1" : "0");
}

function setStatus(text) {
  ui.statusBox.textContent = text || "";
}

function setError(text) {
  if (!text) {
    ui.errorBox.textContent = "";
    ui.errorBox.classList.add("hidden");
    return;
  }
  ui.errorBox.textContent = text;
  ui.errorBox.classList.remove("hidden");
}

function createBadge(text) {
  const el = document.createElement("span");
  el.className = "badge";
  el.textContent = text;
  return el;
}

function renderSessionMeter(result) {
  if (!result) {
    ui.sessionMeter.classList.add("hidden");
    ui.progressText.textContent = t("progress_messages", { current: 0 });
    ui.nextSpeakerBadge.textContent = t("next_speaker", { speaker: "AI-A" });
    ui.meterFill.style.width = "0%";
    return;
  }

  const messageCount = Number(result.message_count || 0);
  const ratio = Math.min(100, messageCount * 6);
  const next = result.ended ? t("completed") : (result.next_speaker || "AI-A");

  ui.sessionMeter.classList.remove("hidden");
  ui.progressText.textContent = t("progress_messages", { current: messageCount });
  ui.nextSpeakerBadge.textContent = result.ended ? t("completed") : t("next_speaker", { speaker: next });
  ui.meterFill.style.width = `${ratio}%`;
}

function setConfigLocked(locked) {
  const lockable = [
    ui.question,
    ui.apiKey,
    ui.toggleKeyBtn,
    ui.modelSelect,
    ui.customModel,
    ui.baseUrl,
    ui.temperature,
    ui.lang,
    ui.memoryMode,
  ];

  lockable.forEach((el) => {
    if (!el) return;
    el.disabled = locked;
  });

  ui.chips.forEach((chip) => {
    chip.disabled = locked;
  });

  ui.controlPanel.classList.toggle("locked", locked);
}

function updateActionLabels() {
  if (isInProgress()) {
    ui.startBtn.textContent = t("btn_running");
    const speaker = latestResult?.next_speaker || "AI-A";
    ui.stepBtn.textContent = t("btn_continue_with_speaker", { speaker });
  } else {
    ui.startBtn.textContent = t("btn_start");
    ui.stepBtn.textContent = t("btn_continue");
  }

  if (latestResult?.summary) {
    ui.summaryBtn.textContent = t("btn_summary_done");
  } else {
    ui.summaryBtn.textContent = t("btn_summary");
  }
}

function updateButtonStates() {
  const inProgress = isInProgress();
  const ended = isEnded();

  ui.startBtn.disabled = busy || inProgress;
  ui.stepBtn.disabled = busy || !inProgress;
  ui.endBtn.disabled = busy || !inProgress;
  ui.summaryBtn.disabled = busy || !canGenerateSummary();
  ui.resetBtn.disabled = busy || !currentSessionId;
  ui.downloadMdBtn.disabled = !latestResult;
  ui.downloadJsonBtn.disabled = !latestResult;

  setConfigLocked(inProgress || busy);
  updateActionLabels();

  if (ended && !latestResult?.summary && !busy) {
    setStatus(t("status_ended"));
  }
}

function clearResult() {
  latestResult = null;
  latestMarkdown = "";
  latestEvent = null;

  ui.metaBadges.innerHTML = "";
  ui.roundList.innerHTML = "";
  ui.summaryText.innerHTML = "";
  ui.summaryCard.classList.add("hidden");
  ui.resultBody.classList.add("hidden");
  ui.emptyState.classList.remove("hidden");
  renderSessionMeter(null);
}

function splitSentences(text) {
  const normalized = (text || "").replace(/\r\n/g, "\n").trim();
  if (!normalized) return [];
  if (normalized.includes("\n")) {
    return normalized.split(/\n+/).map((line) => line.trim()).filter(Boolean);
  }
  const matches = normalized.match(/[^。！？.!?]+[。！？.!?]?/g);
  if (!matches) return [normalized];
  return matches.map((part) => part.trim()).filter(Boolean);
}

function splitIntoParagraphs(text, maxChars = 130) {
  const sentences = splitSentences(text);
  if (!sentences.length) return [];

  const paragraphs = [];
  let current = "";
  sentences.forEach((sentence) => {
    const next = current ? `${current} ${sentence}` : sentence;
    if (next.length > maxChars && current) {
      paragraphs.push(current.trim());
      current = sentence;
    } else {
      current = next;
    }
  });
  if (current.trim()) paragraphs.push(current.trim());
  return paragraphs;
}

function appendParagraphs(container, text) {
  const paragraphs = splitIntoParagraphs(text);
  if (!paragraphs.length) {
    const p = document.createElement("p");
    p.className = "speaker-paragraph pending";
    p.textContent = t("pending");
    container.appendChild(p);
    return;
  }

  paragraphs.forEach((line) => {
    const p = document.createElement("p");
    p.className = "speaker-paragraph";
    p.textContent = line;
    container.appendChild(p);
  });
}

function createSpeakerBlock(type, label, text) {
  const row = document.createElement("div");
  row.className = `speaker-row ${type}`;

  const labelEl = document.createElement("span");
  labelEl.className = "speaker-label";
  labelEl.textContent = label;

  const textWrap = document.createElement("div");
  textWrap.className = "speaker-text";
  appendParagraphs(textWrap, text);

  row.appendChild(labelEl);
  row.appendChild(textWrap);
  return row;
}

function renderTurns(turns, latestEventParam) {
  ui.roundList.innerHTML = "";
  let latestCard = null;

  turns.forEach((turn) => {
    const card = document.createElement("article");
    card.className = "round-card";

    if (latestEventParam && latestEventParam.round_index === turn.round_index) {
      card.classList.add("latest");
      latestCard = card;
    }

    const title = document.createElement("h4");
    title.textContent = `Round ${turn.round_index}`;
    card.appendChild(title);
    card.appendChild(createSpeakerBlock("a", "AI-A", turn.ai_a || ""));
    card.appendChild(createSpeakerBlock("b", "AI-B", turn.ai_b || ""));
    ui.roundList.appendChild(card);
  });

  if (latestCard) {
    latestCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function renderSummary(summaryText) {
  ui.summaryText.innerHTML = "";
  const lines = (summaryText || "").replace(/\r\n/g, "\n").split("\n");
  let listEl = null;

  const closeList = () => {
    if (listEl) {
      ui.summaryText.appendChild(listEl);
      listEl = null;
    }
  };

  lines.forEach((rawLine) => {
    const line = rawLine.trim();
    if (!line) {
      closeList();
      return;
    }

    if (line.startsWith("#")) {
      closeList();
      const h = document.createElement("h4");
      h.className = "summary-heading";
      h.textContent = line.replace(/^#+\s*/, "");
      ui.summaryText.appendChild(h);
      return;
    }

    if (/^[-*]\s+/.test(line)) {
      if (!listEl) {
        listEl = document.createElement("ul");
        listEl.className = "summary-list";
      }
      const li = document.createElement("li");
      li.textContent = line.replace(/^[-*]\s+/, "");
      listEl.appendChild(li);
      return;
    }

    closeList();
    const pWrap = document.createElement("div");
    pWrap.className = "summary-paragraph-wrap";
    appendParagraphs(pWrap, line);
    ui.summaryText.appendChild(pWrap);
  });

  closeList();
}

function renderResult(payload, { keepStatus = false } = {}) {
  const { result, resolved, latest_event: event } = payload;
  latestResult = result;
  latestMarkdown = payload.markdown || "";
  latestResolved = resolved || latestResolved;
  latestEvent = event || null;

  ui.emptyState.classList.add("hidden");
  ui.resultBody.classList.remove("hidden");

  ui.metaBadges.innerHTML = "";
  ui.metaBadges.appendChild(createBadge(`${t("badge_model")}: ${latestResolved.model}`));
  ui.metaBadges.appendChild(createBadge(`${t("badge_mode")}: ${result.memory_mode}`));
  ui.metaBadges.appendChild(createBadge(`${t("badge_messages")}: ${result.message_count || 0}`));

  if (latestResolved.base_url) {
    ui.metaBadges.appendChild(createBadge(t("badge_custom_endpoint")));
  }
  if (result.ended) {
    ui.metaBadges.appendChild(createBadge(t("badge_ended")));
  }
  if (result.summary) {
    ui.metaBadges.appendChild(createBadge(t("badge_summary")));
  }

  ui.stanceA.textContent = result.stance_a;
  ui.stanceB.textContent = result.stance_b;
  renderTurns(result.turns || [], latestEvent);
  renderSessionMeter(result);

  if (result.summary) {
    renderSummary(result.summary);
    ui.summaryCard.classList.remove("hidden");
  } else {
    ui.summaryText.innerHTML = "";
    ui.summaryCard.classList.add("hidden");
  }

  if (!keepStatus) {
    if (latestEvent) {
      setStatus(`• ${t("generated_event", { speaker: latestEvent.speaker, round: latestEvent.round_index })}`);
    } else if (result.summary) {
      setStatus(t("status_summary_ready"));
    } else if (result.ended) {
      setStatus(t("status_ended"));
    }
  }

  updateButtonStates();
}

async function apiPost(path, body) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const raw = await response.text();
  let data = null;
  try {
    data = JSON.parse(raw);
  } catch (_err) {
    throw new Error(
      `Server returned non-JSON response (HTTP ${response.status}). ` +
      `Endpoint: ${path}. Please open the app at http://127.0.0.1:7860 and refresh the page.`
    );
  }

  if (!response.ok || !data.ok) {
    throw new Error(data.error || `HTTP ${response.status}`);
  }
  return data;
}

function buildSessionPayload() {
  return {
    question: ui.question.value.trim(),
    api_key: ui.apiKey.value.trim(),
    model: selectedModel() || "gpt-4o-mini",
    base_url: ui.baseUrl.value.trim(),
    lang: ui.lang.value,
    memory_mode: ui.memoryMode.value,
    temperature: ui.temperature.value.trim() === "" ? null : Number(ui.temperature.value),
  };
}

async function startSession() {
  const question = ui.question.value.trim();
  if (!question) {
    setError(t("error_enter_question"));
    return;
  }

  const model = selectedModel();
  if (!model) {
    setError(t("error_choose_model"));
    return;
  }

  busy = true;
  setError("");
  setStatus(t("status_starting"));
  updateButtonStates();

  if (currentSessionId) {
    try {
      await apiPost("/api/session/reset", { session_id: currentSessionId });
    } catch (_err) {
      // ignore stale cleanup errors
    }
    currentSessionId = "";
  }

  clearResult();
  saveSettings();

  try {
    const data = await apiPost("/api/session/start", buildSessionPayload());
    currentSessionId = data.session_id;
    renderResult(data);
  } catch (err) {
    setStatus("");
    setError(t("error_failed", { message: err.message }));
    currentSessionId = "";
  } finally {
    busy = false;
    updateButtonStates();
  }
}

async function continueDebate() {
  if (!currentSessionId) {
    setError(t("no_active_session"));
    return;
  }

  busy = true;
  setError("");
  setStatus(t("status_generating_next"));
  updateButtonStates();

  try {
    const data = await apiPost("/api/session/step", { session_id: currentSessionId });
    renderResult(data);
  } catch (err) {
    setError(t("error_failed", { message: err.message }));
  } finally {
    busy = false;
    updateButtonStates();
  }
}

async function endDebate() {
  if (!currentSessionId) {
    setError(t("no_active_session"));
    return;
  }

  busy = true;
  setError("");
  setStatus(t("status_ending"));
  updateButtonStates();

  try {
    const data = await apiPost("/api/session/end", { session_id: currentSessionId });
    renderResult(data);
  } catch (err) {
    setError(t("error_failed", { message: err.message }));
  } finally {
    busy = false;
    updateButtonStates();
  }
}

async function generateSummary() {
  if (!currentSessionId) {
    setError(t("no_active_session"));
    return;
  }

  busy = true;
  setError("");
  setStatus(t("status_generating_summary"));
  updateButtonStates();

  try {
    const data = await apiPost("/api/session/summary", { session_id: currentSessionId });
    renderResult(data);
  } catch (err) {
    setError(t("error_failed", { message: err.message }));
  } finally {
    busy = false;
    updateButtonStates();
  }
}

async function resetSession() {
  if (!currentSessionId) {
    clearResult();
    setStatus(t("status_session_cleared"));
    updateButtonStates();
    return;
  }

  busy = true;
  setError("");
  setStatus(t("status_session_reset"));
  updateButtonStates();

  try {
    await apiPost("/api/session/reset", { session_id: currentSessionId });
  } catch (_err) {
    // ignore reset errors and clear anyway
  } finally {
    currentSessionId = "";
    latestResolved = { model: "", base_url: "", notices: [] };
    busy = false;
    clearResult();
    setStatus(t("status_session_reset"));
    updateButtonStates();
  }
}

function downloadText(filename, content, contentType) {
  const blob = new Blob([content], { type: contentType });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function safeFileStem(text) {
  return (text || "debate")
    .replace(/[^\w\u4e00-\u9fff-]+/g, "-")
    .replace(/^[-_]+|[-_]+$/g, "")
    .slice(0, 42) || "debate";
}

function handleKeyboardShortcut(event) {
  if (!(event.ctrlKey || event.metaKey) || event.key !== "Enter") {
    return;
  }

  event.preventDefault();
  if (busy) return;

  if (isInProgress()) {
    continueDebate();
  } else {
    startSession();
  }
}

function bindEvents() {
  ui.uiLang.addEventListener("change", () => {
    applyI18n();
    saveSettings();
    if (latestResult) {
      renderResult({
        result: latestResult,
        resolved: latestResolved,
        status: [],
        latest_event: latestEvent,
        markdown: latestMarkdown,
      }, { keepStatus: true });
    } else {
      setStatus(t("status_ready"));
    }
  });

  ui.modelSelect.addEventListener("change", () => {
    updateCustomModelVisibility();
    saveSettings();
  });

  ui.toggleKeyBtn.addEventListener("click", () => {
    const show = ui.apiKey.type === "password";
    ui.apiKey.type = show ? "text" : "password";
    updateToggleKeyBtnLabel();
  });

  ui.advancedBox.addEventListener("toggle", saveSettings);

  ui.startBtn.addEventListener("click", startSession);
  ui.stepBtn.addEventListener("click", continueDebate);
  ui.endBtn.addEventListener("click", endDebate);
  ui.summaryBtn.addEventListener("click", generateSummary);
  ui.resetBtn.addEventListener("click", resetSession);

  ui.chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      if (chip.disabled) return;
      ui.question.value = chip.dataset.q || "";
      ui.question.focus();
      saveSettings();
    });
  });

  [ui.question, ui.customModel, ui.baseUrl, ui.temperature].forEach((el) => {
    el.addEventListener("input", saveSettings);
  });
  [ui.lang, ui.memoryMode].forEach((el) => {
    el.addEventListener("change", saveSettings);
  });

  ui.downloadJsonBtn.addEventListener("click", () => {
    if (!latestResult) return;
    const name = `${safeFileStem(latestResult.question)}.json`;
    downloadText(name, JSON.stringify(latestResult, null, 2), "application/json");
  });

  ui.downloadMdBtn.addEventListener("click", () => {
    if (!latestResult || !latestMarkdown) return;
    const name = `${safeFileStem(latestResult.question)}.md`;
    downloadText(name, latestMarkdown, "text/markdown");
  });

  document.addEventListener("keydown", handleKeyboardShortcut);
}

loadPersistedSettings();
bindEvents();
clearResult();
setStatus(t("status_ready"));
updateButtonStates();
