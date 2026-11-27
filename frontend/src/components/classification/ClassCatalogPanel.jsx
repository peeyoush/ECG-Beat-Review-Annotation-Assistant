import { useEffect, useState } from "react";
import { Activity, Info } from "lucide-react";
import { getClassCatalog } from "../../services/classService.js";

const fallbackClasses = [
    { code: "N", name: "Normal", description: "Normal beat group", support_level: "supported" },
    { code: "S", name: "Supraventricular", description: "Supraventricular ectopic beat", support_level: "experimental" },
    { code: "V", name: "Ventricular", description: "Ventricular ectopic beat", support_level: "supported" },
    { code: "F", name: "Fusion", description: "Fusion of ventricular and normal beat", support_level: "unsupported" },
    { code: "Q", name: "Unknown / Other", description: "Unknown or paced beat group", support_level: "experimental" },
];

function ClassCatalogPanel() {
    const [classes, setClasses] = useState(fallbackClasses);
    const [catalogNotice, setCatalogNotice] = useState("");

    useEffect(() => {
        let isActive = true;

        async function loadClasses() {
            try {
                const catalog = await getClassCatalog();

                if (isActive && Array.isArray(catalog.classes)) {
                    setClasses(catalog.classes);
                    setCatalogNotice(catalog.notice || "");
                }
            } catch {
                if (isActive) {
                    setCatalogNotice("Showing the built-in class descriptions. The backend class catalog could not be reached.");
                }
            }
        }

        loadClasses();

        return () => {
            isActive = false;
        };
    }, []);

    return (
        <section className="class-catalog-card">
            <div className="side-card-heading">
                <span className="side-card-icon"><Activity size={20} /></span>
                <div>
                    <h2>Beat classes</h2>
                    <p>Categories returned by the model</p>
                </div>
            </div>

            <div className="class-catalog-list">
                {classes.map((item) => (
                    <article className={"class-catalog-item class-" + item.code.toLowerCase()} key={item.code}>
                        <span className="class-catalog-code">{item.code}</span>
                        <div className="class-catalog-copy">
                            <strong>{item.name}</strong>
                            <small>{item.description}</small>
                        </div>
                        <span className={"support-tag support-" + item.support_level}>
                            {item.support_level}
                        </span>
                    </article>
                ))}
            </div>

            {catalogNotice && <p className="catalog-notice">{catalogNotice}</p>}

            <div className="class-catalog-warning">
                <Info size={17} />
                <p>Class support varies. Experimental and unsupported classes require careful human review.</p>
            </div>
        </section>
    );
}

export default ClassCatalogPanel;
