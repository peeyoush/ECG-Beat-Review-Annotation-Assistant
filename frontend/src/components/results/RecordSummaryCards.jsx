import { Activity, Clock3, HeartPulse, ListChecks } from "lucide-react";

function formatDuration(seconds) {
    if (!Number.isFinite(seconds)) {
        return "—";
    }

    if (seconds < 60) {
        return `${seconds.toFixed(1)} s`;
    }

    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.round(seconds % 60);
    return `${minutes}m ${remainingSeconds}s`;
}

function RecordSummaryCards({ record }) {
    const reviewed = record.review_progress?.reviewed ?? 0;
    const reviewTotal = record.review_progress?.total ?? record.n_beats ?? 0;

    const cards = [
        { label: "Duration", value: formatDuration(record.duration_sec), icon: Clock3 },
        { label: "Total beats", value: record.n_beats ?? "—", icon: Activity },
        { label: "Scored beats", value: record.n_beats_scored ?? "—", icon: ListChecks },
        {
            label: "Mean heart rate",
            value: record.mean_heart_rate_bpm == null
                ? "—"
                : `${record.mean_heart_rate_bpm.toFixed(0)} BPM`,
            icon: HeartPulse,
        },
    ];

    return (
        <>
            <div className="results-summary-grid">
                {cards.map((card) => {
                    const Icon = card.icon;

                    return (
                        <article className="results-summary-card" key={card.label}>
                            <span className="results-summary-icon"><Icon size={21} /></span>
                            <div>
                                <span>{card.label}</span>
                                <strong>{card.value}</strong>
                            </div>
                        </article>
                    );
                })}
            </div>
            <div className="results-review-progress">
                <div>
                    <strong>Review progress</strong>
                    <span>{reviewed} of {reviewTotal} beats reviewed</span>
                </div>
                <div className="results-progress-track">
                    <span style={{ width: `${reviewTotal > 0 ? Math.min(100, (reviewed / reviewTotal) * 100) : 0}%` }} />
                </div>
            </div>
        </>
    );
}

export default RecordSummaryCards;
