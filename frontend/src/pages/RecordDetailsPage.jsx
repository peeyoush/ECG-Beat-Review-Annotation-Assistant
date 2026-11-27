import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { AlertCircle, RefreshCw } from "lucide-react";
import useRecordResults from "../hooks/useRecordResults.js";
import RecordHeader from "../components/results/RecordHeader.jsx";
import RecordSummaryCards from "../components/results/RecordSummaryCards.jsx";
import ClassDistributionPanel from "../components/results/ClassDistributionPanel.jsx";
import WindowControls from "../components/results/WindowControls.jsx";
const SignalChart = lazy(() => import("../components/results/SignalChart.jsx"));
import TimelineStrip from "../components/results/TimelineStrip.jsx";
import BeatTable from "../components/results/BeatTable.jsx";
import BeatDetailPanel from "../components/results/BeatDetailPanel.jsx";
import BeatReviewControls from "../components/review/BeatReviewControls.jsx";
import ExportPanel from "../components/export/ExportPanel.jsx";
import "../components/results/results.css";
import "../components/review/review.css";

function RecordDetailsPage() {
    const { recordId } = useParams();
    const {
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
    } = useRecordResults(recordId);
    const [selectedBeatId, setSelectedBeatId] = useState(null);

    const beats = beatResponse?.items || [];
    const selectedBeat = useMemo(
        () => beats.find((beat) => beat.beat_id === selectedBeatId) || null,
        [beats, selectedBeatId]
    );

    useEffect(() => {
        if (beats.length === 0) {
            setSelectedBeatId(null);
            return;
        }

        const selectedStillVisible = beats.some((beat) => beat.beat_id === selectedBeatId);

        if (!selectedStillVisible) {
            const firstScoredBeat = beats.find((beat) => beat.scored);
            setSelectedBeatId(firstScoredBeat?.beat_id ?? beats[0].beat_id);
        }
    }, [beats, selectedBeatId]);

    if (isLoading) {
        return (
            <main className="results-page results-state-page">
                <RefreshCw className="spin-icon" size={25} />
                <h1>Loading ECG results</h1>
                <p>Retrieving the recording, signal and beat predictions.</p>
            </main>
        );
    }

    if (error && !record) {
        return (
            <main className="results-page results-state-page">
                <AlertCircle size={28} />
                <h1>Could not load this recording</h1>
                <p>{error}</p>
                <Link to="/classification" className="results-primary-link">Upload a new recording</Link>
            </main>
        );
    }

    if (!record) {
        return null;
    }

    return (
        <main className="results-page">
            <RecordHeader record={record} />

            {record.model_is_stub && (
                <div className="results-warning-banner">
                    <AlertCircle size={18} />
                    This record was processed using a stub model, not the frozen trained model.
                </div>
            )}

            <RecordSummaryCards record={record} />

            <section className="results-card signal-results-card">
                <div className="results-card-heading signal-card-heading">
                    <div>
                        <h2>ECG waveform</h2>
                        <p>{record.lead_used} lead · {record.model_sampling_rate_hz} Hz · {signal?.n_points ?? 0} plotted points</p>
                    </div>
                    <span className="signal-window-tag">{signal?.downsampled ? "Downsampled view" : "Signal view"}</span>
                </div>

                <WindowControls
                    duration={record.duration_sec}
                    windowStart={windowStart}
                    windowEnd={windowEnd}
                    isLoading={isWindowLoading}
                    onLoadWindow={loadWindow}
                />

                {error && <p className="results-inline-error">{error}</p>}
                <Suspense fallback={<div className="signal-chart-loading" role="status">Loading interactive ECG chart...</div>}>
                    <SignalChart
                        signal={signal}
                        beats={beats}
                        selectedBeatId={selectedBeatId}
                        onSelectBeat={setSelectedBeatId}
                    />
                </Suspense>
                <div className="signal-chart-footer">
                    <span><i className="signal-legend-line" /> ECG signal</span>
                    <span>Colored markers represent the model-predicted beat class. Select a marker to inspect that beat.</span>
                </div>
            </section>

            <TimelineStrip
                timeline={timeline}
                windowStart={windowStart}
                windowEnd={windowEnd}
                onSelectWindow={loadWindow}
            />

            <div className="results-lower-grid">
                <div className="results-main-column">
                    <BeatTable
                        beats={beats}
                        total={beatResponse?.total ?? 0}
                        selectedBeatId={selectedBeatId}
                        onSelectBeat={setSelectedBeatId}
                        windowStart={windowStart}
                        windowEnd={windowEnd}
                    />
                    <ClassDistributionPanel counts={record.class_counts_predicted} />
                </div>
                <aside className="results-side-column">
                    <BeatDetailPanel
                        recordId={recordId}
                        duration={record.duration_sec}
                        beat={selectedBeat}
                    />
                    <BeatReviewControls
                        beat={selectedBeat}
                        beats={beats}
                        onSelectBeat={setSelectedBeatId}
                        onSaveReview={saveBeatReview}
                    />
                </aside>
            </div>

            <ExportPanel recordId={recordId} />

            <p className="results-disclaimer">
                Research and educational use only. This application is not intended for clinical diagnosis or medical decision-making.
            </p>
        </main>
    );
}

export default RecordDetailsPage;
