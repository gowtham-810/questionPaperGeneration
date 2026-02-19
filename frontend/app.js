/* ═══════════════════════════════════════════════════════
   QGen AI - Frontend Application Logic
   ═══════════════════════════════════════════════════════ */

const API_BASE = "http://localhost:8000";
let chatHistory = "";
let generatedPaper = null;

// ─── Initialization ─────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    setupUpload();
    setupTabs();
    setupMarksCalculation();
    checkServerStatus();
    setInterval(checkServerStatus, 15000);
});

// ─── Server Status ──────────────────────────────────
async function checkServerStatus() {
    const dot = document.getElementById("statusDot");
    const text = document.getElementById("statusText");
    try {
        const res = await fetch(`${API_BASE}/stats`);
        const data = await res.json();
        dot.classList.add("online");
        text.textContent = "Connected";
        document.getElementById("docCount").textContent = data.total_documents || 0;
    } catch {
        dot.classList.remove("online");
        text.textContent = "Offline";
    }
}

// ─── Tab Switching ──────────────────────────────────
function setupTabs() {
    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
            document.querySelectorAll(".tab-content").forEach(t => t.classList.remove("active"));
            btn.classList.add("active");
            document.getElementById(btn.dataset.tab + "Tab").classList.add("active");
        });
    });
}

// ─── Marks Calculation ──────────────────────────────
function setupMarksCalculation() {
    ["numMcq", "numShort", "numLong"].forEach(id => {
        document.getElementById(id).addEventListener("input", updateTotalMarks);
    });
    updateTotalMarks();
}

function updateTotalMarks() {
    const mcq = parseInt(document.getElementById("numMcq").value) || 0;
    const short = parseInt(document.getElementById("numShort").value) || 0;
    const long = parseInt(document.getElementById("numLong").value) || 0;
    const total = mcq * 1 + short * 2 + long * 10;
    document.getElementById("totalMarksDisplay").textContent = total;
}

// ─── File Upload ────────────────────────────────────
function setupUpload() {
    const zone = document.getElementById("uploadZone");
    const input = document.getElementById("pdfInput");

    zone.addEventListener("click", () => input.click());
    zone.addEventListener("dragover", e => { e.preventDefault(); zone.classList.add("drag-over"); });
    zone.addEventListener("dragleave", () => zone.classList.remove("drag-over"));
    zone.addEventListener("drop", e => {
        e.preventDefault();
        zone.classList.remove("drag-over");
        if (e.dataTransfer.files[0]) uploadFile(e.dataTransfer.files[0]);
    });
    input.addEventListener("change", () => { if (input.files[0]) uploadFile(input.files[0]); });
}

async function uploadFile(file) {
    if (!file.name.toLowerCase().endsWith(".pdf")) {
        showToast("Please upload a PDF file", "error");
        return;
    }

    const zone = document.getElementById("uploadZone");
    const progress = document.getElementById("uploadProgress");
    const success = document.getElementById("uploadSuccess");

    zone.style.display = "none";
    progress.style.display = "block";
    success.style.display = "none";

    const fill = document.getElementById("progressFill");
    const text = document.getElementById("progressText");

    // Animate progress
    fill.style.width = "20%";
    text.textContent = "Reading PDF...";

    const formData = new FormData();
    formData.append("file", file);

    try {
        fill.style.width = "50%";
        text.textContent = "Processing & embedding...";

        const res = await fetch(`${API_BASE}/upload`, { method: "POST", body: formData });
        const data = await res.json();

        fill.style.width = "100%";
        text.textContent = "Complete!";

        setTimeout(() => {
            progress.style.display = "none";
            success.style.display = "flex";
            document.getElementById("uploadFileName").textContent =
                `${file.name} (${data.chunks_created} chunks)`;
            checkServerStatus();
        }, 500);
    } catch (err) {
        progress.style.display = "none";
        zone.style.display = "block";
        showToast("Upload failed. Is the server running?", "error");
    }
}

// ─── Generate Paper ─────────────────────────────────
async function generatePaper() {
    const btn = document.getElementById("generateBtn");

    // Get bloom's levels
    const blooms = Array.from(document.querySelectorAll(".bloom-check input:checked"))
        .map(cb => cb.value).join(", ");

    if (!blooms) { showToast("Select at least one Bloom's taxonomy level", "error"); return; }

    const mcq = parseInt(document.getElementById("numMcq").value) || 0;
    const short = parseInt(document.getElementById("numShort").value) || 0;
    const long = parseInt(document.getElementById("numLong").value) || 0;
    const totalMarks = mcq * 1 + short * 2 + long * 10;

    const payload = {
        university_name: document.getElementById("universityName").value,
        department: document.getElementById("department").value,
        subject: document.getElementById("subject").value,
        semester: document.getElementById("semester").value,
        exam_type: document.getElementById("examType").value,
        duration: document.getElementById("duration").value,
        difficulty: document.getElementById("difficulty").value,
        topic_focus: document.getElementById("topicFocus").value || null,
        num_mcq: mcq,
        num_short: short,
        num_long: long,
        total_marks: totalMarks,
        blooms_levels: blooms,
    };

    showLoading("Generating Question Paper...", "Llama-3 is analyzing syllabus and crafting questions with RAG context");
    btn.disabled = true;

    try {
        const res = await fetch(`${API_BASE}/generate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await res.json();
        hideLoading();
        btn.disabled = false;

        if (data.status === "success" && data.question_paper) {
            generatedPaper = data.question_paper;
            renderPaper(data.question_paper);
        } else if (data.status === "partial_success") {
            showToast("Paper generated with formatting issues. Check raw output.", "warning");
            document.getElementById("outputContent").innerHTML =
                `<pre style="white-space:pre-wrap;font-size:13px;color:var(--text-secondary);padding:20px;">${escapeHtml(data.raw_response || data.error)}</pre>`;
        } else {
            showToast(data.error || data.detail || "Generation failed", "error");
        }
    } catch (err) {
        hideLoading();
        btn.disabled = false;
        showToast("Server error. Is the backend running?", "error");
    }
}

// ─── Render Paper ───────────────────────────────────
function renderPaper(paper) {
    const h = paper.paper_header || {};
    let html = `<div class="paper-render" id="paperRender">`;

    // Header
    html += `<div class="paper-university">${h.university || ""}</div>`;
    html += `<div class="paper-dept">${h.department || ""}</div>`;
    html += `<div class="paper-exam-type">${h.exam_type || "Examination"}</div>`;
    html += `<div class="paper-meta">
        <span><strong>Subject:</strong> ${h.subject || ""}</span>
        <span><strong>Semester:</strong> ${h.semester || ""}</span>
        <span><strong>Duration:</strong> ${h.duration || ""}</span>
        <span><strong>Max Marks:</strong> ${h.total_marks || ""}</span>
    </div>`;

    // Sections
    if (paper.sections) {
        paper.sections.forEach(section => {
            html += `<div class="paper-section">`;
            html += `<div class="paper-section-title">${section.section_name}</div>`;
            if (section.instructions) {
                html += `<div class="paper-instructions">${section.instructions}</div>`;
            }

            section.questions.forEach(q => {
                const bloomClass = q.blooms_level || "Remember";
                html += `<div class="paper-question">`;
                html += `<span class="q-number">${q.q_no}.</span> ${q.question}`;
                html += `<span class="bloom-tag ${bloomClass}">${bloomClass}</span>`;

                if (q.options) {
                    html += `<div class="paper-options">`;
                    Object.entries(q.options).forEach(([key, val]) => {
                        const isCorrect = q.correct_answer === key;
                        html += `<div>${isCorrect ? "✅" : "⬜"} <strong>${key}.</strong> ${val}</div>`;
                    });
                    html += `</div>`;
                }

                if (q.expected_answer) {
                    html += `<div class="answer-key">💡 Expected: ${q.expected_answer}</div>`;
                }
                html += `</div>`;
            });
            html += `</div>`;
        });
    }

    html += `</div>`;
    document.getElementById("outputContent").innerHTML = html;
}

// ─── Chat ───────────────────────────────────────────
async function sendChat() {
    const input = document.getElementById("chatInput");
    const msg = input.value.trim();
    if (!msg) return;
    input.value = "";

    appendChatMessage(msg, "user");

    // Show typing indicator
    const typingId = "typing-" + Date.now();
    appendTypingIndicator(typingId);

    try {
        const res = await fetch(`${API_BASE}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: msg, chat_history: chatHistory }),
        });
        const data = await res.json();
        removeTypingIndicator(typingId);

        if (data.status === "success") {
            appendChatMessage(data.response, "bot");
            chatHistory += `\nUser: ${msg}\nAssistant: ${data.response}`;
        } else {
            appendChatMessage("Sorry, an error occurred: " + (data.error || "Unknown error"), "bot");
        }
    } catch {
        removeTypingIndicator(typingId);
        appendChatMessage("Cannot connect to server. Please check if the backend is running.", "bot");
    }
}

function appendChatMessage(text, sender) {
    const container = document.getElementById("chatMessages");
    const icon = sender === "bot" ? "fa-robot" : "fa-user";
    const cls = sender === "bot" ? "bot-message" : "user-message";

    const div = document.createElement("div");
    div.className = `chat-message ${cls}`;
    div.innerHTML = `
        <div class="message-avatar"><i class="fas ${icon}"></i></div>
        <div class="message-bubble">${formatChatText(text)}</div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function appendTypingIndicator(id) {
    const container = document.getElementById("chatMessages");
    const div = document.createElement("div");
    div.className = "chat-message bot-message";
    div.id = id;
    div.innerHTML = `
        <div class="message-avatar"><i class="fas fa-robot"></i></div>
        <div class="message-bubble"><em style="color:var(--text-muted)">Thinking...</em></div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function removeTypingIndicator(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function formatChatText(text) {
    return text
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/\*(.*?)\*/g, "<em>$1</em>")
        .replace(/\n- /g, "\n• ")
        .replace(/\n/g, "<br>");
}

// ─── Utilities ──────────────────────────────────────
function showLoading(title, text) {
    document.getElementById("loadingTitle").textContent = title;
    document.getElementById("loadingText").textContent = text;
    document.getElementById("loadingOverlay").style.display = "flex";
}

function hideLoading() {
    document.getElementById("loadingOverlay").style.display = "none";
}

function showToast(msg, type = "info") {
    const toast = document.createElement("div");
    toast.style.cssText = `
        position:fixed; bottom:24px; right:24px; z-index:9999;
        padding:14px 22px; border-radius:12px; font-size:14px; font-family:Inter,sans-serif;
        color:white; animation:fadeIn .3s ease; max-width:400px;
        box-shadow:0 8px 30px rgba(0,0,0,0.3);
        background:${type === "error" ? "#ef4444" : type === "warning" ? "#f59e0b" : "#10b981"};
    `;
    toast.textContent = msg;
    document.body.appendChild(toast);
    setTimeout(() => { toast.style.opacity = "0"; setTimeout(() => toast.remove(), 300); }, 4000);
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function printPaper() {
    if (!generatedPaper) { showToast("Generate a paper first", "error"); return; }
    window.print();
}

function downloadPaper() {
    if (!generatedPaper) { showToast("Generate a paper first", "error"); return; }
    const blob = new Blob([JSON.stringify(generatedPaper, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `question_paper_${Date.now()}.json`;
    a.click();
}
