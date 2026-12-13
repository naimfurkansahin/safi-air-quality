document.addEventListener("DOMContentLoaded", async () => {
    const cityFilter = document.getElementById("filter-city");
    const stationFilter = document.getElementById("filter-station");
    const pollutantFilter = document.getElementById("filter-pollutant");
    const sourceFilter = document.getElementById("filter-source");
    const startFilter = document.getElementById("filter-start");
    const endFilter = document.getElementById("filter-end");
    const stateBox = document.getElementById("meas-state-box");

    let allStations = [];
    let allSensors = [];
    let sensorLookup = new Map();
    let stationLookup = new Map();
    let measChart = null;

    function showState(message, type = "info") {
        stateBox.textContent = message;
        stateBox.className = `state-box ${type}`;
    }

    function clearState() {
        stateBox.className = "state-box hidden";
    }

    function toSqlDateTime(datetimeLocalValue) {
        if (!datetimeLocalValue) return "";
        return datetimeLocalValue.replace("T", " ") + ":00";
    }

    function populateFilterDropdowns() {
        const cities = [...new Set(allStations.map((s) => s.city).filter(Boolean))].sort();
        cityFilter.innerHTML = `<option value="">Tüm Şehirler</option>` +
            cities.map((c) => `<option value="${c}">${c}</option>`).join("");

        stationFilter.innerHTML = `<option value="">Tüm İstasyonlar</option>` +
            allStations.map((s) => `<option value="${s.station_id}">${s.station_name} (${s.city || ""})</option>`).join("");

        const pollutantCodes = [...new Set(allSensors.map((s) => s.pollutant_code).filter(Boolean))].sort();
        pollutantFilter.innerHTML = `<option value="">Tüm Kirleticiler</option>` +
            pollutantCodes.map((code) => `<option value="${code}">${code}</option>`).join("");

        const urlParams = new URLSearchParams(window.location.search);
        if (urlParams.get("station_id")) {
            stationFilter.value = urlParams.get("station_id");
        }
    }

    function renderChart(records) {
        const canvas = document.getElementById("meas-timeseries-chart");
        const caption = document.getElementById("meas-chart-caption");

        if (measChart) {
            measChart.destroy();
            measChart = null;
        }

        if (!records.length || !canvas || typeof Chart === "undefined") {
            caption.textContent = "Grafik için görüntülenecek ölçüm bulunamadı.";
            return;
        }

        const sorted = [...records].sort(
            (a, b) => SafiApi.toTimestamp(a.measured_at) - SafiApi.toTimestamp(b.measured_at)
        );

        const grouped = new Map();
        sorted.forEach((r) => {
            const sensor = sensorLookup.get(r.sensor_id);
            const key = sensor ? `${sensor.pollutant_code} (${r.unit || sensor.default_unit || ""})` : `Sensör #${r.sensor_id}`;
            if (!grouped.has(key)) grouped.set(key, []);
            grouped.get(key).push(r);
        });

        const allLabels = [...new Set(sorted.map((r) => SafiApi.formatDateTime(r.measured_at)))];
        const palette = ["#0284c7", "#059669", "#d97706", "#dc2626", "#7c3aed"];

        const datasets = [...grouped.entries()].slice(0, 5).map(([label, items], idx) => {
            const valueByTime = new Map(items.map((i) => [SafiApi.formatDateTime(i.measured_at), Number(i.measurement_value)]));
            return {
                label,
                data: allLabels.map((t) => (valueByTime.has(t) ? valueByTime.get(t) : null)),
                borderColor: palette[idx % palette.length],
                backgroundColor: palette[idx % palette.length],
                spanGaps: true,
                tension: 0.2,
                pointRadius: 3.5,
            };
        });

        caption.textContent = `Toplam ${records.length} ölçüm kaydı zaman ekseninde gösteriliyor.`;

        measChart = new Chart(canvas, {
            type: "line",
            data: { labels: allLabels, datasets },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        title: { display: true, text: "Tarih / Saat" },
                        ticks: { maxRotation: 30, autoSkip: true, maxTicksLimit: 10 },
                    },
                    y: {
                        title: { display: true, text: "Ölçüm Değeri" },
                    },
                },
            },
        });
    }

    function renderTable(records) {
        const tbody = document.getElementById("meas-table-body");
        document.getElementById("meas-record-count").textContent = `${records.length} kayıt`;

        if (!records.length) {
            tbody.innerHTML = `<tr><td colspan="7" class="table-empty">Seçilen filtrelere uygun ölçüm kaydı bulunamadı.</td></tr>`;
            return;
        }

        tbody.innerHTML = records.slice(0, 200).map((m) => {
            const sensor = sensorLookup.get(m.sensor_id);
            const station = sensor ? stationLookup.get(sensor.station_id) : null;
            const src = SafiApi.formatSourceType(m.source_type);

            return `
                <tr>
                    <td>${SafiApi.formatDateTime(m.measured_at)}</td>
                    <td>${station ? `${station.station_name} (${station.city || ""})` : (sensor?.station_name || "—")}</td>
                    <td><strong>${sensor ? sensor.pollutant_code : "Sensör #" + m.sensor_id}</strong></td>
                    <td><strong>${Number(m.measurement_value).toFixed(2)}</strong></td>
                    <td>${m.unit || sensor?.default_unit || "—"}</td>
                    <td><span class="badge ${src.css}">${src.label}</span></td>
                    <td><code>${m.source_identifier || "—"}</code></td>
                </tr>
            `;
        }).join("");
    }

    async function applyFilters() {
        try {
            showState("Ölçümler sorgulanıyor...", "info");
            const rawMeasurements = await SafiApi.getMeasurements({
                source_type: sourceFilter.value,
                start_at: toSqlDateTime(startFilter.value),
                end_at: toSqlDateTime(endFilter.value),
            });

            const filtered = rawMeasurements.filter((m) => {
                const sensor = sensorLookup.get(m.sensor_id);
                if (!sensor) return false;
                const station = stationLookup.get(sensor.station_id);
                if (cityFilter.value && (!station || station.city !== cityFilter.value)) return false;
                if (stationFilter.value && Number(sensor.station_id) !== Number(stationFilter.value)) return false;
                if (pollutantFilter.value && sensor.pollutant_code !== pollutantFilter.value) return false;
                return true;
            });

            if (!filtered.length) {
                showState("Seçilen kriterlere ait ölçüm kaydı bulunamadı.", "info");
            } else {
                clearState();
            }

            renderChart(filtered);
            renderTable(filtered);
        } catch (err) {
            showState(`Ölçümler yüklenirken hata oluştu: ${err.message}`, "error");
        }
    }

    try {
        const [stations, sensors] = await Promise.all([
            SafiApi.getStations(),
            SafiApi.getSensors(),
        ]);
        allStations = stations;
        allSensors = sensors;
        stationLookup = new Map(stations.map((s) => [Number(s.station_id), s]));
        sensorLookup = new Map(sensors.map((s) => [Number(s.sensor_id), s]));

        populateFilterDropdowns();
        await applyFilters();

        document.getElementById("filter-apply-btn").addEventListener("click", applyFilters);

        document.getElementById("filter-reset-btn").addEventListener("click", () => {
            cityFilter.value = "";
            stationFilter.value = "";
            pollutantFilter.value = "";
            sourceFilter.value = "";
            startFilter.value = "";
            endFilter.value = "";
            applyFilters();
        });

        document.querySelectorAll(".range-preset").forEach((btn) => {
            btn.addEventListener("click", () => {
                const hours = btn.dataset.hours;
                if (hours === "all") {
                    startFilter.value = "";
                    endFilter.value = "";
                } else {
                    const now = new Date();
                    const past = new Date(now.getTime() - Number(hours) * 3600 * 1000);
                    endFilter.value = now.toISOString().slice(0, 16);
                    startFilter.value = past.toISOString().slice(0, 16);
                }
                applyFilters();
            });
        });
    } catch (err) {
        showState(`Başlangıç verileri yüklenemedi: ${err.message}`, "error");
    }
});
