(() => {
    const config = window.moduleDashboardConfig;
    const userSelect = document.getElementById("user-select");
    const status = document.getElementById("dashboard-status");
    const metricsContainer = document.getElementById("metrics");
    const recordsContainer = document.getElementById("records");
    const userStorageKey = "dashboardUserId";

    function setStatus(message, isError) {
        status.textContent = message || "";
        status.classList.toggle("error", Boolean(isError));
    }

    async function requestJson(url) {
        const response = await fetch(url);
        let payload;
        try {
            payload = await response.json();
        } catch {
            throw new Error(`伺服器回應格式錯誤 (${response.status})`);
        }
        if (!response.ok) {
            throw new Error(payload.error || `請求失敗 (${response.status})`);
        }
        return payload;
    }

    function addText(parent, tagName, className, value) {
        const element = document.createElement(tagName);
        element.className = className;
        element.textContent = value == null ? "" : String(value);
        parent.appendChild(element);
        return element;
    }

    function render(payload) {
        metricsContainer.replaceChildren();
        recordsContainer.replaceChildren();

        config.metrics(payload).forEach(({ label, value }) => {
            const metric = document.createElement("article");
            metric.className = "metric-card";
            addText(metric, "p", "metric-label", label);
            addText(metric, "p", "metric-value", value);
            metricsContainer.appendChild(metric);
        });

        const records = config.records(payload);
        if (!records.length) {
            addText(recordsContainer, "div", "empty-state", config.emptyMessage);
            return;
        }

        records.forEach((record) => {
            const card = document.createElement("article");
            card.className = "record-card";
            addText(card, "h2", "record-title", record.title || "未命名");
            if (record.subtitle) addText(card, "p", "record-subtitle", record.subtitle);
            (record.details || []).forEach((detail) => {
                addText(card, "p", "record-detail", `${detail.label}：${detail.value || "未填寫"}`);
            });
            recordsContainer.appendChild(card);
        });
    }

    async function loadDashboard() {
        const userId = userSelect.value || "default_user";
        localStorage.setItem(userStorageKey, userId);
        setStatus("正在載入資料…", false);
        try {
            const url = `${config.endpoint}?user_id=${encodeURIComponent(userId)}`;
            const payload = await requestJson(url);
            render(payload);
            setStatus(`目前使用者：${userId}`, false);
        } catch (error) {
            metricsContainer.replaceChildren();
            recordsContainer.replaceChildren();
            setStatus(`載入失敗：${error.message}`, true);
        }
    }

    async function loadUsers() {
        const users = await requestJson("/api/platform/users");
        if (!Array.isArray(users)) throw new Error("使用者清單格式錯誤");

        const savedUser = localStorage.getItem(userStorageKey) || "default_user";
        const userIds = [...new Set(["default_user", ...users, savedUser].filter(Boolean))];
        userSelect.replaceChildren();
        userIds.forEach((userId) => {
            const option = document.createElement("option");
            option.value = userId;
            option.textContent = userId;
            userSelect.appendChild(option);
        });
        userSelect.value = savedUser;
    }

    document.getElementById("refresh-dashboard").addEventListener("click", loadDashboard);
    userSelect.addEventListener("change", loadDashboard);
    loadUsers().then(loadDashboard).catch((error) => {
        setStatus(`無法載入使用者清單：${error.message}`, true);
    });
})();
