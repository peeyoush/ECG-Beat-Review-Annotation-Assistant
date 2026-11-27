import { getBeatClassStyle } from "../../constants/beatClasses.js";

const CLASS_ORDER = ["N", "S", "V", "F", "Q"];

function getDominantClass(counts) {
    if (!counts) {
        return null;
    }

    return CLASS_ORDER
        .map((code) => ({ code, count: counts[code] || 0 }))
        .sort((first, second) => second.count - first.count)[0];
}

function TimelineStrip({ timeline, windowStart, windowEnd, onSelectWindow }) {
    if (!timeline?.bins?.length) {
        return null;
    }

    return (
        <section className="results-card timeline-card">
            <div className="results-card-heading">
                <div>
                    <h2>Recording timeline</h2>
                    <p>Ten-second bins based on the current final annotation labels. Select a segment to inspect it.</p>
                </div>
            </div>
            <div className="timeline-bin-list">
                {timeline.bins.map((bin, index) => {
                    const dominant = getDominantClass(bin.counts_by_final_label);
                    const style = dominant && dominant.count > 0
                        ? getBeatClassStyle(dominant.code)
                        : { color: "#C7C7C7", background: "#F4F4F4" };
                    const isActive = bin.start_sec < windowEnd && bin.end_sec > windowStart;
                    const label = `${bin.start_sec.toFixed(0)}–${bin.end_sec.toFixed(0)} s`;

                    return (
                        <button
                            type="button"
                            className={`timeline-bin ${isActive ? "is-active" : ""}`}
                            key={`${bin.start_sec}-${index}`}
                            onClick={() => onSelectWindow(bin.start_sec)}
                            title={`${label}: ${bin.total_beats} beats`}
                        >
                            <span className="timeline-bin-bar" style={{ background: style.color }} />
                            <strong>{label}</strong>
                            <small>{bin.total_beats} beats</small>
                        </button>
                    );
                })}
            </div>
        </section>
    );
}

export default TimelineStrip;
