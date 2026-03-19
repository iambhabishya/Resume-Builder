// ==================== DELETE RESUME ====================
async function deleteResume(resumeId) {
    if (!confirm("Are you sure you want to delete this resume?")) return;

    try {
        const response = await fetch(`/api/resume/${resumeId}`, {
            method: "DELETE",
        });

        const data = await response.json();

        if (data.success) {
            // Remove card from DOM
            const card = document.querySelector(`.resume-card[data-id="${resumeId}"]`);
            if (card) {
                card.style.animation = "fadeOut 0.3s ease";
                setTimeout(() => {
                    card.remove();
                    // Check if no resumes left
                    const grid = document.querySelector(".resume-grid");
                    if (grid && grid.children.length === 0) {
                        location.reload();
                    }
                }, 300);
            }
        } else {
            alert("Error: " + data.error);
        }
    } catch (error) {
        alert("Failed to delete resume.");
        console.error(error);
    }
}

// Fade out animation
const style = document.createElement("style");
style.textContent = `
    @keyframes fadeOut {
        to { opacity: 0; transform: translateY(-10px); }
    }
`;
document.head.appendChild(style);