import { Activity, ArrowRight, Info, UploadCloud } from "lucide-react";
import { Link } from "react-router-dom";

function EcgIllustration() {
    return (
        <div className="hero-visual" aria-label="Illustration of an ECG waveform">
            <div className="hero-visual-glow" />
            <div className="hero-visual-card">
                <div className="hero-class-strip" aria-label="Supported heartbeat classes">
                    <span>N</span>
                    <span>S</span>
                    <span className="is-highlighted">V</span>
                    <span>F</span>
                    <span>Q</span>
                </div>
                <div className="hero-ecg-grid">
                    <svg viewBox="0 0 720 230" role="img" aria-label="Decorative ECG waveform" preserveAspectRatio="none">
                        <path
                            className="hero-ecg-line"
                            d="M0 132 L28 132 Q40 132 48 112 Q56 92 64 132 L82 132 L96 132 L112 34 L128 190 L145 132 L168 132 Q182 132 194 112 Q208 92 220 132 L252 132 L270 132 L286 34 L302 190 L319 132 L344 132 Q360 132 372 112 Q384 92 398 132 L430 132 L448 132 L464 34 L480 190 L497 132 L522 132 Q538 132 550 112 Q564 92 576 132 L608 132 L626 132 L642 34 L658 190 L675 132 L720 132"
                        />
                    </svg>
                </div>
                <div className="hero-visual-caption">
                    <Activity size={17} />
                    <span>ECG waveform preview</span>
                    <span className="hero-caption-dot" />
                    <span>Illustrative</span>
                </div>
            </div>
            <div className="hero-floating-note">
                <span className="hero-floating-icon"><Activity size={18} /></span>
                <span>
                    <strong>Beat-by-beat review</strong>
                    <small>Human-guided annotation</small>
                </span>
            </div>
        </div>
    );
}

function HeroSection() {
    return (
        <section className="home-hero">
            <div className="home-hero-content">
                <div className="home-eyebrow">
                    <span className="eyebrow-dot" />
                    RESEARCH &amp; EDUCATIONAL TOOL
                </div>
                <h1>
                    ECG <span>Beat</span>
                    <br />
                    Annotator
                </h1>
                <h2>Explore heartbeat patterns with AI-assisted classification.</h2>
                <p className="home-hero-description">
                    Review ECG signals, classify individual heartbeats, and correct uncertain
                    annotations through a human-in-the-loop workflow.
                </p>
                <div className="home-hero-actions">
                    <Link to="/classification" className="home-button home-button-primary">
                        <UploadCloud size={18} />
                        Start Classification
                        <ArrowRight size={17} />
                    </Link>
                    <a href="#how-it-works" className="home-button home-button-secondary">
                        <Info size={17} />
                        Learn More
                    </a>
                </div>
                <p className="home-input-note">
                    Works with an ECG signal CSV and a matching beat-location annotation file.
                </p>
            </div>
            <EcgIllustration />
        </section>
    );
}

export default HeroSection;
