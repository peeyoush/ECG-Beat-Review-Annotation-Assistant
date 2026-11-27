const beatTypes = [
    {
        code: "N",
        name: "Normal",
        description: "Normal beat group",
        color: "beat-type-normal",
    },
    {
        code: "S",
        name: "Supraventricular",
        description: "Supraventricular ectopic beat",
        color: "beat-type-supra",
    },
    {
        code: "V",
        name: "Ventricular",
        description: "Ventricular ectopic beat",
        color: "beat-type-ventricular",
    },
    {
        code: "F",
        name: "Fusion",
        description: "Fusion of ventricular and normal beat",
        color: "beat-type-fusion",
    },
    {
        code: "Q",
        name: "Unknown / Other",
        description: "Unknown or paced beat group",
        color: "beat-type-unknown",
    },
];

function BeatTypesSection() {
    return (
        <section className="home-section beat-types-section">
            <div className="section-heading">
                <span className="section-kicker">MODEL OUTPUT CATEGORIES</span>
                <h2>Supported Beat Types</h2>
                <p>The five beat classes returned by the current classification model.</p>
            </div>
            <div className="beat-types-grid">
                {beatTypes.map((beat) => (
                    <article className={`beat-type-card ${beat.color}`} key={beat.code}>
                        <span className="beat-type-code">{beat.code}</span>
                        <h3>{beat.name}</h3>
                        <p>{beat.description}</p>
                    </article>
                ))}
            </div>
            <p className="beat-types-note">
                Class support varies. Some categories are experimental or unsupported and may
                require additional human review.
            </p>
        </section>
    );
}

export default BeatTypesSection;
