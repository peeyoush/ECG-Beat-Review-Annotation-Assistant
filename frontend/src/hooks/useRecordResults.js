import { useEffect, useState } from "react";
import {
    getRecord,
    getSignalWindow,
    getBeatList,
    getTimeline,
    updateBeat,
} from "../services/resultService.js";
import { getApiErrorMessage } from "../services/apiRequest.js";

const MAX_SIGNAL_WINDOW_SECONDS = 120;

async function fetchRecordWindow(recordId, durationSeconds, requestedStart) {
    const maximumStart = Math.max(0, durationSeconds - 0.001);
    const startSec = Math.min(Math.max(0, requestedStart), maximumStart);
    const endSec = Math.min(startSec + MAX_SIGNAL_WINDOW_SECONDS, durationSeconds);

    if (endSec <= startSec) {
        return {
            startSec,
            endSec,
            signal: null,
            beatResponse: { items: [], total: 0, offset: 0, limit: 1000 },
        };
    }

    const [signal, beatResponse] = await Promise.all([
        getSignalWindow(recordId, startSec, endSec, 4000),
        getBeatList(recordId, startSec, endSec, 1000),
    ]);

    return { startSec, endSec, signal, beatResponse };
}

function useRecordResults(recordId) {
    const [record, setRecord] = useState(null);
    const [signal, setSignal] = useState(null);
    const [beatResponse, setBeatResponse] = useState(null);
    const [timeline, setTimeline] = useState(null);
    const [windowStart, setWindowStart] = useState(0);
    const [windowEnd, setWindowEnd] = useState(0);
    const [isLoading, setIsLoading] = useState(true);
    const [isWindowLoading, setIsWindowLoading] = useState(false);
    const [error, setError] = useState("");

    useEffect(() => {
        let isActive = true;

        async function loadRecord() {
            setIsLoading(true);
            setError("");
            setRecord(null);
            setSignal(null);
            setBeatResponse(null);
            setTimeline(null);
            setWindowStart(0);
            setWindowEnd(0);

            try {
                const recordData = await getRecord(recordId);

                if (!isActive) {
                    return;
                }

                setRecord(recordData);

                const timelineRequest = getTimeline(recordId).catch(() => null);
                const windowData = await fetchRecordWindow(
                    recordId,
                    recordData.duration_sec,
                    0
                );
                const timelineData = await timelineRequest;

                if (!isActive) {
                    return;
                }

                setSignal(windowData.signal);
                setBeatResponse(windowData.beatResponse);
                setWindowStart(windowData.startSec);
                setWindowEnd(windowData.endSec);
                setTimeline(timelineData);
            } catch (requestError) {
                if (isActive) {
                    setError(getApiErrorMessage(requestError, "Could not load this ECG record."));
                }
            } finally {
                if (isActive) {
                    setIsLoading(false);
                }
            }
        }

        loadRecord();

        return () => {
            isActive = false;
        };
    }, [recordId]);

    async function loadWindow(requestedStart) {
        if (!record) {
            return;
        }

        setIsWindowLoading(true);
        setError("");

        try {
            const windowData = await fetchRecordWindow(
                recordId,
                record.duration_sec,
                requestedStart
            );

            setSignal(windowData.signal);
            setBeatResponse(windowData.beatResponse);
            setWindowStart(windowData.startSec);
            setWindowEnd(windowData.endSec);
        } catch (requestError) {
            setError(getApiErrorMessage(requestError, "Could not load the selected ECG time window."));
        } finally {
            setIsWindowLoading(false);
        }
    }

    async function saveBeatReview(beatId, payload) {
        const updatedBeat = await updateBeat(recordId, beatId, payload);

        setBeatResponse((currentResponse) => {
            if (!currentResponse) {
                return currentResponse;
            }

            return {
                ...currentResponse,
                items: currentResponse.items.map((item) => (
                    item.beat_id === beatId ? updatedBeat : item
                )),
            };
        });

        const [recordData, timelineData] = await Promise.all([
            getRecord(recordId).catch(() => null),
            getTimeline(recordId).catch(() => null),
        ]);

        if (recordData) {
            setRecord(recordData);
        }

        if (timelineData) {
            setTimeline(timelineData);
        }

        return updatedBeat;
    }

    return {
        record,
        signal,
        beatResponse,
        timeline,
        windowStart,
        windowEnd,
        isLoading,
        isWindowLoading,
        error,
        loadWindow,
        saveBeatReview,
    };
}

export default useRecordResults;
