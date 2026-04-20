const form = document.getElementById("resumeForm");
const jobRoleSelect = document.getElementById("job_role");
const submitButton = document.getElementById("submitButton");
const statusMessage = document.getElementById("statusMessage");
const resultCard = document.getElementById("resultCard");
const scoreBadge = document.getElementById("scoreBadge");
const gaugeProgress = document.getElementById("gaugeProgress");
const gaugeGlow = document.getElementById("gaugeGlow");
const gaugeNeedle = document.getElementById("gaugeNeedle");

const resultRole = document.getElementById("resultRole");
const resultScore = document.getElementById("resultScore");
const resultMatch = document.getElementById("resultMatch");
const resultMatchedCount = document.getElementById("resultMatchedCount");
const resultSkillsCount = document.getElementById("resultSkillsCount");
const resultMissingCount = document.getElementById("resultMissingCount");
const matchedSkillsList = document.getElementById("matchedSkillsList");
const skillsList = document.getElementById("skillsList");
const missingSkillsList = document.getElementById("missingSkillsList");
const requiredSkillsList = document.getElementById("requiredSkillsList");
const suggestionsList = document.getElementById("suggestionsList");

let gaugeAnimationFrame = null;

function createChip(label, className = "") {
    const chip = document.createElement("span");
    chip.className = `chip ${className}`.trim();
    chip.textContent = label;
    return chip;
}

function renderList(container, items, emptyLabel, className = "") {
    container.innerHTML = "";

    if (!items.length) {
        container.appendChild(createChip(emptyLabel, className));
        return;
    }

    items.forEach((item) => {
        container.appendChild(createChip(item, className));
    });
}

function renderSuggestions(items) {
    suggestionsList.innerHTML = "";

    if (!items.length) {
        const listItem = document.createElement("li");
        listItem.textContent = "No suggestions available.";
        suggestionsList.appendChild(listItem);
        return;
    }

    items.forEach((item) => {
        const listItem = document.createElement("li");
        listItem.textContent = item;
        suggestionsList.appendChild(listItem);
    });
}

function updateScoreBadge(score) {
    scoreBadge.classList.remove("score-low", "score-medium", "score-high");

    if (score >= 8) {
        scoreBadge.classList.add("score-high");
        return;
    }

    if (score >= 5) {
        scoreBadge.classList.add("score-medium");
        return;
    }

    scoreBadge.classList.add("score-low");
}

function getGaugeColor(value) {
    if (value < 40) {
        return "#f43f5e";
    }

    if (value < 70) {
        return "#fbbf24";
    }

    return "#22c55e";
}

function animateGauge(targetValue) {
    const clampedValue = Math.max(0, Math.min(100, Number(targetValue) || 0));
    const targetAngle = -90 + (clampedValue / 100) * 180;
    const gaugeColor = getGaugeColor(clampedValue);
    const duration = 1200;

    if (gaugeAnimationFrame) {
        cancelAnimationFrame(gaugeAnimationFrame);
    }

    gaugeProgress.style.stroke = gaugeColor;
    gaugeGlow.style.stroke = gaugeColor;

    const start = performance.now();

    function step(timestamp) {
        const elapsed = timestamp - start;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const currentValue = clampedValue * eased;
        const currentAngle = -90 + (currentValue / 100) * 180;

        gaugeProgress.style.strokeDashoffset = `${100 - currentValue}`;
        gaugeGlow.style.strokeDashoffset = `${100 - currentValue}`;
        gaugeNeedle.style.transform = `rotate(${currentAngle}deg)`;
        resultMatch.textContent = `${Math.round(currentValue)}%`;
        resultMatch.style.color = gaugeColor;

        if (progress < 1) {
            gaugeAnimationFrame = requestAnimationFrame(step);
            return;
        }

        gaugeProgress.style.strokeDashoffset = `${100 - clampedValue}`;
        gaugeGlow.style.strokeDashoffset = `${100 - clampedValue}`;
        gaugeNeedle.style.transform = `rotate(${targetAngle}deg)`;
        resultMatch.textContent = `${Math.round(clampedValue)}%`;
        resultMatch.style.color = gaugeColor;
    }

    gaugeProgress.style.strokeDashoffset = "100";
    gaugeGlow.style.strokeDashoffset = "100";
    gaugeNeedle.style.transform = "rotate(-90deg)";
    resultMatch.textContent = "0%";

    gaugeAnimationFrame = requestAnimationFrame(step);
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const formData = new FormData(form);
    formData.set("job_role", jobRoleSelect.value);

    submitButton.disabled = true;
    submitButton.textContent = "Analyzing...";
    statusMessage.className = "status-message";
    statusMessage.textContent = "Uploading resume and running analysis...";
    resultCard.classList.add("hidden");

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            body: formData,
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong while analyzing the resume.");
        }

        resultRole.textContent = data.job_role || "Selected Role";
        resultScore.textContent = `${data.score}/10`;
        resultMatchedCount.textContent = (data.matched_skills || []).length;
        resultSkillsCount.textContent = data.skills.length;
        resultMissingCount.textContent = data.missing_skills.length;

        updateScoreBadge(Number(data.score) || 0);
        animateGauge(data.match_percentage);
        renderList(matchedSkillsList, data.matched_skills || [], "No matched skills yet", "match");
        renderList(skillsList, data.skills, "No skills found", "skill");
        renderList(missingSkillsList, data.missing_skills, "No missing skills", "missing");
        renderList(requiredSkillsList, data.required_skills || [], "No required skills found", "required");
        renderSuggestions(data.suggestions || []);

        resultCard.classList.remove("hidden");
        statusMessage.textContent = "Analysis completed successfully.";
    } catch (error) {
        statusMessage.className = "status-message error";
        statusMessage.textContent = error.message;
    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "Analyze Resume";
    }
});
