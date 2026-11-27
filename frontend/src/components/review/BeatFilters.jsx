import { Filter } from "lucide-react";

function BeatFilters({ classFilter, statusFilter, sortOrder, onClassChange, onStatusChange, onSortChange }) {
    return (
        <div className="beat-filter-bar">
            <div className="beat-filter-title">
                <Filter size={16} />
                <span>Filter beats</span>
            </div>

            <label className="beat-filter-field">
                <span>Predicted class</span>
                <select value={classFilter} onChange={(event) => onClassChange(event.target.value)}>
                    <option value="all">All classes</option>
                    <option value="N">N · Normal</option>
                    <option value="S">S · Supraventricular</option>
                    <option value="V">V · Ventricular</option>
                    <option value="F">F · Fusion</option>
                    <option value="Q">Q · Unknown / paced</option>
                    <option value="unscored">Unscored</option>
                </select>
            </label>

            <label className="beat-filter-field">
                <span>Review status</span>
                <select value={statusFilter} onChange={(event) => onStatusChange(event.target.value)}>
                    <option value="all">All statuses</option>
                    <option value="needs-review">Needs review</option>
                    <option value="reviewed">Reviewed</option>
                    <option value="flagged">Confidence flagged</option>
                    <option value="corrected">Human corrected</option>
                    <option value="unscored">Unscored</option>
                </select>
            </label>

            <label className="beat-filter-field">
                <span>Sort by</span>
                <select value={sortOrder} onChange={(event) => onSortChange(event.target.value)}>
                    <option value="time">Time order</option>
                    <option value="confidence_asc">Lowest confidence first</option>
                    <option value="confidence_desc">Highest confidence first</option>
                </select>
            </label>
        </div>
    );
}

export default BeatFilters;
