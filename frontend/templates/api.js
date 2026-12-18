const API_CONFIG = {
    BASE_URL: "http://127.0.0.1:8000/api",
};

async function checkServiceHealth(url, badgeElementId, label) {
    const el = document.getElementById(badgeElementId);
    if (!el) return;
    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        el.textContent = `${label}: ${data.status || "ok"}`;
        el.className = "badge bg-success";
    } catch (error) {
        el.textContent = `${label}: offline`;
        el.className = "badge bg-danger";
    }
}

document.addEventListener("DOMContentLoaded", () => {
    checkServiceHealth(`${API_CONFIG.BASE_URL}/health/`, "django-status", "Django API");
    checkServiceHealth(
        `${API_CONFIG.BASE_URL}/analytics/health/`,
        "analytics-status",
        "Moduł Analytics (Django)"
    );
});
