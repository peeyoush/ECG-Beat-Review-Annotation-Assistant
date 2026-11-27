import { useEffect, useMemo, useState } from "react";
import { Clock3, AlertTriangle, CheckCircle2 } from "lucide-react";
import { getBeatClassStyle } from "../../constants/beatClasses.js";
import BeatFilters from "../review/BeatFilters.jsx";

function getBeatStatus(beat) {
    if (!beat.scored) {
        return { label: "Unscored", className: "beat-status-pending" };
    }

    if (beat.reviewed && beat.label_source === "human") {
        return { label: "Corrected", className: "beat-status-corrected" };
    }

    if (beat.reviewed) {
        return { label: "Reviewed", className: "beat-status-reviewed" };
    }

    if (beat.low_confidence) {
        return { label: "Review flag", className: "beat-status-flagged" };
    }

    return { label: "Pending", className: "beat-status-pending" };
}

function BeatTable({ beats, total, selectedBeatId, onSelectBeat, windowStart, windowEnd }) {
    const [classFilter, setClassFilter] = useState("all");
    const [statusFilter, setStatusFilter] = useState("all");
    const [sortOrder, setSortOrder] = useState("time");

    const filteredBeats = useMemo(() => {
        const result = beats.filter((beat) => {
            if (classFilter === "unscored" && beat.scored) {
                return false;
            }

            if (classFilter !== "all" && classFilter !== "unscored" && beat.model_label !== classFilter) {
                return false;
            }

            if (statusFilter === "needs-review" && (!beat.scored || beat.reviewed)) {
                return false;
            }

            if (statusFilter === "reviewed" && !beat.reviewed) {
                return false;
            }

            if (statusFilter === "flagged" && !beat.low_confidence) {
                return false;
            }

            if (statusFilter === "corrected" && beat.label_source !== "human") {
                return false;
            }

            if (statusFilter === "unscored" && beat.scored) {
                return false;
            }

            return true;
        });

        result.sort((first, second) => {
            if (sortOrder === "confidence_asc") {
                return (first.confidence ?? Infinity) - (second.confidence ?? Infinity);
            }

            if (sortOrder === "confidence_desc") {
                if (first.confidence == null) return 1;
                if (second.confidence == null) return -1;
                return second.confidence - first.confidence;
            }

            return first.time_sec - second.time_sec;
        });

        return result;
    }, [beats, classFilter, statusFilter, sortOrder]);

    useEffect(() => {
        if (filteredBeats.length === 0) {
            if (selectedBeatId !== null) {
                onSelectBeat(null);
            }
            return;
        }

        const selectedIsVisible = filteredBeats.some((beat) => beat.beat_id === selectedBeatId);
        if (!selectedIsVisible) {
            onSelectBeat(filteredBeats[0].beat_id);
        }
    }, [filteredBeats, selectedBeatId, onSelectBeat]);

    return (
        <section className="results-card beat-table-card">
            <div className="results-card-heading beat-table-heading">
                <div>
                    <h2>Beat predictions and review</h2>
                    <p>{filteredBeats.length} shown · {total} total beats from {windowStart.toFixed(1)}s to {windowEnd.toFixed(1)}s</p>
                </div>
                <span className="results-read-only-tag">Human review enabled</span>
            </div>

            <BeatFilters
                classFilter={classFilter}
                statusFilter={statusFilter}
                sortOrder={sortOrder}
                onClassChange={setClassFilter}
                onStatusChange={setStatusFilter}
                onSortChange={setSortOrder}
            />

            <div className="beat-table-scroll">
                <table className="results-beat-table">
                    <thead>
                        <tr>
                            <th>Beat</th>
                            <th>Sample</th>
                            <th>Time</th>
                            <th>Model</th>
                            <th>Final label</th>
                            <th>Confidence</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
                        {filteredBeats.length > 0 ? filteredBeats.map((beat) => {
                            const modelStyle = getBeatClassStyle(beat.model_label);
                            const finalStyle = getBeatClassStyle(beat.final_label);
                            const status = getBeatStatus(beat);
                            const isSelected = beat.beat_id === selectedBeatId;

                            return (
                                <tr
                                    key={beat.beat_id}
                                    className={isSelected ? "selected-beat-row" : ""}
                                    onClick={() => onSelectBeat(beat.beat_id)}
                                    tabIndex={0}
                                    onKeyDown={(event) => {
                                        if (event.key === "Enter" || event.key === " ") {
                                            event.preventDefault();
                                            onSelectBeat(beat.beat_id);
                                        }
                                    }}
                                >
                                    <td>#{beat.beat_id + 1}</td>
                                    <td>{beat.sample_index}</td>
                                    <td>{beat.time_sec.toFixed(3)} s</td>
                                    <td>
                                        {beat.model_label ? (
                                            <span className="beat-class-chip" style={{ color: modelStyle.color, background: modelStyle.background }}>
                                                {beat.model_label}
                                            </span>
                                        ) : <span className="beat-empty-label">Unscored</span>}
                                    </td>
                                    <td>
                                        {beat.final_label ? (
                                            <span className="beat-final-label-chip" style={{ color: finalStyle.color, background: finalStyle.background }}>
                                                {beat.final_label}
                                            </span>
                                        ) : <span className="beat-final-label-muted">—</span>}
                                    </td>
                                    <td>{beat.confidence == null ? "—" : (beat.confidence * 100).toFixed(1) + "%"}</td>
                                    <td>
                                        <span className={status.className}>
                                            {beat.reviewed && beat.label_source !== "human" ? <CheckCircle2 size={14} /> : null}
                                            {beat.reviewed && beat.label_source === "human" ? <CheckCircle2 size={14} /> : null}
                                            {!beat.reviewed && beat.low_confidence ? <AlertTriangle size={14} /> : null}
                                            {!beat.reviewed && !beat.low_confidence && beat.scored ? <Clock3 size={14} /> : null}
                                            {status.label}
                                        </span>
                                    </td>
                                </tr>
                            );
                        }) : (
                            <tr>
                                <td colSpan="7" className="beat-table-empty">No beats match these filters in the current time window.</td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
            {total > beats.length && (
                <p className="beat-table-note">
                    Showing {beats.length} of {total} beats in this time window. Narrow the time window to view a smaller segment.
                </p>
            )}
        </section>
    );
}

export default BeatTable;
