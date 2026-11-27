import { useEffect, useState } from "react";
import Plot from "react-plotly.js";
import { Activity, AlertTriangle, Clock3 } from "lucide-react";
import { getSignalWindow } from "../../services/resultService.js";
import { getBeatClassStyle } from "../../constants/beatClasses.js";

function BeatDetailPanel({ recordId, duration, beat }) {
    const [signalWindow, setSignalWindow] = useState(null);
    const [isLoading, setIsLoading] = useState(false);

    useEffect(() => {
        let isActive = true;

        async function loadBeatWindow() {
            setSignalWindow(null);

            if (!beat || !beat.scored) {
                return;
            }

            const halfWindow = 100 / 360;
            const startSec = Math.max(0, beat.time_sec - halfWindow);
            const endSec = Math.min(duration, beat.time_sec + halfWindow);

            if (endSec <= startSec) {
                return;
            }

            setIsLoading(true);

            try {
                const data = await getSignalWindow(recordId, startSec, endSec, 300);

                if (isActive) {
                    setSignalWindow(data);
                }
            } catch {
                if (isActive) {
                    setSignalWindow(null);
                }
            } finally {
                if (isActive) {
                    setIsLoading(false);
                }
            }
        }

        loadBeatWindow();

        return () => {
            isActive = false;
        };
    }, [recordId, duration, beat]);

    if (!beat) {
        return (
            <section className="results-card beat-detail-card beat-detail-empty">
                <Activity size={27} />
                <h2>Select a beat</h2>
                <p>Choose a row in the beat table or click a marker on the ECG waveform.</p>
            </section>
        );
    }

    const classStyle = getBeatClassStyle(beat.model_label);

    return (
        <section className="results-card beat-detail-card">
            <div className="results-card-heading">
                <div>
                    <h2>Beat detail</h2>
                    <p>Beat #{beat.beat_id + 1}</p>
                </div>
                {beat.low_confidence && (
                    <span className="beat-detail-flag"><AlertTriangle size={14} /> Review flag</span>
                )}
            </div>

            <div className="beat-detail-facts">
                <div><span>Sample index</span><strong>{beat.sample_index}</strong></div>
                <div><span>Time</span><strong>{beat.time_sec.toFixed(4)} s</strong></div>
                <div>
                    <span>Model prediction</span>
                    {beat.model_label ? (
                        <strong className="beat-class-chip" style={{ color: classStyle.color, background: classStyle.background }}>
                            {beat.model_label}
                        </strong>
                    ) : <strong>Not scored</strong>}
                </div>
                <div><span>Confidence</span><strong>{beat.confidence == null ? "—" : `${(beat.confidence * 100).toFixed(2)}%`}</strong></div>
                <div><span>Support level</span><strong className={`support-level support-${beat.support_level || "unknown"}`}>{beat.support_level || "—"}</strong></div>
                <div><span>Review status</span><strong>{beat.reviewed ? "Reviewed" : "Not reviewed"}</strong></div>
            </div>

            <div className="beat-window-section">
                <div className="beat-window-heading">
                    <strong>Beat window</strong>
                    <small>201 samples at 360 Hz</small>
                </div>
                {beat.scored && signalWindow?.t?.length ? (
                    <Plot
                        data={[{
                            type: "scatter",
                            mode: "lines",
                            x: signalWindow.t,
                            y: signalWindow.v,
                            line: { color: "#B5121B", width: 1.7 },
                            hovertemplate: "%{x:.4f} s<br>%{y:.4f} " + signalWindow.y_unit + "<extra></extra>",
                        }]}
                        layout={{
                            autosize: true,
                            height: 190,
                            margin: { l: 42, r: 10, t: 10, b: 38 },
                            paper_bgcolor: "#FFFFFF",
                            plot_bgcolor: "#FFFEFE",
                            xaxis: { title: "Time (s)", gridcolor: "#F2DCDD", tickfont: { size: 9 } },
                            yaxis: { title: signalWindow.y_unit, gridcolor: "#F2DCDD", tickfont: { size: 9 } },
                            showlegend: false,
                            font: { family: "Inter, system-ui, sans-serif", color: "#555555", size: 10 },
                        }}
                        config={{ responsive: true, displayModeBar: false, staticPlot: false }}
                        useResizeHandler
                        style={{ width: "100%", height: "190px" }}
                    />
                ) : (
                    <div className="beat-window-empty">
                        {isLoading ? <Clock3 size={20} /> : <Activity size={20} />}
                        <span>{isLoading ? "Loading beat waveform..." : "A complete waveform window is not available for this beat."}</span>
                    </div>
                )}
            </div>

            <div className="beat-rr-grid">
                <div><span>Pre-RR</span><strong>{beat.pre_rr_sec == null ? "—" : `${beat.pre_rr_sec.toFixed(3)} s`}</strong></div>
                <div><span>Post-RR</span><strong>{beat.post_rr_sec == null ? "—" : `${beat.post_rr_sec.toFixed(3)} s`}</strong></div>
            </div>

            {beat.qc_flags?.length > 0 && (
                <div className="beat-qc-flags">
                    <strong>Processing flags</strong>
                    <ul>
                        {beat.qc_flags.map((flag) => (
                            <li key={flag}>{flag.replaceAll("_", " ").toLowerCase()}</li>
                        ))}
                    </ul>
                </div>
            )}
        </section>
    );
}

export default BeatDetailPanel;
