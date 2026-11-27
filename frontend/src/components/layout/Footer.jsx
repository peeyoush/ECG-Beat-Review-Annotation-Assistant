import { Activity } from "lucide-react";

function Footer() {
    return (
        <footer className="site-footer">
            <div className="site-footer__inner">
                <div className="site-footer__brand">
                    <Activity size={18} />
                    <span>ECG Beat Review &amp; Annotation Assistant</span>
                </div>
                <p>
                    For educational and research use only. Not intended for clinical diagnosis
                    or medical decision-making.
                </p>
            </div>
        </footer>
    );
}

export default Footer;
