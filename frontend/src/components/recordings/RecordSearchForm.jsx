import { LoaderCircle, Search } from "lucide-react";

function RecordSearchForm({ value, isSearching, onChange, onSubmit }) {
    return (
        <form className="record-search-form" onSubmit={onSubmit}>
            <label className="record-search-input-group" htmlFor="record-id-search">
                <span>Record ID</span>
                <input
                    id="record-id-search"
                    type="text"
                    value={value}
                    onChange={(event) => onChange(event.target.value)}
                    placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
                    autoComplete="off"
                    spellCheck="false"
                    aria-describedby="record-search-help"
                />
            </label>
            <button type="submit" className="record-search-button" disabled={isSearching || !value.trim()}>
                {isSearching ? <LoaderCircle className="record-search-spinner" size={18} /> : <Search size={18} />}
                {isSearching ? "Searching..." : "Search recording"}
            </button>
            <span id="record-search-help" className="record-search-sr-only">
                Enter the complete identifier for a previously uploaded ECG recording.
            </span>
        </form>
    );
}

export default RecordSearchForm;
