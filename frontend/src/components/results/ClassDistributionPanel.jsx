import { getBeatClassStyle } from "../../constants/beatClasses.js";

const CLASS_ORDER = ["N", "S", "V", "F", "Q"];

function ClassDistributionPanel({ counts = {} }) {
    const total = CLASS_ORDER.reduce((sum, code) => sum + (counts[code] || 0), 0);

    return (
        <section className="results-card class-distribution-card">
            <div className="results-card-heading">
                <div>
                    <h2>Predicted beat distribution</h2>
                    <p>Model output across the full recording</p>
                </div>
                <strong className="class-distribution-total">{total}</strong>
            </div>

            <div className="class-distribution-list">
                {CLASS_ORDER.map((code) => {
                    const style = getBeatClassStyle(code);
                    const count = counts[code] || 0;
                    const percentage = total > 0 ? (count / total) * 100 : 0;

                    return (
                        <div className="class-distribution-row" key={code}>
                            <span className="beat-class-chip" style={{ color: style.color, background: style.background }}>
                                {code}
                            </span>
                            <div className="class-distribution-track">
                                <span style={{ width: `${percentage}%`, background: style.color }} />
                            </div>
                            <strong>{count}</strong>
                            <small>{percentage.toFixed(1)}%</small>
                        </div>
                    );
                })}
            </div>
            <p className="class-distribution-note">
                Class support varies. Experimental and unsupported predictions require careful human review.
            </p>
        </section>
    );
}

export default ClassDistributionPanel;
