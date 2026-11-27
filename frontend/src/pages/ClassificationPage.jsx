import ClassificationForm from "../components/classification/ClassificationForm.jsx";
import ClassCatalogPanel from "../components/classification/ClassCatalogPanel.jsx";
import "../components/classification/classification.css";

function ClassificationPage() {
    return (
        <main className="classification-page">
            <section className="classification-page-heading">
                <span className="classification-eyebrow">ECG ANALYSIS WORKSPACE</span>
                <h1>Classify ECG Beats</h1>
                <p>
                    Upload an ECG signal and its matching beat-location annotation file
                    to generate heartbeat predictions for human review.
                </p>
            </section>

            <div className="classification-page-grid">
                <section className="classification-main-card">
                    <ClassificationForm />
                </section>

                <aside className="classification-side-column">
                    <ClassCatalogPanel />

                    <section className="classification-info-card">
                        <h2>Why is an annotation file needed?</h2>
                        <p>
                            The annotation file provides beat locations and special timing
                            markers. The model uses the ECG signal to predict each beat class
                            independently; it does not copy the original beat label.
                        </p>
                    </section>

                    <section className="classification-info-card">
                        <h2>Before you upload</h2>
                        <ul>
                            <li>Use a numeric ECG signal CSV.</li>
                            <li>Provide the matching annotation text file.</li>
                            <li>Make sure the lead name matches a CSV column.</li>
                            <li>Combined upload size must not exceed 100 MB.</li>
                        </ul>
                    </section>
                </aside>
            </div>

            <p className="classification-disclaimer">
                Research and educational use only. Not intended for clinical diagnosis
                or medical decision-making.
            </p>
        </main>
    );
}

export default ClassificationPage;
