import { useEffect, useMemo, useState } from "react";
import { AlertCircle, CheckCircle2, ChevronLeft, ChevronRight, RotateCcw, Save, SkipForward } from "lucide-react";
import { getBeatClassStyle } from "../../constants/beatClasses.js";

const BEAT_LABELS = ["N", "S", "V", "F", "Q"];

function BeatReviewControls({ beat, beats, onSelectBeat, onSaveReview }) {
    const [draftLabel, setDraftLabel] = useState(beat?.final_label ?? beat?.model_label ?? "");
    const [isSaving, setIsSaving] = useState(false);
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");

    useEffect(() => {
        setDraftLabel(beat?.final_label ?? beat?.model_label ?? "");
        setError("");
        setSuccess("");
    }, [beat?.beat_id, beat?.final_label, beat?.model_label, beat?.reviewed]);

    const scoredBeats = useMemo(
        () => beats.filter((item) => item.scored && item.model_label),
        [beats]
    );

    if (!beat) {
        return (
            <section className="results-card review-controls-card review-controls-empty">
                <h2>Human review</h2>
                <p>Select a scored beat from the table or waveform to review its annotation.</p>
            </section>
        );
    }

    const currentIndex = scoredBeats.findIndex((item) => item.beat_id === beat.beat_id);
    const previousBeat = currentIndex > 0 ? scoredBeats[currentIndex - 1] : null;
    const nextBeat = currentIndex >= 0 && currentIndex < scoredBeats.length - 1
        ? scoredBeats[currentIndex + 1]
        : null;
    const nextUnreviewedBeat = scoredBeats
        .filter((item) => !item.reviewed && item.beat_id !== beat.beat_id)
        .sort((first, second) => {
            const flagDifference = Number(Boolean(second.low_confidence)) - Number(Boolean(first.low_confidence));
            if (flagDifference !== 0) {
                return flagDifference;
            }

            return (first.confidence ?? Infinity) - (second.confidence ?? Infinity);
        })[0] || null;

    const canEdit = beat.scored && Boolean(beat.model_label);
    const originalLabel = beat.model_label;
    const currentFinalLabel = beat.final_label ?? "";
    const hasLabelChanged = draftLabel !== currentFinalLabel;
    const canSave = canEdit && Boolean(draftLabel) && (hasLabelChanged || !beat.reviewed);
    const canReset = canEdit && (currentFinalLabel !== originalLabel || beat.reviewed);
    const selectedStyle = getBeatClassStyle(originalLabel);

    async function submitReview(payload, message) {
        setIsSaving(true);
        setError("");
        setSuccess("");

        try {
            await onSaveReview(beat.beat_id, payload);
            setSuccess(message);
        } catch (requestError) {
            setError(requestError.message || "The annotation could not be saved. Please try again.");
        } finally {
            setIsSaving(false);
        }
    }

    function handleSaveReview() {
        return submitReview(
            { final_label: draftLabel, reviewed: true },
            "Human review saved successfully."
        );
    }

    function handleMarkReviewed() {
        return submitReview(
            { reviewed: true },
            "Beat marked as reviewed."
        );
    }

    function handleResetToModel() {
        setDraftLabel(originalLabel);
        return submitReview(
            { final_label: originalLabel, reviewed: false },
            "Original model label restored."
        );
    }

    return (
        <section className="results-card review-controls-card">
            <div className="results-card-heading review-controls-heading">
                <div>
                    <h2>Human review</h2>
                    <p>Beat #{beat.beat_id + 1} · {beat.reviewed ? "Reviewed" : "Awaiting review"}</p>
                </div>
                {beat.reviewed ? (
                    <span className="review-state-badge review-state-done"><CheckCircle2 size={14} /> Reviewed</span>
                ) : (
                    <span className="review-state-badge review-state-pending">Pending</span>
                )}
            </div>

            <div className="review-label-comparison">
                <div>
                    <span>Model prediction</span>
                    <strong className="beat-class-chip" style={{ color: selectedStyle.color, background: selectedStyle.background }}>
                        {originalLabel || "—"}
                    </strong>
                </div>
                <div>
                    <span>Current final label</span>
                    <strong>{currentFinalLabel || "Not assigned"}</strong>
                </div>
                <div>
                    <span>Confidence</span>
                    <strong>{beat.confidence == null ? "—" : (beat.confidence * 100).toFixed(1) + "%"}</strong>
                </div>
            </div>

            {beat.low_confidence && (
                <div className="review-guidance review-guidance-warning">
                    <AlertCircle size={16} />
                    <span>This beat was flagged for confidence-based review.</span>
                </div>
            )}

            {beat.support_level === "unsupported" && (
                <div className="review-guidance review-guidance-warning">
                    <AlertCircle size={16} />
                    <span>This class is marked unsupported by the model's reliability policy and requires careful human review.</span>
                </div>
            )}

            {!canEdit ? (
                <div className="review-guidance review-guidance-muted">
                    <AlertCircle size={16} />
                    <span>This beat does not have a complete 201-sample window. It cannot receive a model-review label.</span>
                </div>
            ) : (
                <>
                    <label className="review-label-field">
                        <span>Final annotation</span>
                        <select
                            value={draftLabel}
                            onChange={(event) => {
                                setDraftLabel(event.target.value);
                                setError("");
                                setSuccess("");
                            }}
                            disabled={isSaving}
                        >
                            {BEAT_LABELS.map((label) => (
                                <option key={label} value={label}>{label} · {getBeatClassStyle(label).name}</option>
                            ))}
                        </select>
                    </label>

                    <p className="review-helper-text">
                        Your final annotation is stored separately. The original model prediction is never overwritten.
                    </p>

                    <div className="review-action-buttons">
                        <button type="button" className="review-save-button" onClick={handleSaveReview} disabled={!canSave || isSaving}>
                            <Save size={16} />
                            {isSaving ? "Saving..." : "Save review"}
                        </button>
                        <button
                            type="button"
                            className="review-secondary-button"
                            onClick={handleMarkReviewed}
                            disabled={!canEdit || beat.reviewed || hasLabelChanged || isSaving}
                        >
                            <CheckCircle2 size={16} /> Mark reviewed
                        </button>
                    </div>

                    <button
                        type="button"
                        className="review-reset-button"
                        onClick={handleResetToModel}
                        disabled={!canReset || isSaving}
                    >
                        <RotateCcw size={15} /> Reset to model prediction and mark unreviewed
                    </button>
                </>
            )}

            {error && <p className="review-feedback review-feedback-error" role="alert">{error}</p>}
            {success && <p className="review-feedback review-feedback-success" role="status">{success}</p>}

            <div className="review-navigation">
                <button type="button" onClick={() => onSelectBeat(previousBeat.beat_id)} disabled={!previousBeat || isSaving}>
                    <ChevronLeft size={16} /> Previous
                </button>
                <button type="button" onClick={() => onSelectBeat(nextBeat.beat_id)} disabled={!nextBeat || isSaving}>
                    Next <ChevronRight size={16} />
                </button>
            </div>

            <button
                type="button"
                className="review-next-pending-button"
                onClick={() => onSelectBeat(nextUnreviewedBeat.beat_id)}
                disabled={!nextUnreviewedBeat || isSaving}
            >
                <SkipForward size={16} />
                {nextUnreviewedBeat ? "Next unreviewed beat (lowest confidence first)" : "No unreviewed scored beats in this window"}
            </button>

            <p className="review-disclaimer">For educational and annotation assistance only. Human reviewers remain responsible for final labels.</p>
        </section>
    );
}

export default BeatReviewControls;
