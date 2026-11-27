import { requestJson } from "./apiRequest.js";

async function getRecord(recordId) {
    return requestJson(`/records/${encodeURIComponent(recordId)}`);
}

async function getSignalWindow(recordId, startSec, endSec, maxPoints = 4000) {
    const params = new URLSearchParams({
        start_sec: String(startSec),
        end_sec: String(endSec),
        max_points: String(maxPoints),
    });

    return requestJson(`/records/${encodeURIComponent(recordId)}/signal?${params}`);
}

async function getBeatList(recordId, startSec, endSec, limit = 1000) {
    const params = new URLSearchParams({
        offset: "0",
        limit: String(limit),
        sort: "time",
        start_sec: String(startSec),
        end_sec: String(endSec),
    });

    return requestJson(`/records/${encodeURIComponent(recordId)}/beats?${params}`);
}

async function getTimeline(recordId) {
    return requestJson(`/records/${encodeURIComponent(recordId)}/timeline`);
}

async function updateBeat(recordId, beatId, payload) {
    return requestJson("/records/" + encodeURIComponent(recordId) + "/beats/" + beatId, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
}

export { getRecord, getSignalWindow, getBeatList, getTimeline, updateBeat };
