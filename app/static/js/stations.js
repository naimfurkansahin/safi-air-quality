document.addEventListener("DOMContentLoaded", async () => {
    const searchInput = document.getElementById("stations-search");
    const cityFilter = document.getElementById("stations-city-filter");
    const grid = document.getElementById("stations-grid");
    const stateBox = document.getElementById("stations-state-box");
    const detailPanel = document.getElementById("station-detail-panel");

    let allStations = [];
    let allSensors = [];
    let latestBySensor = new Map();

    function showState(message, type = "info") {
        stateBox.textContent = message;
        stateBox.className = `state-box ${type}`;
    }

    function clearState() {
        stateBox.className = "state-box hidden";
    }

    function formatCoordinates(station) {
        if (station.latitude !== null && station.latitude !== undefined &&
            station.longitude !== null && station.longitude !== undefined) {
            return `Koordinatlar: ${Number(station.latitude).toFixed(4)}, ${Number(station.longitude).toFixed(4)}`;
        }
        return "Koordinat bilgisi mevcut değil";
    }

    function openStationDetail(stationId) {
        const station = allStations.find((s) => Number(s.station_id) === Number(stationId));
        if (!station) return;

        const sensors = allSensors.filter((s) => Number(s.station_id) === Number(station.station_id));

        document.getElementById("detail-station-ext-id").textContent = station.external_station_id || `ID #${station.station_id}`;
        document.getElementById("detail-station-name").textContent = station.station_name;
        document.getElementById("detail-station-location").textContent =
            `${station.city || "Şehir belirtilmemiş"}${station.country ? ", " + station.country : ""}`;
        document.getElementById("detail-station-coords").textContent = formatCoordinates(station);
        document.getElementById("detail-measurements-link").href = `/measurements/?station_id=${station.station_id}`;

        const tbody = document.getElementById("detail-sensors-tbody");
        if (!sensors.length) {
            tbody.innerHTML = `<tr><td colspan="6" class="table-empty">Bu istasyona henüz sensör tanımlanmamış.</td></tr>`;
        } else {
            tbody.innerHTML = sensors.map((sn) => {
                const latest = latestBySensor.get(sn.sensor_id);
                return `
                    <tr>
                        <td>#${sn.sensor_id}</td>
                        <td><code>${sn.external_sensor_id || "—"}</code></td>
                        <td><strong>${sn.pollutant_code}</strong> (${sn.pollutant_name})</td>
                        <td>${sn.default_unit || "—"}</td>
                        <td>${latest ? `<strong>${Number(latest.measurement_value).toFixed(2)} ${latest.unit || ""}</strong>` : "Ölçüm yok"}</td>
                        <td>${latest ? SafiApi.formatDateTime(latest.measured_at) : "—"}</td>
                    </tr>
                `;
            }).join("");
        }

        detailPanel.classList.remove("hidden");
        detailPanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    function renderStations() {
        const query = searchInput.value.trim().toLowerCase();
        const city = cityFilter.value;

        const filtered = allStations.filter((st) => {
            if (city && st.city !== city) return false;
            if (query) {
                const haystack = `${st.station_name} ${st.external_station_id || ""} ${st.city || ""}`.toLowerCase();
                if (!haystack.includes(query)) return false;
            }
            return true;
        });

        document.getElementById("stations-total-count").textContent = filtered.length;

        if (!filtered.length) {
            grid.innerHTML = "";
            showState("Arama kriterlerine uygun istasyon bulunamadı.", "info");
            return;
        }
        clearState();

        grid.innerHTML = filtered.map((st) => {
            const sensors = allSensors.filter((s) => Number(s.station_id) === Number(st.station_id));
            const latest = sensors
                .map((s) => latestBySensor.get(s.sensor_id))
                .filter(Boolean)
                .sort((a, b) => SafiApi.toTimestamp(b.measured_at) - SafiApi.toTimestamp(a.measured_at))[0];

            return `
                <article class="dashboard-panel station-card">
                    <div>
                        <div class="pollutant-top">
                            <div>
                                <h3 style="margin:0; font-size:1.03rem;">${st.station_name}</h3>
                                <div class="pollutant-name">${st.city || "Şehir belirtilmemiş"}${st.country ? ", " + st.country : ""}</div>
                            </div>
                            <span class="badge badge-neutral">${st.external_station_id || "#" + st.station_id}</span>
                        </div>

                        <div class="pollutant-name" style="margin-top:0.5rem;">${formatCoordinates(st)}</div>

                        <div class="station-badges" style="margin-top:0.75rem;">
                            ${sensors.length
                                ? sensors.map((s) => `<span class="badge badge-info">${s.pollutant_code}</span>`).join("")
                                : `<span class="badge badge-neutral">Sensör tanımlı değil</span>`
                            }
                        </div>
                    </div>

                    <div class="pollutant-footer" style="display:flex; justify-content:space-between; align-items:center; gap:0.5rem;">
                        <span>Son ölçüm: ${latest ? SafiApi.formatDateTime(latest.measured_at) : "Kayıt yok"}</span>
                        <button type="button" class="btn btn-outline btn-sm station-detail-btn" data-id="${st.station_id}">Detay</button>
                    </div>
                </article>
            `;
        }).join("");

        document.querySelectorAll(".station-detail-btn").forEach((btn) => {
            btn.addEventListener("click", () => openStationDetail(btn.dataset.id));
        });
    }

    try {
        showState("İstasyonlar yükleniyor...", "info");
        const [stations, sensors, measurements] = await Promise.all([
            SafiApi.getStations(),
            SafiApi.getSensors(),
            SafiApi.getMeasurements(),
        ]);

        allStations = stations;
        allSensors = sensors;

        measurements.forEach((m) => {
            const existing = latestBySensor.get(m.sensor_id);
            if (!existing || SafiApi.toTimestamp(m.measured_at) > SafiApi.toTimestamp(existing.measured_at)) {
                latestBySensor.set(m.sensor_id, m);
            }
        });

        const cities = [...new Set(stations.map((s) => s.city).filter(Boolean))].sort();
        cityFilter.innerHTML = `<option value="">Tüm Şehirler</option>` +
            cities.map((c) => `<option value="${c}">${c}</option>`).join("");

        renderStations();

        searchInput.addEventListener("input", renderStations);
        cityFilter.addEventListener("change", renderStations);
        document.getElementById("detail-close-btn").addEventListener("click", () => {
            detailPanel.classList.add("hidden");
        });
    } catch (err) {
        showState(`İstasyon verileri alınamadı: ${err.message}`, "error");
    }
});