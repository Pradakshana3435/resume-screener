const API_URL = "/upload-resume";

const stepUpload = document.getElementById("step-upload");
const splitView = document.getElementById("split-view");
const stepOptions = document.getElementById("step-options");
const loadingDiv = document.getElementById("loading");
const errorDiv = document.getElementById("error-message");
const resultsWrapper = document.getElementById("results-wrapper");
const resultsDiv = document.getElementById("results");

const fileInput = document.getElementById("resume-file");
const fileLabel = document.getElementById("file-label");
const jdSection = document.getElementById("jd-section");
const jobDescriptionInput = document.getElementById("job-description");

const continueBtn = document.getElementById("continue-btn");
const analyzeBtn = document.getElementById("analyze-btn");

const pdfPreview = document.getElementById("pdf-preview");
const textPreview = document.getElementById("text-preview");
const previewPlaceholder = document.getElementById("preview-placeholder");
const previewFilename = document.getElementById("preview-filename");

const pdfPreview1 = document.getElementById("pdf-preview-1");
const textPreview1 = document.getElementById("text-preview-1");
const previewPlaceholder1 = document.getElementById("preview-placeholder-1");
const previewFilename1 = document.getElementById("preview-filename-1");

let selectedFile = null;

function showStep(step) {
    stepUpload.style.display = step === "upload" ? "block" : "none";
    splitView.style.display = step === "options" ? "grid" : "none";
    resultsWrapper.style.display = step === "results" ? "block" : "none";
}

history.replaceState({ step: "upload" }, "");

window.addEventListener("popstate", function (event) {
    const step = event.state ? event.state.step : "upload";
    showStep(step);
});

fileInput.addEventListener("change", function () {
    if (fileInput.files.length > 0) {
        fileLabel.querySelector(".upload-title").textContent = fileInput.files[0].name;
        fileLabel.querySelector(".upload-subtext").textContent = "Click to change file";
    }
});

fileInput.addEventListener("change", function () {
    if (fileInput.files.length === 0) return;

    const file = fileInput.files[0];
    previewFilename1.textContent = file.name;

    if (file.name.toLowerCase().endsWith(".pdf")) {
        const fileURL = URL.createObjectURL(file);
        pdfPreview1.src = fileURL;
        pdfPreview1.style.display = "block";
        textPreview1.style.display = "none";
        previewPlaceholder1.style.display = "none";
    } else {
        pdfPreview1.style.display = "none";
        textPreview1.style.display = "none";
        previewPlaceholder1.style.display = "flex";
        previewPlaceholder1.querySelector("p").textContent = "DOCX preview will appear after you continue.";
    }
});

continueBtn.addEventListener("click", function () {
    if (!fileInput.files[0]) {
        showError("Please select a resume file.");
        return;
    }
    errorDiv.style.display = "none";
    selectedFile = fileInput.files[0];
    previewFilename.textContent = selectedFile.name;

    if (selectedFile.name.toLowerCase().endsWith(".pdf")) {
        const fileURL = URL.createObjectURL(selectedFile);
        pdfPreview.src = fileURL;
        pdfPreview.style.display = "block";
        textPreview.style.display = "none";
        previewPlaceholder.style.display = "none";
    } else {
        pdfPreview.style.display = "none";
        textPreview.style.display = "none";
        previewPlaceholder.style.display = "flex";
    }

    showStep("options");
    history.pushState({ step: "options" }, "");
});

function updateJdVisibility() {
    const needsJd = Array.from(document.querySelectorAll(".needs-jd")).some(cb => cb.checked);
    jdSection.style.display = needsJd ? "block" : "none";
}

document.querySelectorAll(".needs-jd").forEach(cb => {
    cb.addEventListener("change", updateJdVisibility);
});

analyzeBtn.addEventListener("click", async function () {
    const checkedOptions = Array.from(document.querySelectorAll('input[name="check-option"]:checked')).map(i => i.value);

    if (checkedOptions.length === 0) {
        showError("Please select at least one check to run.");
        return;
    }

    const needsJd = checkedOptions.some(v => ["match", "skills", "questions", "coverage"].includes(v));
    if (needsJd && !jobDescriptionInput.value.trim()) {
        showError("Please paste a job description for the selected checks.");
        return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("job_description", jobDescriptionInput.value || "");

    errorDiv.style.display = "none";
    loadingDiv.style.display = "block";
    analyzeBtn.disabled = true;

    try {
        const response = await fetch(API_URL, { method: "POST", body: formData });
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || "Something went wrong. Please try again.");
        }
        const data = await response.json();

        if (!selectedFile.name.toLowerCase().endsWith(".pdf")) {
            previewPlaceholder.style.display = "none";
            textPreview.textContent = data.extracted_text;
            textPreview.style.display = "block";
        }

        renderResults(data, checkedOptions);
        showStep("results");
        history.pushState({ step: "results" }, "");
    } catch (error) {
        showError(error.message);
    } finally {
        loadingDiv.style.display = "none";
        analyzeBtn.disabled = false;
    }
});

function showError(message) {
    errorDiv.textContent = message;
    errorDiv.style.display = "block";
}

function renderResults(data, checkedOptions) {
    const ats = data.ats_evaluation;
    const match = data.match_evaluation;
    const skills = data.skills_and_questions;
    const courses = data.course_recommendations;
    let html = "";

    if (checkedOptions.includes("ats")) {
        const cls = ats.ats_score >= 80 ? "good" : ats.ats_score >= 50 ? "warn" : "bad";
        const color = cls === "good" ? "#1FAE7A" : cls === "warn" ? "#E0A800" : "#E0453C";
        html += `<div class="result-card"><h2>ATS friendliness</h2>
            <div class="score-row">
                <div class="gauge" style="background: conic-gradient(${color} ${ats.ats_score * 3.6}deg, #EEF1F4 0deg)"><span class="gauge-value">${ats.ats_score}</span></div>
                <div class="score-text"><span class="score-number ${cls}">${ats.ats_score} / 100</span><span class="score-label">ATS score</span></div>
            </div>
            <ul class="tip-list">${ats.tips.length > 0 ? ats.tips.map(t => `<li>${t}</li>`).join("") : "<li>No issues found - your resume looks ATS-friendly.</li>"}</ul>
        </div>`;
    }

    if (checkedOptions.includes("skills")) {
        html += `<div class="result-card"><h2>Missing skills</h2>
            ${skills.missing_skills.length > 0 ? skills.missing_skills.map(s => `<div class="skill-block"><span class="skill-tag">${s}</span>${renderCourseLinks(courses[s])}</div>`).join("") : "<p>No major skill gaps found.</p>"}
        </div>`;
    }

    if (checkedOptions.includes("questions")) {
        html += `<div class="result-card"><h2>Possible interview questions</h2>
            <ul class="question-list">${skills.interview_questions.map(q => `<li>${q}</li>`).join("")}</ul>
        </div>`;
    }

    if (checkedOptions.includes("match") || checkedOptions.includes("coverage")) {
        let matchHtml = "";
        let coverageHtml = "";

        if (checkedOptions.includes("match")) {
            const cls = match.match_score >= 70 ? "good" : match.match_score >= 40 ? "warn" : "bad";
            const color = cls === "good" ? "#1FAE7A" : cls === "warn" ? "#E0A800" : "#E0453C";
            matchHtml = `
                <div class="score-row">
                    <div class="gauge" style="background: conic-gradient(${color} ${match.match_score * 3.6}deg, #EEF1F4 0deg)"><span class="gauge-value">${match.match_score}%</span></div>
                    <div class="score-text"><span class="score-number ${cls}">${match.match_score}%</span><span class="score-label">semantic similarity</span></div>
                </div>
            `;
        }

        if (checkedOptions.includes("coverage")) {
            const coverage = skills.keyword_coverage || [];
            const foundCount = coverage.filter(k => k.found).length;
            const pct = coverage.length > 0 ? Math.round((foundCount / coverage.length) * 100) : 0;
            coverageHtml = `
                <div class="coverage-pct">${pct}% keyword coverage</div>
                <ul class="keyword-list">
                    ${coverage.map(k => `
                        <li class="${k.found ? 'kw-found' : 'kw-missing'}">
                            ${k.found ? '✓' : '✗'} ${k.skill}
                        </li>
                    `).join("")}
                </ul>
            `;
        }

        html += `<div class="result-card"><h2>Job description match</h2>${matchHtml}${coverageHtml}</div>`;
    }

    resultsDiv.innerHTML = html;
}

function renderCourseLinks(courseList) {
    if (!courseList || courseList.length === 0) return "";
    return courseList.map(c => `<a class="course-link" href="${c.url}" target="_blank">${c.name}</a>`).join("");
}