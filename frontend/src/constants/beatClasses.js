const BEAT_CLASS_STYLES = {
    N: { name: "Normal", color: "#16834A", background: "#E8F6ED" },
    S: { name: "Supraventricular", color: "#2563B8", background: "#EAF2FF" },
    V: { name: "Ventricular", color: "#C31F2B", background: "#FCEBEC" },
    F: { name: "Fusion", color: "#A66A08", background: "#FFF4DF" },
    Q: { name: "Unknown / paced", color: "#7A45B6", background: "#F3ECFC" },
};

function getBeatClassStyle(code) {
    return BEAT_CLASS_STYLES[code] || {
        name: "Unclassified",
        color: "#64748B",
        background: "#F1F5F9",
    };
}

export { BEAT_CLASS_STYLES, getBeatClassStyle };
