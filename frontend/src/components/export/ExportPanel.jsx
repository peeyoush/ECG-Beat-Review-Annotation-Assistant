import { useState } from "react";
import { Download, FileJson, FileSpreadsheet, LoaderCircle } from "lucide-react";
import { downloadRecordExport } from "../../services/exportService.js";
import { getApiErrorMessage } from "../../services/apiRequest.js";
import "./export.css";

function ExportPanel({ recordId }) {
    const [activeFormat, setActiveFormat] = useState("");
    const [feedback, setFeedback] = useState(null);

    async function handleExport(format) {
        setActiveFormat(format);
        setFeedback(null);

        try {
            await downloadRecordExport(recordId, format);
            setFeedback({
                type: "success",
                message: format.toUpperCase() + " export downloaded successfully.",
            });
        } catch (error) {
            setFeedback({
                type: "error",
                message: getApiErrorMessage(error, "The export could not be generated."),
            });
        } finally {
            setActiveFormat("");
        }
    }

    return (
        <section className="results-card export-panel">
            <div className="export-panel-heading">
                <div>
                    <h2>Export annotations</h2>
                    <p>Download the model predictions and current human review decisions for this recording.</p>
                </div>
                <span className="export-panel-icon"><Download size={20} /></span>
            </div>

            <div className="export-panel-actions">
                <button
                    type="button"
                    className="export-download-button export-download-button-primary"
                    onClick={() => handleExport("csv")}
                    disabled={Boolean(activeFormat)}
                >
                    {activeFormat === "csv" ? <LoaderCircle className="export-spinner" size={17} /> : <FileSpreadsheet size={17} />}
                    {activeFormat === "csv" ? "Preparing CSV..." : "Export CSV"}
                </button>

                <button
                    type="button"
                    className="export-download-button"
                    onClick={() => handleExport("json")}
                    disabled={Boolean(activeFormat)}
                >
                    {activeFormat === "json" ? <LoaderCircle className="export-spinner" size={17} /> : <FileJson size={17} />}
                    {activeFormat === "json" ? "Preparing JSON..." : "Export JSON"}
                </button>
            </div>

            <p className="export-panel-note">
                The export keeps the original model label separate from the final human label and review status.
                PhysioNet annotation export is not enabled yet.
            </p>

            {feedback && (
                <p className={"export-feedback export-feedback-" + feedback.type} role={feedback.type === "error" ? "alert" : "status"}>
                    {feedback.message}
                </p>
            )}
        </section>
    );
}

export default ExportPanel;
