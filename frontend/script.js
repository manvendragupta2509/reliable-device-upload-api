
const $ = (id) => document.getElementById(id);

let uploadCount = 0;
let requestCount = 0;
let duplicateCount = 0;
let lastUpload = null;
let uploading = false;

// Light and dark mode

if (localStorage.getItem("theme") === "dark") {
    document.body.classList.add("dark-mode");
    $("theme-toggle").textContent = "◐ Light";
}

$("theme-toggle").addEventListener("click", () => {
    const dark = document.body.classList.toggle("dark-mode");

    localStorage.setItem("theme", dark ? "dark" : "light");

    $("theme-toggle").textContent = dark
        ? "◐ Light"
        : "◐ Dark";
});

// Helper for displaying messages

function showMessage(id, message, type = "") {
    const element = $(id);

    element.textContent = message;
    element.className = type;
}

// Send HTTP requests to FastAPI

async function apiRequest(path, options = {}) {
    const response = await fetch(path, options);

    let data;

    try {
        data = await response.json();
    } catch {
        data = { detail: "Invalid server response" };
    }

    return { response, data };
}

function errorMessage(data) {
    return typeof data.detail === "string"
        ? data.detail
        : "Request rejected. Check your input.";
}

// Device authentication headers

function getHeaders() {
    return {
        "Content-Type": "application/json",
        "x-device-id": $("auth-device-id").value.trim(),
        "x-api-key": $("api-key").value
    };
}

// Check whether FastAPI is running

async function checkHealth() {
    try {
        const { response, data } = await apiRequest("/health");

        if (response.ok && data.status === "healthy") {
            showMessage("api-status", "● API Online", "success");
            showMessage("health-status", "API Healthy", "success");
        } else {
            throw new Error("Health check failed");
        }

    } catch {
        showMessage("api-status", "● API Offline", "error");
        showMessage("health-status", "Disconnected", "error");
    }
}

// Register a new device

$("register-form").addEventListener("submit", async (event) => {
    event.preventDefault();

    const button = event.target.querySelector("button");
    button.disabled = true;

    const device = {
        device_id: $("device-id").value.trim(),
        owner_id: $("owner-id").value.trim()
    };

    try {
        const { response, data } = await apiRequest(
            "/devices/register",
            {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(device)
            }
        );

        if (!response.ok) {
            showMessage("register-result", errorMessage(data), "error");
            return;
        }

        $("auth-device-id").value = device.device_id;
        $("api-key").value = data.api_key || "";

        clearBookmarks();

        lastUpload = null;
        $("retry-btn").disabled = true;

        showMessage(
            "register-result",
            "Device registered successfully. API key added to the simulator. Save your key securely.",
            "success"
        );

        const copyButton = document.createElement("button");
        copyButton.type = "button";
        copyButton.textContent = "Copy API Key";

        copyButton.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(data.api_key);
                copyButton.textContent = "Copied";
            } catch {
                copyButton.textContent = "Copy failed";
            }
        });

        $("register-result").append(" ", copyButton);

    } catch {
        showMessage("register-result", "Could not connect to the API.", "error");
    } finally {
        button.disabled = false;
    }
});

// Authenticate an existing device

$("authenticate-btn").addEventListener("click", async () => {
    try {
        const { response, data } = await apiRequest(
            "/devices/me",
            { headers: getHeaders() }
        );

        if (response.ok) {
            showMessage("auth-result", "Device authenticated successfully.", "success");
        } else {
            clearBookmarks();
            showMessage("auth-result", errorMessage(data), "error");
        }

    } catch {
        showMessage("auth-result", "Connection failed.", "error");
    }
});

// Update session statistics

function updateStats() {
    $("upload-count").textContent = uploadCount;
    $("request-count").textContent = requestCount;
    $("duplicate-count").textContent = duplicateCount;
}

// Add a request to the event log

function addActivity(device, eventId, result, type) {
    const table = $("activity-table");

    if (table.firstElementChild?.firstElementChild?.colSpan === 4) {
        table.replaceChildren();
    }

    const row = document.createElement("tr");

    const values = [
        eventId,
        device,
        result,
        new Date().toLocaleTimeString()
    ];

    values.forEach((value, index) => {
        const cell = document.createElement("td");
        cell.textContent = value;

        if (index === 2) {
            cell.className = type;
        }

        row.appendChild(cell);
    });

    table.prepend(row);
}

// Visualise the request flow

function updateFlow(eventId, result) {
    const flow = $("request-flow");

    flow.replaceChildren();
    $("trace-event").textContent = eventId;

    function addStep(message, className) {
        const row = document.createElement("div");
        row.className = "trace-row";

        const step = document.createElement("div");

        step.className = className;
        step.textContent = message;

        row.appendChild(step);
        flow.appendChild(row);
    }

    addStep("POST " + eventId, "trace-message");

    if (result === "uploaded") {
        addStep("Insert event", "trace-message database");
        addStep("Record saved", "trace-message database return");
        addStep("201 Uploaded", "trace-message return");
        addStep("One stored record", "trace-db");

    } else if (result === "duplicate") {
        addStep("Check unique event", "trace-message database retry");
        addStep("Duplicate detected", "trace-message database return retry");
        addStep("201 Duplicate", "trace-message return retry");
        addStep("No additional record created", "trace-db");

    } else if (result === "conflict") {
        addStep("409 Content conflict", "trace-message return retry");

    } else {
        addStep("Upload not confirmed", "trace-message return error");
    }
}

// Upload a bookmark

async function uploadBookmark(payload) {
    if (uploading) return;

    const headers = getHeaders();

    if (!headers["x-device-id"] || !headers["x-api-key"]) {
        showMessage("response-status", "Enter your device ID and API key first.", "error");
        return;
    }

    uploading = true;

    const sendButton = $("upload-form").querySelector('button[type="submit"]');

    sendButton.disabled = true;
    $("retry-btn").disabled = true;

    lastUpload = {
        device: headers["x-device-id"],
        payload: { ...payload }
    };

    requestCount++;
    updateStats();

    try {
        const { response, data } = await apiRequest(
            "/bookmarks/upload",
            {
                method: "POST",
                headers,
                body: JSON.stringify(payload)
            }
        );

        $("json-response").textContent = JSON.stringify(data, null, 2);
        $("response-status").textContent = "HTTP " + response.status;

        let result = "error";
        let label = "Rejected";
        let type = "error";

        if (response.ok && data.status === "uploaded") {
            uploadCount++;
            result = "uploaded";
            label = "Stored";
            type = "success";

        } else if (response.ok && data.status === "duplicate") {
            duplicateCount++;
            result = "duplicate";
            label = "Duplicate prevented";
            type = "warning";

        } else if (response.status === 409) {
            result = "conflict";
            label = "Content conflict";
        }

        $("response-status").className = type;

        addActivity(
            headers["x-device-id"],
            payload.event_id,
            label,
            type
        );

        updateFlow(payload.event_id, result);
        updateStats();

    } catch {
        showMessage("response-status", "Connection failed", "error");

        $("json-response").textContent =
            "Upload not confirmed. Retry the same event.";

        addActivity(
            headers["x-device-id"],
            payload.event_id,
            "Unconfirmed",
            "error"
        );

        updateFlow(payload.event_id, "error");

    } finally {
        uploading = false;
        sendButton.disabled = false;
        $("retry-btn").disabled = false;
    }
}

// Send a new event

$("upload-form").addEventListener("submit", (event) => {
    event.preventDefault();

    uploadBookmark({
        event_id: $("event-id").value.trim(),
        content: $("content").value
    });
});

// Retry exactly the same event

$("retry-btn").addEventListener("click", () => {
    if (!lastUpload) return;

    if ($("auth-device-id").value.trim() !== lastUpload.device) {
        showMessage("response-status", "Select the original device before retrying.", "error");
        return;
    }

    $("event-id").value = lastUpload.payload.event_id;
    $("content").value = lastUpload.payload.content;

    uploadBookmark(lastUpload.payload);
});

// Clear previously displayed data

function clearBookmarks() {
    const table = $("bookmark-table");
    table.replaceChildren();

    const row = document.createElement("tr");
    const cell = document.createElement("td");

    cell.colSpan = 3;
    cell.textContent = "No bookmarks loaded.";

    row.appendChild(cell);
    table.appendChild(row);
}

$("auth-device-id").addEventListener("input", clearBookmarks);
$("api-key").addEventListener("input", clearBookmarks);

// Retrieve bookmarks from PostgreSQL through FastAPI

$("refresh-bookmarks").addEventListener("click", async () => {
    clearBookmarks();

    try {
        const { response, data } = await apiRequest(
            "/bookmarks",
            { headers: getHeaders() }
        );

        const table = $("bookmark-table");
        table.replaceChildren();

        if (!response.ok) {
            throw new Error(errorMessage(data));
        }

        if (!data.bookmarks?.length) {
            clearBookmarks();
            return;
        }

        data.bookmarks.forEach((bookmark) => {
            const row = document.createElement("tr");

            [
                bookmark.event_id,
                bookmark.content,
                new Date(bookmark.created_at).toLocaleString()
            ].forEach((value) => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            table.appendChild(row);
        });

    } catch (error) {
        clearBookmarks();
        $("bookmark-table").querySelector("td").textContent =
            "Unable to load bookmarks: " + error.message;
    }
});

// Initialise dashboard

checkHealth();
updateStats();
