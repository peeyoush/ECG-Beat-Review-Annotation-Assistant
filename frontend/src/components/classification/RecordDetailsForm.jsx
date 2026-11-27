import { Info } from "lucide-react";

function RecordDetailsForm({ values, onFieldChange }) {
    return (
        <section className="record-details-section">
            <div className="classification-section-heading">
                <span className="section-number">02</span>
                <div>
                    <h2>Recording details</h2>
                    <p>Provide the signal metadata used during processing.</p>
                </div>
            </div>

            <div className="record-details-grid">
                <label className="form-field">
                    <span>Recording name <small>(optional)</small></span>
                    <input
                        type="text"
                        value={values.displayName}
                        maxLength={160}
                        placeholder="e.g. demo_mixed"
                        onChange={(event) => onFieldChange("displayName", event.target.value)}
                    />
                </label>

                <label className="form-field">
                    <span>Lead name</span>
                    <input
                        type="text"
                        value={values.leadName}
                        placeholder="MLII"
                        onChange={(event) => onFieldChange("leadName", event.target.value)}
                        required
                    />
                    <small>Must match a numeric column in your CSV. The model was trained using MLII.</small>
                </label>

                <label className="form-field">
                    <span>Sampling frequency (Hz)</span>
                    <input
                        type="number"
                        min="0.001"
                        step="any"
                        value={values.samplingRateHz}
                        onChange={(event) => onFieldChange("samplingRateHz", event.target.value)}
                        required
                    />
                    <small>The model uses 360 Hz. Other valid rates are resampled by the backend.</small>
                </label>
            </div>

            <label className="unvalidated-lead-option">
                <input
                    type="checkbox"
                    checked={values.allowUnvalidatedLead}
                    onChange={(event) => onFieldChange("allowUnvalidatedLead", event.target.checked)}
                />
                <span>
                    <strong>Allow an unvalidated lead</strong>
                    <small>Only enable this when you understand that the lead is not validated as MLII / Lead-II-like.</small>
                </span>
            </label>

            <div className="sampling-info-note">
                <Info size={17} />
                <p>Use the actual sampling frequency of the uploaded signal, not the model's 360 Hz rate unless they are the same.</p>
            </div>
        </section>
    );
}

export default RecordDetailsForm;
