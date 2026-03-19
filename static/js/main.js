// ==================== FORM SUBMISSION ====================
const resumeForm = document.getElementById("resumeForm");
if (resumeForm) {
    resumeForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const generateBtn = document.getElementById("generateBtn");
        const loading = document.getElementById("loading");
        const preview = document.getElementById("resumePreview");

        // Get selected template
        const template = document.querySelector('input[name="template"]:checked')?.value || "modern";

        // Get form data
        const formData = {
            full_name: document.getElementById("full_name").value,
            email: document.getElementById("email").value,
            phone: document.getElementById("phone")?.value || "",
            location: document.getElementById("location")?.value || "",
            linkedin: document.getElementById("linkedin")?.value || "",
            website: document.getElementById("website")?.value || "",
            job_title: document.getElementById("job_title").value,
            experience: document.getElementById("experience")?.value || "",
            education: document.getElementById("education")?.value || "",
            skills: document.getElementById("skills")?.value || "",
            projects: document.getElementById("projects")?.value || "",
            certifications: document.getElementById("certifications")?.value || "",
            languages: document.getElementById("languages")?.value || "",
            template: template,
        };

        // Show loading
        generateBtn.classList.add("hidden");
        loading.classList.remove("hidden");
        preview.classList.add("hidden");

        try {
            const response = await fetch("/api/generate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(formData),
            });

            const data = await response.json();

            if (data.success) {
                currentResumeData = data.resume;
                currentTemplate = template;
                displayResume(data.resume, template);
                preview.classList.remove("hidden");
                preview.scrollIntoView({ behavior: "smooth" });
            } else {
                alert("Error: " + data.error);
            }
        } catch (error) {
            alert("Failed to generate resume. Please try again.");
            console.error(error);
        } finally {
            generateBtn.classList.remove("hidden");
            loading.classList.add("hidden");
        }
    });
}

// ==================== DISPLAY RESUME ====================
function displayResume(resume, template = "modern") {
    const container = document.getElementById("resumeContent");

    // Set template class
    container.className = `resume-paper template-${template}`;

    // Build skills tags
    const skillsArray = (resume.skills || "")
        .split(",")
        .map((s) => s.trim())
        .filter((s) => s);

    const skillTags = skillsArray
        .map((skill) => `<span class="skill-tag">${skill}</span>`)
        .join("");

    container.innerHTML = `
        <!-- Header -->
        <div class="resume-header">
            <h1 class="resume-name">${resume.full_name}</h1>
            <p class="resume-title">${resume.job_title}</p>
            <div class="resume-contact">
                ${resume.email ? `<span>📧 ${resume.email}</span>` : ""}
                ${resume.phone ? `<span>📱 ${resume.phone}</span>` : ""}
                ${resume.location ? `<span>📍 ${resume.location}</span>` : ""}
                ${resume.linkedin ? `<span>🔗 ${resume.linkedin}</span>` : ""}
                ${resume.website ? `<span>🌐 ${resume.website}</span>` : ""}
            </div>
        </div>

        <!-- Summary -->
        ${resume.summary ? `
        <div class="resume-section">
            <h2 class="resume-section-title">Professional Summary</h2>
            <p class="resume-section-content">${resume.summary}</p>
        </div>` : ""}

        <!-- Experience -->
        ${resume.experience ? `
        <div class="resume-section">
            <h2 class="resume-section-title">Work Experience</h2>
            <div class="resume-section-content">${resume.experience}</div>
        </div>` : ""}

        <!-- Education -->
        ${resume.education ? `
        <div class="resume-section">
            <h2 class="resume-section-title">Education</h2>
            <div class="resume-section-content">${resume.education}</div>
        </div>` : ""}

        <!-- Skills -->
        ${skillTags ? `
        <div class="resume-section">
            <h2 class="resume-section-title">Skills</h2>
            <div class="skills-list">${skillTags}</div>
        </div>` : ""}

        <!-- Projects -->
        ${resume.projects ? `
        <div class="resume-section">
            <h2 class="resume-section-title">Projects</h2>
            <div class="resume-section-content">${resume.projects}</div>
        </div>` : ""}

        <!-- Certifications -->
        ${resume.certifications ? `
        <div class="resume-section">
            <h2 class="resume-section-title">Certifications</h2>
            <div class="resume-section-content">${resume.certifications}</div>
        </div>` : ""}

        <!-- Languages -->
        ${resume.languages ? `
        <div class="resume-section">
            <h2 class="resume-section-title">Languages</h2>
            <div class="resume-section-content">${resume.languages}</div>
        </div>` : ""}
    `;
}

// ==================== SWITCH TEMPLATE ====================
function switchTemplate(template) {
    if (!currentResumeData) return;

    currentTemplate = template;

    // Update active button
    document.querySelectorAll(".tmpl-btn").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.template === template);
    });

    displayResume(currentResumeData, template);
}

// ==================== SAVE RESUME ====================
async function saveResume() {
    if (!currentResumeData) return;

    const resumeIdEl = document.getElementById("resume_id");
    const resumeId = resumeIdEl ? resumeIdEl.value : null;

    const saveData = {
        ...currentResumeData,
        resume_id: resumeId,
        title: document.getElementById("title")?.value || "Untitled Resume",
        template: currentTemplate,
        original_summary: document.getElementById("experience")?.value || "",
        original_experience: document.getElementById("experience")?.value || "",
        original_skills: document.getElementById("skills")?.value || "",
        original_projects: document.getElementById("projects")?.value || "",
    };

    try {
        const response = await fetch("/api/resume/save", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(saveData),
        });

        const data = await response.json();

        if (data.success) {
            alert("✅ Resume saved successfully!");

            // Update resume_id for future saves
            if (!resumeIdEl && data.resume_id) {
                const input = document.createElement("input");
                input.type = "hidden";
                input.id = "resume_id";
                input.value = data.resume_id;
                document.getElementById("resumeForm").appendChild(input);
            }
        } else {
            alert("❌ Error: " + data.error);
        }
    } catch (error) {
        alert("Failed to save resume.");
        console.error(error);
    }
}

// ==================== DOWNLOAD PDF ====================
function downloadPDF() {
    const element = document.getElementById("resumeContent");
    const nameEl = document.getElementById("full_name");
    const name = nameEl ? nameEl.value : "resume";

    const options = {
        margin: 0.5,
        filename: `${name.replace(/\s+/g, "_")}_Resume.pdf`,
        image: { type: "jpeg", quality: 0.98 },
        html2canvas: { scale: 2, useCORS: true },
        jsPDF: { unit: "in", format: "letter", orientation: "portrait" },
    };

    html2pdf().set(options).from(element).save();
}

// ==================== EDIT RESUME ====================
function editResume() {
    const builder = document.querySelector(".builder-page");
    if (builder) {
        builder.scrollIntoView({ behavior: "smooth" });
    }
}

// ==================== GET AI TIPS ====================
async function getResumeTips() {
    const jobTitle = document.getElementById("job_title")?.value;
    const experience = document.getElementById("experience")?.value;

    if (!jobTitle) {
        alert("Please enter a job title first.");
        return;
    }

    const modal = document.getElementById("tipsModal");
    const content = document.getElementById("tipsContent");

    content.innerHTML = '<div class="loading"><div class="spinner"></div><p>Getting AI tips...</p></div>';
    modal.classList.remove("hidden");

    try {
        const response = await fetch("/api/tips", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ job_title: jobTitle, experience: experience }),
        });

        const data = await response.json();

        if (data.success) {
            content.innerHTML = data.tips;
        } else {
            content.innerHTML = "Failed to get tips. Please try again.";
        }
    } catch (error) {
        content.innerHTML = "Error getting tips.";
        console.error(error);
    }
}

function closeTipsModal() {
    document.getElementById("tipsModal").classList.add("hidden");
}

// ==================== NAV TOGGLE ====================
function toggleNav() {
    const links = document.querySelector(".nav-links");
    links.style.display = links.style.display === "flex" ? "none" : "flex";
}

// ==================== SMOOTH SCROLL ====================
document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute("href"));
        if (target) target.scrollIntoView({ behavior: "smooth" });
    });
});