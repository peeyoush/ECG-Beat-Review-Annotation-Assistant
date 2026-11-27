import { ArrowRight, ShieldAlert } from "lucide-react";
import { Link } from "react-router-dom";

function ClosingSection() {
    return (
        <>
            <section className="home-closing-cta">
                <div className="closing-wave closing-wave-one" />
                <div className="closing-wave closing-wave-two" />
                <div className="closing-content">
                    <span className="closing-kicker">READY TO GET STARTED?</span>
                    <h2>Review your ECG annotations with confidence.</h2>
                    <p>Upload a recording, inspect model predictions, and keep a human in control.</p>
                    <Link to="/classification" className="home-button closing-button">
                        Start Classification
                        <ArrowRight size={18} />
                    </Link>
                </div>
            </section>
            <section className="home-disclaimer" aria-label="Educational use disclaimer">
                <ShieldAlert size={19} />
                <p>
                    <strong>Research and educational use only.</strong> This application is not
                    intended for clinical use, diagnosis, or medical decision-making.
                </p>
            </section>
        </>
    );
}

export default ClosingSection;
