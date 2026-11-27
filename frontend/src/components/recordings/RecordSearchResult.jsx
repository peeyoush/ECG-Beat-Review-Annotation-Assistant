import { Activity, CalendarClock, CheckCircle2, Clock3, ExternalLink, HeartPulse, Layers3 } from "lucide-react";
import { Link } from "react-router-dom";

function formatDuration(seconds) {
    if (!Number.isFinite(seconds)) {
        return "—";
    }

    if (seconds < 60) {
        return seconds.toFixed(1) + " s";
    }

    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.round(seconds % 60);
    return minutes + "m " + remainingSeconds + "s";
}

function formatDate(value) {
    if (!value) {
        return "Not available";
    }

    const date = new Date(value);
    if (Number.isNaN(date.getTime())) {
        return "Not available";
    }

    return new Intl.DateTimeFormat(undefined, {
        dateStyle: "medium",
        timeStyle: "short",
    }).format(date);
}

function RecordSearchResult({ record }) {
    const review = record.review_progress || {};
    const reviewed = Number(review.reviewed) || 0;
    const reviewTotal = Number(review.total ?? record.n_beats) || 0;
    const corrected = Number(review.corrected) || 0;
    const reviewPercent = reviewTotal > 0
        ? Math.min(100, Math.round((reviewed / reviewTotal) * 100))
        : 0;

    const summaryItems = [
        { label: "Duration", value: formatDuration(record.duration_sec), icon: Clock3 },
        { label: "Total beats", value: record.n_beats ?? "—", icon: Activity },
        { label: "Scored beats", value: record.n_beats_scored ?? "—", icon: Layers3 },
        {
            label: "Mean heart rate",
            value: record.mean_heart_rate_bpm == null
                ? "—"
                : Math.round(record.mean_heart_rate_bpm) + " BPM",
            icon: HeartPulse,
        },
    ];

    return (
        <section className="record-search-result" aria-live="polite">
            <div className="record-search-result-heading">
                <div className="record-search-result-title">
                    <span className="record-result-success-icon"><CheckCircle2 size={20} /></span>
                    <div>
                        <span className="recordings-eyebrow">RECORDING FOUND</span>
                        <h2>{record.display_name || "ECG recording"}</h2>
                    </div>
                </div>
                <span className="record-result-format">{String(record.source_format || "record").toUpperCase()} RECORD</span>
            </div>

            <div className="record-result-id-block">
                <span>Record ID</span>
                <code>{record.record_id}</code>
            </div>

            <div className="record-result-summary-grid">
                {summaryItems.map((item) => {
                    const Icon = item.icon;
                    return (
                        <article className="record-result-summary-item" key={item.label}>
                            <span className="record-result-summary-icon"><Icon size={19} /></span>
                            <div>
                                <span>{item.label}</span>
                                <strong>{item.value}</strong>
                            </div>
                        </article>
                    );
                })}
            </div>

            <div className="record-result-metadata">
                <div>
                    <span>Lead used</span>
                    <strong>{record.lead_used || "Not available"}</strong>
                </div>
                <div>
                    <span>Sampling rate</span>
                    <strong>{record.model_sampling_rate_hz || 360} Hz</strong>
                </div>
                <div>
                    <span>Created</span>
                    <strong><CalendarClock size={14} /> {formatDate(record.created_at)}</strong>
                </div>
            </div>

            <div className="record-result-review">
                <div className="record-result-review-heading">
                    <div>
                        <strong>Review progress</strong>
                        <span>{reviewed} of {reviewTotal} beats reviewed</span>
                    </div>
                    <strong>{reviewPercent}%</strong>
                </div>
                <div
                    className="record-result-progress-track"
                    role="progressbar"
                    aria-label="Beat review progress"
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-valuenow={reviewPercent}
                >
                    <span style={{ width: reviewPercent + "%" }} />
                </div>
                <p>{corrected} beat(s) corrected by human review.</p>
            </div>

            <div className="record-result-actions">
                <Link to={"/recordings/" + encodeURIComponent(record.record_id)} className="record-view-results-button">
                    View full results <ExternalLink size={17} />
                </Link>
            </div>
        </section>
    );
}

export default RecordSearchResult;
