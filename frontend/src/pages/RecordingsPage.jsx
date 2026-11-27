import { useState } from "react";
import { AlertCircle, Search } from "lucide-react";
import { getRecord } from "../services/resultService.js";
import { getApiErrorMessage } from "../services/apiRequest.js";
import RecordSearchForm from "../components/recordings/RecordSearchForm.jsx";
import RecordSearchResult from "../components/recordings/RecordSearchResult.jsx";
import "../components/recordings/recordings.css";

function getSearchErrorMessage(error) {
    if (error?.status === 404 || error?.code === "RECORD_NOT_FOUND") {
        return "No active recording was found for this Record ID. Check the ID or confirm that the recording has not expired.";
    }

    if (error?.status === 422) {
        return "The Record ID format is invalid. Paste the complete ID shown after the original upload.";
    }

    return getApiErrorMessage(error, "The recording could not be retrieved. Please try again.");
}

function RecordingsPage() {
    const [recordId, setRecordId] = useState("");
    const [record, setRecord] = useState(null);
    const [isSearching, setIsSearching] = useState(false);
    const [errorMessage, setErrorMessage] = useState("");

    function handleRecordIdChange(value) {
        setRecordId(value);
        setRecord(null);
        setErrorMessage("");
    }

    async function handleSearch(event) {
        event.preventDefault();

        const requestedId = recordId.trim();
        if (!requestedId) {
            setErrorMessage("Enter a Record ID before searching.");
            setRecord(null);
            return;
        }

        setIsSearching(true);
        setErrorMessage("");
        setRecord(null);

        try {
            const result = await getRecord(requestedId);
            if (!result || !result.record_id) {
                throw new Error("The backend returned an incomplete recording response.");
            }
            setRecord(result);
        } catch (requestError) {
            setErrorMessage(getSearchErrorMessage(requestError));
        } finally {
            setIsSearching(false);
        }
    }

    return (
        <main className="recordings-page">
            <section className="recordings-page-heading">
                <span className="recordings-eyebrow">ECG RECORD LIBRARY</span>
                <h1>Find an existing recording</h1>
                <p>
                    Retrieve a previously uploaded ECG record using the Record ID provided
                    when the upload was completed.
                </p>
            </section>

            <section className="record-search-card">
                <div className="record-search-card-heading">
                    <span className="record-search-icon"><Search size={21} /></span>
                    <div>
                        <h2>Search by Record ID</h2>
                        <p>Paste the complete Record ID from the upload confirmation.</p>
                    </div>
                </div>

                <RecordSearchForm
                    value={recordId}
                    isSearching={isSearching}
                    onChange={handleRecordIdChange}
                    onSubmit={handleSearch}
                />

                <p className="record-search-hint">
                    Records are retained temporarily by the backend. A record may no longer
                    be available after its retention period or if it has been deleted.
                </p>
            </section>

            {errorMessage && (
                <div className="record-search-error" role="alert">
                    <AlertCircle size={19} />
                    <span>{errorMessage}</span>
                </div>
            )}

            {record && <RecordSearchResult record={record} />}

            <p className="recordings-disclaimer">
                Research and educational use only. Not intended for clinical diagnosis
                or medical decision-making.
            </p>
        </main>
    );
}

export default RecordingsPage;
