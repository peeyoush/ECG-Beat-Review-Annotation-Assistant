import { ClipboardCheck, FileUp, Settings2, Activity, ArrowRight } from "lucide-react";

const workflowSteps = [
    {
        number: "01",
        icon: FileUp,
        title: "Upload ECG data",
        description: "Provide the ECG signal and its matching beat-location annotation file.",
    },
    {
        number: "02",
        icon: Settings2,
        title: "Configure the record",
        description: "Choose the lead, sampling frequency, and a name for the recording.",
    },
    {
        number: "03",
        icon: Activity,
        title: "Classify heartbeats",
        description: "The model predicts a beat class and provides confidence information.",
    },
    {
        number: "04",
        icon: ClipboardCheck,
        title: "Review and export",
        description: "Inspect uncertain beats, make corrections, and export annotations.",
    },
];

function HowItWorksSection() {
    return (
        <section className="home-section workflow-section" id="how-it-works">
            <div className="section-heading">
                <span className="section-kicker">THE WORKFLOW</span>
                <h2>How It Works</h2>
                <p>From an annotated ECG recording to a reviewed annotation file.</p>
            </div>
            <div className="workflow-grid">
                {workflowSteps.map((step, index) => {
                    const StepIcon = step.icon;

                    return (
                        <article className="workflow-card" key={step.number}>
                            <div className="workflow-card-top">
                                <span className="workflow-number">{step.number}</span>
                                <span className="workflow-icon"><StepIcon size={22} /></span>
                            </div>
                            <h3>{step.title}</h3>
                            <p>{step.description}</p>
                            {index < workflowSteps.length - 1 && (
                                <span className="workflow-arrow" aria-hidden="true">
                                    <ArrowRight size={17} />
                                </span>
                            )}
                        </article>
                    );
                })}
            </div>
        </section>
    );
}

export default HowItWorksSection;
