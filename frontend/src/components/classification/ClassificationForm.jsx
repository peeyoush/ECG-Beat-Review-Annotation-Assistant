import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { AlertCircle, ArrowRight, CheckCircle2, Clipboard, LoaderCircle, RotateCcw, UploadCloud } from "lucide-react";
import FileUploadField from "./FileUploadField.jsx";
import RecordDetailsForm from "./RecordDetailsForm.jsx";
import { createRecord } from "../../services/recordService.js";
import { getApiErrorMessage } from "../../services/apiRequest.js";

function ClassificationForm() {
    const navigate = useNavigate();
    const [signalFile, setSignalFile] = useState(null);
    const [annotationFile, setAnnotationFile] = useState(null);
    const [values, setValues] = useState({
        displayName: "",
        leadName: "MLII",
        samplingRateHz: "360",
        allowUnvalidatedLead: false,
    });
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState(null);
    const [createdRecord, setCreatedRecord] = useState(null);
    const [copied, setCopied] = useState(false);
    const [fileInputVersion, setFileInputVersion] = useState(0);

    function updateField(fieldName, value) {
        setValues((currentValues) => ({ ...currentValues, [fieldName]: value }));
    }

    function validateForm() {
        if (!signalFile) {
            return "Please select the ECG signal CSV file.";
        }

        if (!signalFile.name.toLowerCase().endsWith(".csv")) {
            return "The ECG signal file must have a .csv extension.";
        }

        if (!annotationFile) {
            return "Please select the matching annotation text file.";
        }

        if (!annotationFile.name.toLowerCase().endsWith(".txt")) {
            return "The annotation file must have a .txt extension.";
        }

        if (signalFile.size + annotationFile.size > 100 * 1024 * 1024) {
            return "The combined upload is larger than the backend limit of 100 MB.";
        }

        if (!values.leadName.trim()) {
            return "Enter the lead name used as the signal column in your CSV.";
        }

        const samplingRate = Number(values.samplingRateHz);
        if (!Number.isFinite(samplingRate) || samplingRate <= 0) {
            return "Enter a valid positive sampling frequency.";
        }

        return "";
    }

    async function handleSubmit(event) {
        event.preventDefault();
        setError(null);
        setCreatedRecord(null);

        const validationMessage = validateForm();
        if (validationMessage) {
            setError({ message: validationMessage });
            return;
        }

        setIsSubmitting(true);

        try {
            const record = await createRecord({
                signalFile,
                annotationFile,
                displayName: values.displayName,
                leadName: values.leadName,
                samplingRateHz: values.samplingRateHz,
                allowUnvalidatedLead: values.allowUnvalidatedLead,
            });

            setCreatedRecord(record);
        } catch (requestError) {
            setError(requestError);
        } finally {
            setIsSubmitting(false);
        }
    }

    async function copyRecordId() {
        if (!createdRecord?.record_id || !navigator.clipboard) {
            return;
        }

        try {
            await navigator.clipboard.writeText(createdRecord.record_id);
            setCopied(true);
            window.setTimeout(() => setCopied(false), 1800);
        } catch {
            setCopied(false);
        }
    }

    function resetForm() {
        setSignalFile(null);
        setAnnotationFile(null);
        setFileInputVersion((currentVersion) => currentVersion + 1);
        setValues({
            displayName: "",
            leadName: "MLII",
            samplingRateHz: "360",
            allowUnvalidatedLead: false,
        });
        setError(null);
        setCreatedRecord(null);
        setCopied(false);
    }

    if (createdRecord) {
        return (
            <section className="classification-success" aria-live="polite">
                <span className="success-icon"><CheckCircle2 size={30} /></span>
                <span className="classification-eyebrow">UPLOAD AND CLASSIFICATION COMPLETE</span>
                <h2>Your ECG record has been created.</h2>
                <p className="success-description">
                    The backend has processed the upload and saved the record. You can use its ID to retrieve it later.
                </p>

                <div className="success-record-id">
                    <span>Record ID</span>
                    <code>{createdRecord.record_id}</code>
                    <button type="button" onClick={copyRecordId} aria-label="Copy record ID">
                        <Clipboard size={16} /> {copied ? "Copied" : "Copy ID"}
                    </button>
                </div>

                <div className="success-summary-grid">
                    <div><strong>{createdRecord.n_beats ?? "—"}</strong><span>Total beats</span></div>
                    <div><strong>{createdRecord.n_beats_scored ?? "—"}</strong><span>Scored beats</span></div>
                    <div><strong>{createdRecord.n_beats_unscored ?? "—"}</strong><span>Unscored beats</span></div>
                </div>

                <div className="success-model-status">
                    <CheckCircle2 size={17} />
                    <span>
                        Model: {createdRecord.model_version || "Loaded"}
                        {createdRecord.model_is_stub ? " (stub model)" : " (trained model)"}
                    </span>
                </div>

                {Array.isArray(createdRecord.warnings) && createdRecord.warnings.length > 0 && (
                    <div className="success-warnings">
                        <strong>Processing notes</strong>
                        {createdRecord.warnings.map((warning, index) => (
                            <p key={warning.code + "-" + index}>{warning.message}</p>
                        ))}
                    </div>
                )}

                <div className="success-actions success-actions-f4">
                    <button
                        className="classification-button classification-button-primary"
                        type="button"
                        onClick={() => navigate(`/recordings/${createdRecord.record_id}`)}
                    >
                        <ArrowRight size={17} /> View ECG results
                    </button>
                    <button className="classification-button" type="button" onClick={resetForm}>
                        <RotateCcw size={17} /> Upload another record
                    </button>
                </div>
                <p className="success-next-step">Open the waveform, inspect beat predictions and review the recording summary.</p>
            </section>
        );
    }

    return (
        <form className="classification-form" onSubmit={handleSubmit} noValidate>
            <div className="classification-section-heading">
                <span className="section-number">01</span>
                <div>
                    <h2>Upload ECG data</h2>
                    <p>Select the signal and its matching annotation file.</p>
                </div>
            </div>

            <div className="file-upload-grid">
                <FileUploadField
                    key={"signal-" + fileInputVersion}
                    id="ecg-signal-file"
                    title="ECG signal CSV"
                    description="Numerical ECG samples"
                    accept=".csv,text/csv"
                    file={signalFile}
                    onFileChange={setSignalFile}
                    fileType="signal"
                />
                <FileUploadField
                    key={"annotation-" + fileInputVersion}
                    id="ecg-annotation-file"
                    title="Beat annotation TXT"
                    description="Beat locations and annotation markers"
                    accept=".txt,text/plain"
                    file={annotationFile}
                    onFileChange={setAnnotationFile}
                    fileType="annotation"
                />
            </div>

            <RecordDetailsForm values={values} onFieldChange={updateField} />

            {error && (
                <div className="classification-error" role="alert">
                    <AlertCircle size={20} />
                    <div>
                        <strong>{getApiErrorMessage(error, "The upload could not be completed.")}</strong>
                        {error.details?.available_columns && (
                            <p>CSV columns found: {error.details.available_columns.join(", ")}</p>
                        )}
                        {error.details?.available_signal_columns && (
                            <p>Numeric signal columns found: {error.details.available_signal_columns.join(", ")}</p>
                        )}
                        {error.requestId && <small>Request ID: {error.requestId}</small>}
                    </div>
                </div>
            )}

            <div className="classification-submit-row">
                <div className="classification-submit-note">
                    <span>Maximum combined upload: 100 MB</span>
                    <span>Required files: CSV + TXT</span>
                </div>
                <button
                    className="classification-button classification-button-primary classification-submit-button"
                    type="submit"
                    disabled={isSubmitting}
                >
                    {isSubmitting ? (
                        <><LoaderCircle className="loading-spinner" size={18} /> Uploading and classifying...</>
                    ) : (
                        <><UploadCloud size={18} /> Start Classification <ArrowRight size={17} /></>
                    )}
                </button>
            </div>
        </form>
    );
}

export default ClassificationForm;
