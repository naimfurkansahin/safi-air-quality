document.addEventListener("DOMContentLoaded", async () => {
    const tbody = document.getElementById("alarms-table-body");
    const stateBox = document.getElementById("alarms-state-box");
    const backendNote = document.getElementById("alarms-backend-note");

    let allAlarms = [];
    let sensorLookup = new Map();
    let stationLookup = new Map();
    let currentFilter = "";

    const STATUS_META = {
        active: { label: "Aktif", css: "badge-danger" },
        acknowledged: { label: "Onaylandı", css: "badge-warning" },
        resolved: { label: "Çözüldü", css: "badge-success" },
    };

    function showState(message, type = "info") {
        stateBox.textContent = message;
        stateBox.className = `state-box ${type}`;
    }

    function clearState() {
        stateBox.className = "state-box hidden";
    }

    function updateCounts() {
        document.getElementById("count-all").textContent = allAlarms.length;
        document.getElementById("count-active").textContent = allAlarms.filter((a) => a.status === "active").length;
        document.getElementById("count-acknowledged").textContent = allAlarms.filter((a) => a.status === "acknowledged").length;
        document.getElementById("count-resolved").textContent = allAlarms.filter((a) => a.status === "resolved").length;
    }

    async function changeAlarmStatus(alarmId, newStatus) {
        if (SafiApi.isDemoMode()) {
            showState("Demo modunda alarm durumu değiştirilemez. Gerçek backend bağlantısında işlem yapılabilir.", "info");
            return;
        }

        try {
            showState("Alarm durumu güncelleniyor...", "info");
            await SafiApi.updateAlarmStatus(alarmId, newStatus);
            await loadAllData();
            showState("Alarm durumu güncellendi ve denetim günlüğüne işlendi.", "info");
        } catch (err) {
            showState(`Alarm güncellenemedi: ${err.message}`, "error");
        }
    }

    function renderTable() {
        const filtered = currentFilter
            ? allAlarms.filter((a) => a.status === currentFilter)
            : allAlarms;

        const isDemo = SafiApi.isDemoMode();

        if (!filtered.length) {
            tbody.innerHTML = `<tr><td colspan="8" class="table-empty">Seçili durumda alarm kaydı bulunmuyor.</td></tr>`;
            return;
        }

        tbody.innerHTML = filtered.map((alarm) => {
            const sensor = sensorLookup.get(alarm.sensor_id);
            const station = sensor ? stationLookup.get(sensor.station_id) : null;
            const meta = STATUS_META[alarm.status] || { label: alarm.status, css: "badge-neutral" };

            const thresholdText = alarm.threshold_value !== undefined && alarm.threshold_value !== null
                ? `Kural #${alarm.rule_id} (Eşik: ${alarm.threshold_value} ${alarm.unit || ""})`
                : `Kural #${alarm.rule_id}`;

            const disableAttr = isDemo ? `disabled title="Demo modunda veritabanı değişikliği yapılamaz"` : "";

            let actions = `<span class="pollutant-name">Tamamlandı</span>`;
            if (alarm.status === "active") {
                actions = `
                    <div class="action-group">
                        <button type="button" class="btn btn-warning btn-sm alarm-action-btn" data-id="${alarm.alarm_id}" data-status="acknowledged" ${disableAttr}>Onayla</button>
                        <button type="button" class="btn btn-success btn-sm alarm-action-btn" data-id="${alarm.alarm_id}" data-status="resolved" ${disableAttr}>Çözüldü</button>
                    </div>
                `;
            } else if (alarm.status === "acknowledged") {
                actions = `
                    <button type="button" class="btn btn-success btn-sm alarm-action-btn" data-id="${alarm.alarm_id}" data-status="resolved" ${disableAttr}>Çözüldü İşaretle</button>
                `;
            }

            return `
                <tr>
                    <td><span class="badge ${meta.css}">${meta.label}</span></td>
                    <td>${station ? `${station.station_name} (${station.city || ""})` : (sensor?.station_name || "—")}</td>
                    <td><strong>${sensor ? sensor.pollutant_code : "Sensör #" + alarm.sensor_id}</strong></td>
                    <td>${thresholdText}</td>
                    <td class="text-danger"><strong>${Number(alarm.measurement_value).toFixed(2)} ${alarm.unit || ""}</strong></td>
                    <td>${SafiApi.formatDateTime(alarm.measured_at)}</td>
                    <td>${SafiApi.formatDateTime(alarm.created_at)}</td>
                    <td>${actions}</td>
                </tr>
            `;
        }).join("");

        document.querySelectorAll(".alarm-action-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
                changeAlarmStatus(btn.dataset.id, btn.dataset.status);
            });
        });
    }

    async function loadAllData() {
        const [alarms, sensors, stations] = await Promise.all([
            SafiApi.getAlarms(),
            SafiApi.getSensors(),
            SafiApi.getStations(),
        ]);
        allAlarms = alarms;
        sensorLookup = new Map(sensors.map((s) => [Number(s.sensor_id), s]));
        stationLookup = new Map(stations.map((s) => [Number(s.station_id), s]));
        updateCounts();
        renderTable();
    }

    try {
        if (SafiApi.isDemoMode()) {
            backendNote.textContent = "Demo Modu aktif: İşlem butonları gerçek veriyi değiştiriyormuş gibi görünmemesi için kilitlidir.";
        }

        showState("Alarmlar yükleniyor...", "info");
        await loadAllData();
        clearState();

        document.querySelectorAll(".tab-btn").forEach((tab) => {
            tab.addEventListener("click", () => {
                document.querySelectorAll(".tab-btn").forEach((t) => t.classList.remove("active"));
                tab.classList.add("active");
                currentFilter = tab.dataset.status || "";
                renderTable();
            });
        });
    } catch (err) {
        showState(`Alarmlar yüklenirken hata oluştu: ${err.message}`, "error");
    }
});