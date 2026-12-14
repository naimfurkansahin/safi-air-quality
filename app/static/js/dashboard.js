
document.addEventListener("DOMContentLoaded", async () => {
    const citySelect = document.getElementById("dash-city-select");
    const stationSelect = document.getElementById("dash-station-select");
    const trendSelect = document.getElementById("dash-trend-pollutant-select");
    const stateBox = document.getElementById("dash-state-box");

    if (!stationSelect || !citySelect) return;

    let allStations = [];
    let allSensors = [];
    let stationMeasurements = [];
    let trendChart = null;

    const CORE_POLLUTANTS = ["PM2.5", "PM10", "NO2", "O3"];

    function showState(message, type = "info") {
        stateBox.textContent = message;
        stateBox.className = `state-box ${type}`;
    }

    function clearState() {
        stateBox.className = "state-box hidden";
    }

    function evaluateAirSummary(latestReadings) {
        if (!latestReadings.length) {
            return { title: "Veri Yok", detail: "Seçili istasyon için henüz ölçüm kaydı bulunmuyor.", css: "" };
        }
        const pm25 = latestReadings.find((r) => r.pollutant_code === "PM2.5");
        const pm10 = latestReadings.find((r) => r.pollutant_code === "PM10");

        if ((pm25 && Number(pm25.measurement_value) > 50) || (pm10 && Number(pm10.measurement_value) > 100)) {
            return { title: "Yüksek Kirletici", detail: "Partikül madde eşik değerlerin üzerinde seyrediyor.", css: "text-danger" };
        }
        if ((pm25 && Number(pm25.measurement_value) > 25) || (pm10 && Number(pm10.measurement_value) > 50)) {
            return { title: "Orta Seviye", detail: "Hassas gruplar için takip önerilir.", css: "text-warning" };
        }
        return { title: "İyi / Normal", detail: "Mevcut ölçümler olağan sınırlar içinde.", css: "text-success" };
    }

    function populateCities() {
        const cities = [...new Set(allStations.map((s) => s.city).filter(Boolean))].sort();
        citySelect.innerHTML = `<option value="">Tüm Şehirler (${cities.length})</option>` +
            cities.map((c) => `<option value="${c}">${c}</option>`).join("");
    }

    function populateStations(selectedCity = "") {
        const filtered = selectedCity
            ? allStations.filter((s) => s.city === selectedCity)
            : allStations;

        if (!filtered.length) {
            stationSelect.innerHTML = `<option value="">Kayıtlı istasyon bulunamadı</option>`;
            return null;
        }

        stationSelect.innerHTML = filtered
            .map((s) => `<option value="${s.station_id}">${s.station_name} (${s.city || "Şehir yok"})</option>`)
            .join("");

        return filtered[0].station_id;
    }

    function renderPollutantCards(stationSensors, latestBySensor) {
        const container = document.getElementById("dash-pollutant-cards");
        const sensorByCode = new Map();
        stationSensors.forEach((s) => sensorByCode.set(s.pollutant_code, s));

        const orderedCodes = [
            ...CORE_POLLUTANTS,
            ...stationSensors.map((s) => s.pollutant_code).filter((c) => !CORE_POLLUTANTS.includes(c)),
        ];

        container.innerHTML = orderedCodes.map((code) => {
            const sensor = sensorByCode.get(code);
            if (!sensor) {
                return `
                    <article class="pollutant-card">
                        <div class="pollutant-top">
                            <div>
                                <div class="pollutant-code">${code}</div>
                                <div class="pollutant-name">Bu istasyonda sensör tanımlı değil</div>
                            </div>
                            <span class="badge badge-neutral">Kayıt Yok</span>
                        </div>
                        <div class="pollutant-reading">—</div>
                        <div class="pollutant-footer">Ölçüm verisi mevcut değil</div>
                    </article>
                `;
            }

            const latest = latestBySensor.get(sensor.sensor_id);
            if (!latest) {
                return `
                    <article class="pollutant-card">
                        <div class="pollutant-top">
                            <div>
                                <div class="pollutant-code">${sensor.pollutant_code}</div>
                                <div class="pollutant-name">${sensor.pollutant_name}</div>
                            </div>
                            <span class="badge badge-neutral">Ölçüm Yok</span>
                        </div>
                        <div class="pollutant-reading">—<span class="pollutant-unit">${sensor.default_unit || ""}</span></div>
                        <div class="pollutant-footer">Henüz ölçüm kaydedilmedi</div>
                    </article>
                `;
            }

            const src = SafiApi.formatSourceType(latest.source_type);
            return `
                <article class="pollutant-card">
                    <div class="pollutant-top">
                        <div>
                            <div class="pollutant-code">${sensor.pollutant_code}</div>
                            <div class="pollutant-name">${sensor.pollutant_name}</div>
                        </div>
                        <span class="badge ${src.css}">${src.label}</span>
                    </div>
                    <div class="pollutant-reading">
                        ${Number(latest.measurement_value).toFixed(2)}<span class="pollutant-unit">${latest.unit || sensor.default_unit || ""}</span>
                    </div>
                    <div class="pollutant-footer">
                        Son ölçüm: ${SafiApi.formatDateTime(latest.measured_at)}
                    </div>
                </article>
            `;
        }).join("");
    }

    function renderTrendChart(selectedSensor = null) {
        const canvas = document.getElementById("airQualityChart");
        const subtitle = document.getElementById("dash-chart-subtitle");

        if (trendChart) {
            trendChart.destroy();
            trendChart = null;
        }

        if (!canvas || typeof Chart === "undefined") {
            subtitle.textContent = "Grafik çizilemedi.";
            return;
        }

        const series = stationMeasurements
            .filter((measurement) => !selectedSensor || Number(measurement.sensor_id) === Number(selectedSensor.sensor_id))
            .sort((a, b) => SafiApi.toTimestamp(a.measured_at) - SafiApi.toTimestamp(b.measured_at));

        if (!series.length) {
            subtitle.textContent = `${selectedSensor ? `${selectedSensor.pollutant_code} — ` : ""}Ölçüm kaydı bulunmuyor.`;
            return;
        }

        const sensorById = new Map(allSensors.map((item) => [Number(item.sensor_id), item]));
        const labels = series.map((measurement) => SafiApi.formatDateTime(measurement.measured_at));
        const groupedSeries = new Map();

        series.forEach((measurement, index) => {
            const sensor = sensorById.get(Number(measurement.sensor_id));
            const pollutant = sensor?.pollutant_code || `Sensör #${measurement.sensor_id}`;
            const unit = measurement.unit || sensor?.default_unit || "";
            const source = measurement.source_type || "unknown";
            const key = `${measurement.sensor_id}|${source}|${unit}`;
            if (!groupedSeries.has(key)) {
                groupedSeries.set(key, {
                    label: `${pollutant} — ${SafiApi.formatSourceType(source).label}${unit ? ` (${unit})` : ""}`,
                    data: Array(labels.length).fill(null),
                });
            }
            groupedSeries.get(key).data[index] = Number(measurement.measurement_value);
        });

        const units = [...new Set(series.map((measurement) => measurement.unit).filter(Boolean))];
        subtitle.textContent = `${selectedSensor ? `${selectedSensor.station_name} — ${selectedSensor.pollutant_code}` : "Tüm kirleticiler"} | ${series.length} kayıt`;

        trendChart = new Chart(canvas, {
            type: "line",
            data: {
                labels,
                datasets: [...groupedSeries.values()].map((dataset, index) => ({
                    ...dataset,
                    borderColor: `hsl(${(index * 67 + 198) % 360} 78% 42%)`,
                    backgroundColor: `hsla(${(index * 67 + 198) % 360} 78% 42% / 0.12)`,
                    borderWidth: 2,
                    tension: 0.25,
                    fill: false,
                    pointRadius: 3.5,
                    spanGaps: false,
                })),
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        title: { display: true, text: "Ölçüm Zamanı" },
                        ticks: { maxRotation: 30, autoSkip: true, maxTicksLimit: 8 },
                    },
                    y: {
                        title: { display: true, text: `Değer${units.length === 1 ? ` (${units[0]})` : ""}` },
                        beginAtZero: false,
                    },
                },
            },
        });
    }

    async function loadStationDashboard(stationId) {
        if (!stationId) {
            showState("Veritabanında kayıtlı istasyon bulunamadı. Örnek verilerle görmek için sağ üstten 'Demo Moduna Geç' butonuna tıklayın.", "info");
            return;
        }
        clearState();

        const station = allStations.find((s) => Number(s.station_id) === Number(stationId));
        const stationSensors = allSensors.filter((s) => Number(s.station_id) === Number(stationId));

        const lists = await Promise.all(
            stationSensors.map((s) => SafiApi.getMeasurements({ sensor_id: s.sensor_id }))
        );
        stationMeasurements = lists.flat();

        const latestBySensor = new Map();
        stationMeasurements.forEach((m) => {
            const existing = latestBySensor.get(m.sensor_id);
            if (!existing || SafiApi.toTimestamp(m.measured_at) > SafiApi.toTimestamp(existing.measured_at)) {
                latestBySensor.set(m.sensor_id, m);
            }
        });

        const latestReadings = stationSensors
            .map((s) => {
                const m = latestBySensor.get(s.sensor_id);
                return m ? { ...m, pollutant_code: s.pollutant_code } : null;
            })
            .filter(Boolean);

        const summary = evaluateAirSummary(latestReadings);
        const summaryEl = document.getElementById("dash-air-summary");
        summaryEl.textContent = summary.title;
        summaryEl.className = summary.css;
        document.getElementById("dash-air-summary-detail").textContent = summary.detail;

        const mostRecent = [...latestReadings].sort(
            (a, b) => SafiApi.toTimestamp(b.measured_at) - SafiApi.toTimestamp(a.measured_at)
        )[0];

        document.getElementById("dash-last-update").textContent = mostRecent
            ? SafiApi.formatDateTime(mostRecent.measured_at)
            : "Henüz ölçüm yok";
        document.getElementById("dash-station-location").textContent = station
            ? `${station.station_name} • ${station.city || ""}${station.country ? ", " + station.country : ""}`
            : "";

        const sourceLabel = SafiApi.isDemoMode()
            ? "Demo Veri Seti (Örnek)"
            : (mostRecent ? (mostRecent.source_type === "openaq" ? "OpenAQ API v3 (MySQL)" : "Sentetik Veri (MySQL)") : "Ölçüm bekleniyor");

        document.getElementById("dash-data-source-text").textContent = sourceLabel;
        const infoSource = document.getElementById("dash-info-source");
        if (infoSource) infoSource.textContent = sourceLabel;

        renderPollutantCards(stationSensors, latestBySensor);

        trendSelect.innerHTML = `<option value="">Tüm kirleticiler</option>` + stationSensors
            .map((s) => `<option value="${s.sensor_id}">${s.pollutant_code} — ${s.pollutant_name}</option>`)
            .join("");

        renderTrendChart();
    }

    try {
        showState("Veriler yükleniyor...", "info");
        const [stations, sensors, activeAlarms, importLogs] = await Promise.all([
            SafiApi.getStations(),
            SafiApi.getSensors(),
            SafiApi.getAlarms("active"),
            SafiApi.getImportLogs().catch(() => []),
        ]);

        allStations = stations;
        allSensors = sensors;
        document.getElementById("dash-active-alarms-count").textContent = activeAlarms.length;

        if (importLogs.length > 0) {
            const lastLog = importLogs[0];
            document.getElementById("dash-last-import").textContent =
                `Son aktarım: ${SafiApi.formatDateTime(lastLog.started_at)} (${lastLog.status}, ${lastLog.record_count} kayıt)`;
        } else {
            document.getElementById("dash-last-import").textContent = "Aktarım günlüğü kaydı bulunmuyor";
        }

        populateCities();
        const initialStationId = populateStations();
        await loadStationDashboard(initialStationId);

        citySelect.addEventListener("change", async () => {
            const stId = populateStations(citySelect.value);
            await loadStationDashboard(stId);
        });

        stationSelect.addEventListener("change", async () => {
            await loadStationDashboard(stationSelect.value);
        });

        trendSelect.addEventListener("change", () => {
            const selectedSensor = allSensors.find((s) => Number(s.sensor_id) === Number(trendSelect.value));
            renderTrendChart(selectedSensor);
        });
    } catch (err) {
        showState(`Veriler alınırken hata oluştu: ${err.message}. Veritabanı çalışmıyorsa sağ üstten 'Demo Moduna Geç' butonunu kullanabilirsiniz.`, "error");
    }
});
