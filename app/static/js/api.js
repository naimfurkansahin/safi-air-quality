/**
 * SÂFÎ API İstemcisi ve Veri Katmanı
 * Tüm endpoint adresleri tek merkezde tanımlıdır.
 * Gerçek API/MySQL verileri ile Demo verileri açıkça ayrılır.
 */
const SafiApi = (() => {
    const ENDPOINTS = {
        stations: "/api/stations",
        sensors: "/api/sensors",
        measurements: "/api/measurements",
        alarms: "/api/alarms",
        alarmStatus: (alarmId) => `/api/alarms/${alarmId}/status`,
        importLogs: "/api/import/logs",
    };

    const STORAGE_KEY = "safi_demo_mode";

    const DEMO_DATA = {
        stations: [
            { station_id: 101, external_station_id: "DEMO-IST-01", station_name: "Kadıköy Sahil İzleme (Demo)", location_id: 1, city: "İstanbul", country: "TR", latitude: 40.9909, longitude: 29.0293 },
            { station_id: 102, external_station_id: "DEMO-TRB-01", station_name: "Ortahisar Merkez (Demo)", location_id: 2, city: "Trabzon", country: "TR", latitude: null, longitude: null },
        ],
        sensors: [
            { sensor_id: 201, external_sensor_id: "DEMO-S-PM25", station_id: 101, station_name: "Kadıköy Sahil İzleme (Demo)", pollutant_id: 1, pollutant_code: "PM2.5", pollutant_name: "İnce Partikül Madde", default_unit: "ug/m3" },
            { sensor_id: 202, external_sensor_id: "DEMO-S-PM10", station_id: 101, station_name: "Kadıköy Sahil İzleme (Demo)", pollutant_id: 2, pollutant_code: "PM10", pollutant_name: "Partikül Madde 10", default_unit: "ug/m3" },
            { sensor_id: 203, external_sensor_id: "DEMO-S-NO2", station_id: 101, station_name: "Kadıköy Sahil İzleme (Demo)", pollutant_id: 3, pollutant_code: "NO2", pollutant_name: "Azot Dioksit", default_unit: "ug/m3" },
            { sensor_id: 204, external_sensor_id: "DEMO-S-O3", station_id: 101, station_name: "Kadıköy Sahil İzleme (Demo)", pollutant_id: 4, pollutant_code: "O3", pollutant_name: "Ozon", default_unit: "ug/m3" },
            { sensor_id: 205, external_sensor_id: "DEMO-S-TRB-PM25", station_id: 102, station_name: "Ortahisar Merkez (Demo)", pollutant_id: 1, pollutant_code: "PM2.5", pollutant_name: "İnce Partikül Madde", default_unit: "ug/m3" },
            { sensor_id: 206, external_sensor_id: "DEMO-S-TRB-PM10", station_id: 102, station_name: "Ortahisar Merkez (Demo)", pollutant_id: 2, pollutant_code: "PM10", pollutant_name: "Partikül Madde 10", default_unit: "ug/m3" },
        ],
        measurements: [
            { measurement_id: 1, sensor_id: 201, measured_at: "2026-12-13 08:00:00", measurement_value: 18.4, unit: "ug/m3", source_identifier: "DEMO://201/08", source_type: "synthetic" },
            { measurement_id: 2, sensor_id: 201, measured_at: "2026-12-13 10:00:00", measurement_value: 24.1, unit: "ug/m3", source_identifier: "DEMO://201/10", source_type: "synthetic" },
            { measurement_id: 3, sensor_id: 201, measured_at: "2026-12-13 12:00:00", measurement_value: 38.7, unit: "ug/m3", source_identifier: "DEMO://201/12", source_type: "synthetic" },
            { measurement_id: 4, sensor_id: 202, measured_at: "2026-12-13 10:00:00", measurement_value: 46.2, unit: "ug/m3", source_identifier: "DEMO://202/10", source_type: "synthetic" },
            { measurement_id: 5, sensor_id: 202, measured_at: "2026-12-13 12:00:00", measurement_value: 54.9, unit: "ug/m3", source_identifier: "DEMO://202/12", source_type: "synthetic" },
            { measurement_id: 6, sensor_id: 203, measured_at: "2026-12-13 12:00:00", measurement_value: 41.0, unit: "ug/m3", source_identifier: "DEMO://203/12", source_type: "synthetic" },
            { measurement_id: 7, sensor_id: 204, measured_at: "2026-12-13 12:00:00", measurement_value: 62.5, unit: "ug/m3", source_identifier: "DEMO://204/12", source_type: "synthetic" },
            { measurement_id: 8, sensor_id: 205, measured_at: "2026-12-13 11:00:00", measurement_value: 14.2, unit: "ug/m3", source_identifier: "DEMO://205/11", source_type: "synthetic" },
            { measurement_id: 9, sensor_id: 206, measured_at: "2026-12-13 11:00:00", measurement_value: 29.8, unit: "ug/m3", source_identifier: "DEMO://206/11", source_type: "synthetic" },
        ],
        alarms: [
            { alarm_id: 901, measurement_id: 3, rule_id: 1, threshold_value: 35.0, created_at: "2026-12-13 12:01:00", status: "active", sensor_id: 201, measured_at: "2026-12-13 12:00:00", measurement_value: 38.7, unit: "ug/m3" },
            { alarm_id: 902, measurement_id: 5, rule_id: 2, threshold_value: 50.0, created_at: "2026-12-13 12:01:05", status: "acknowledged", sensor_id: 202, measured_at: "2026-12-13 12:00:00", measurement_value: 54.9, unit: "ug/m3" },
        ],
        importLogs: [
            { import_log_id: 1, source: "demo-seed", started_at: "2026-12-13 12:00:00", ended_at: "2026-12-13 12:00:01", status: "demo", record_count: 9, error_details: null },
        ],
    };

    function isDemoMode() {
        return localStorage.getItem(STORAGE_KEY) === "true";
    }

    function setDemoMode(enabled) {
        localStorage.setItem(STORAGE_KEY, enabled ? "true" : "false");
        updateModeUI();
    }

    function updateModeUI() {
        const badge = document.getElementById("global-mode-badge");
        const banner = document.getElementById("demo-warning-banner");
        const btn = document.getElementById("toggle-demo-btn");
        const demo = isDemoMode();

        if (badge) {
            badge.textContent = demo ? "DEMO VERİ MODU" : "CANLI BACKEND API";
            badge.className = `badge ${demo ? "badge-warning" : "badge-success"}`;
        }
        if (banner) banner.classList.toggle("hidden", !demo);
        if (btn) btn.textContent = demo ? "Canlı API'ye Dön" : "Demo Moduna Geç";
    }

    function toTimestamp(value) {
        if (!value) return 0;
        const str = String(value);
        const normalized = (str.includes("GMT") || str.includes("T")) ? str : str.replace(" ", "T");
        const ms = new Date(normalized).getTime();
        return Number.isNaN(ms) ? 0 : ms;
    }

    function formatDateTime(value) {
        if (!value) return "—";
        const ms = toTimestamp(value);
        if (!ms) return String(value);
        return new Date(ms).toLocaleString("tr-TR", {
            year: "numeric",
            month: "2-digit",
            day: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
        });
    }

    function formatSourceType(sourceType) {
        if (isDemoMode()) return { label: "Demo Örnek", css: "badge-warning" };
        if (sourceType === "openaq") return { label: "OpenAQ (Gerçek)", css: "badge-success" };
        if (sourceType === "synthetic") return { label: "Sentetik", css: "badge-info" };
        return { label: sourceType || "Bilinmiyor", css: "badge-neutral" };
    }

    async function request(url, options = {}) {
        const response = await fetch(url, {
            headers: { "Content-Type": "application/json", ...(options.headers || {}) },
            ...options,
        });
        const contentType = response.headers.get("content-type") || "";
        if (!contentType.includes("application/json")) {
            throw new Error(`Veritabanı veya backend bağlantısı kurulamadı (HTTP ${response.status}). Örnek verilerle incelemek için sağ üstten "Demo Moduna Geç" butonunu kullanın.`);
        }
        const payload = await response.json();
        if (!response.ok || !payload.success) {
            throw new Error(payload.error || `API Hatası (${response.status})`);
        }
        return payload.data;
    }

    function buildQuery(params) {
        const query = new URLSearchParams();
        Object.entries(params || {}).forEach(([k, v]) => {
            if (v !== undefined && v !== null && v !== "") query.append(k, v);
        });
        const str = query.toString();
        return str ? `?${str}` : "";
    }

    async function getStations() {
        if (isDemoMode()) return [...DEMO_DATA.stations];
        return request(ENDPOINTS.stations);
    }

    async function getSensors(filters = {}) {
        if (isDemoMode()) {
            return DEMO_DATA.sensors.filter((s) => {
                if (filters.station_id && Number(s.station_id) !== Number(filters.station_id)) return false;
                if (filters.pollutant_id && Number(s.pollutant_id) !== Number(filters.pollutant_id)) return false;
                return true;
            });
        }
        return request(`${ENDPOINTS.sensors}${buildQuery(filters)}`);
    }

    async function getMeasurements(filters = {}) {
        if (isDemoMode()) {
            return DEMO_DATA.measurements
                .filter((m) => {
                    if (filters.sensor_id && Number(m.sensor_id) !== Number(filters.sensor_id)) return false;
                    if (filters.source_type && m.source_type !== filters.source_type) return false;
                    if (filters.start_at && toTimestamp(m.measured_at) < toTimestamp(filters.start_at)) return false;
                    if (filters.end_at && toTimestamp(m.measured_at) > toTimestamp(filters.end_at)) return false;
                    return true;
                })
                .sort((a, b) => toTimestamp(b.measured_at) - toTimestamp(a.measured_at));
        }
        return request(`${ENDPOINTS.measurements}${buildQuery(filters)}`);
    }

    async function getAlarms(status = "") {
        if (isDemoMode()) {
            return DEMO_DATA.alarms.filter((a) => !status || a.status === status);
        }
        return request(`${ENDPOINTS.alarms}${buildQuery({ status })}`);
    }

    async function updateAlarmStatus(alarmId, status) {
        if (isDemoMode()) {
            throw new Error("Demo modunda veritabanı değişikliği yapılmaz.");
        }
        return request(ENDPOINTS.alarmStatus(alarmId), {
            method: "PATCH",
            body: JSON.stringify({ status }),
        });
    }

    async function getImportLogs() {
        if (isDemoMode()) return [...DEMO_DATA.importLogs];
        return request(ENDPOINTS.importLogs);
    }

    document.addEventListener("DOMContentLoaded", () => {
        updateModeUI();
        document.getElementById("toggle-demo-btn")?.addEventListener("click", () => {
            setDemoMode(!isDemoMode());
            window.location.reload();
        });
    });

    return {
        ENDPOINTS,
        isDemoMode,
        setDemoMode,
        toTimestamp,
        formatDateTime,
        formatSourceType,
        getStations,
        getSensors,
        getMeasurements,
        getAlarms,
        updateAlarmStatus,
        getImportLogs,
    };
})();