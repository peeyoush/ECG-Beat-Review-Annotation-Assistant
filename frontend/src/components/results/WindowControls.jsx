import { useEffect, useState } from "react";
import { Clock3, RefreshCw } from "lucide-react";

const MAX_WINDOW_SECONDS = 120;

function WindowControls({ duration, windowStart, windowEnd, isLoading, onLoadWindow }) {
    const maximumStart = Math.max(0, duration - Math.min(MAX_WINDOW_SECONDS, duration));
    const [draftStart, setDraftStart] = useState(windowStart);

    useEffect(() => {
        setDraftStart(windowStart);
    }, [windowStart]);

    function applyWindow(event) {
        event.preventDefault();
        onLoadWindow(Number(draftStart));
    }

    return (
        <form className="signal-window-controls" onSubmit={applyWindow}>
            <div className="signal-window-label">
                <div>
                    <Clock3 size={17} />
                    <strong>Signal time window</strong>
                </div>
                <span>
                    {windowStart.toFixed(1)}s – {windowEnd.toFixed(1)}s of {duration.toFixed(1)}s
                </span>
            </div>

            {maximumStart > 0 ? (
                <div className="signal-window-slider-row">
                    <input
                        type="range"
                        min="0"
                        max={maximumStart}
                        step="1"
                        value={Math.min(draftStart, maximumStart)}
                        onChange={(event) => setDraftStart(Number(event.target.value))}
                        aria-label="Start time of ECG signal window"
                    />
                    <button type="submit" disabled={isLoading}>
                        {isLoading ? <RefreshCw size={15} className="spin-icon" /> : null}
                        Load window
                    </button>
                </div>
            ) : (
                <p className="signal-window-full-note">The complete recording fits in one 120-second signal window.</p>
            )}
        </form>
    );
}

export default WindowControls;
