import { Activity, ArrowLeft, Copy, CheckCircle2 } from "lucide-react";
import { Link } from "react-router-dom";
import { useState } from "react";

function RecordHeader({ record }) {
    const [copied, setCopied] = useState(false);

    async function copyRecordId() {
        try {
            await navigator.clipboard.writeText(record.record_id);
            setCopied(true);
            window.setTimeout(() => setCopied(false), 1600);
        } catch {
            setCopied(false);
        }
    }

    return (
        <section className="results-record-header">
            <div className="results-record-heading">
                <div className="results-record-icon"><Activity size={22} /></div>
                <div>
                    <p className="results-eyebrow">ECG CLASSIFICATION RESULTS</p>
                    <h1>{record.display_name || "ECG recording"}</h1>
                    <div className="results-record-id">
                        <span>{record.record_id}</span>
                        <button type="button" onClick={copyRecordId} aria-label="Copy record ID">
                            {copied ? <CheckCircle2 size={15} /> : <Copy size={15} />}
                            {copied ? "Copied" : "Copy ID"}
                        </button>
                    </div>
                </div>
            </div>
            <div className="results-header-actions">
                <Link to="/classification" className="results-back-link">
                    <ArrowLeft size={16} /> New upload
                </Link>
            </div>
        </section>
    );
}

export default RecordHeader;
