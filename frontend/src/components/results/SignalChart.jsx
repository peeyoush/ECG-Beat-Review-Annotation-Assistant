import { useMemo } from "react";
import Plot from "react-plotly.js";
import { Activity } from "lucide-react";
import { BEAT_CLASS_STYLES } from "../../constants/beatClasses.js";

const CLASS_ORDER = ["N", "S", "V", "F", "Q"];

function valueAtTime(times, values, targetTime) {
    if (!times.length || !values.length) {
        return 0;
    }

    let low = 0;
    let high = times.length - 1;

    while (low < high) {
        const middle = Math.floor((low + high) / 2);

        if (times[middle] < targetTime) {
            low = middle + 1;
        } else {
            high = middle;
        }
    }

    const rightIndex = low;
    const leftIndex = Math.max(0, rightIndex - 1);
    const nearestIndex = Math.abs(times[leftIndex] - targetTime)
        <= Math.abs(times[rightIndex] - targetTime)
        ? leftIndex
        : rightIndex;

    return values[nearestIndex];
}

function SignalChart({ signal, beats, selectedBeatId, onSelectBeat }) {
    const chartData = useMemo(() => {
        if (!signal || !Array.isArray(signal.t) || !Array.isArray(signal.v)) {
            return [];
        }

        const traces = [
            {
                type: "scatter",
                mode: "lines",
                name: "ECG signal",
                x: signal.t,
                y: signal.v,
                line: { color: "#B5121B", width: 1.4 },
                hovertemplate: "Time: %{x:.3f} s<br>Amplitude: %{y:.4f} " + signal.y_unit + "<extra>ECG signal</extra>",
            },
        ];

        CLASS_ORDER.forEach((code) => {
            const classBeats = (beats || []).filter((beat) => beat.scored && beat.model_label === code);

            if (classBeats.length === 0) {
                return;
            }

            const style = BEAT_CLASS_STYLES[code];

            traces.push({
                type: "scatter",
                mode: "markers",
                name: `${code} beats`,
                x: classBeats.map((beat) => beat.time_sec),
                y: classBeats.map((beat) => valueAtTime(signal.t, signal.v, beat.time_sec)),
                customdata: classBeats.map((beat) => [
                    beat.beat_id,
                    beat.sample_index,
                    beat.model_label,
                    beat.confidence,
                ]),
                marker: {
                    color: style.color,
                    size: classBeats.map((beat) => beat.beat_id === selectedBeatId ? 13 : 8),
                    line: { color: "#FFFFFF", width: 1.2 },
                    symbol: classBeats.map((beat) => beat.beat_id === selectedBeatId ? "circle-open" : "circle"),
                },
                hovertemplate:
                    "Beat %{customdata[0]}<br>Class: %{customdata[2]}<br>Time: %{x:.3f} s" +
                    "<br>Sample: %{customdata[1]}<br>Confidence: %{customdata[3]:.1%}<extra></extra>",
            });
        });

        return traces;
    }, [signal, beats, selectedBeatId]);

    function handleChartClick(event) {
        const point = event?.points?.[0];

        if (!point || point.curveNumber === 0) {
            return;
        }

        const beatId = Array.isArray(point.customdata)
            ? Number(point.customdata[0])
            : Number(point.customdata);

        if (Number.isInteger(beatId)) {
            onSelectBeat(beatId);
        }
    }

    if (!signal || signal.t.length === 0) {
        return (
            <div className="signal-chart-empty">
                <Activity size={26} />
                <p>No signal samples are available for this time window.</p>
            </div>
        );
    }

    return (
        <div className="signal-chart-container">
            <Plot
                data={chartData}
                layout={{
                    autosize: true,
                    height: 430,
                    margin: { l: 70, r: 24, t: 22, b: 60 },
                    paper_bgcolor: "#FFFFFF",
                    plot_bgcolor: "#FFFEFE",
                    hovermode: "closest",
                    dragmode: "zoom",
                    showlegend: false,
                    xaxis: {
                        title: { text: "Time (seconds)", standoff: 12 },
                        range: [signal.t[0], signal.t[signal.t.length - 1]],
                        gridcolor: "#F2DCDD",
                        zerolinecolor: "#E7C3C5",
                        linecolor: "#D9B8BA",
                        tickfont: { color: "#626262" },
                    },
                    yaxis: {
                        title: { text: `Amplitude (${signal.y_unit})`, standoff: 10 },
                        gridcolor: "#F2DCDD",
                        zerolinecolor: "#E7C3C5",
                        linecolor: "#D9B8BA",
                        tickfont: { color: "#626262" },
                    },
                    font: { family: "Inter, system-ui, sans-serif", color: "#252525", size: 12 },
                    uirevision: `${signal.start_sec}-${signal.end_sec}`,
                }}
                config={{
                    responsive: true,
                    displaylogo: false,
                    scrollZoom: true,
                    modeBarButtonsToRemove: ["lasso2d", "select2d"],
                }}
                onClick={handleChartClick}
                useResizeHandler
                style={{ width: "100%", height: "430px" }}
            />
        </div>
    );
}

export default SignalChart;
