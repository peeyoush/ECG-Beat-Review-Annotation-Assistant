import { requestJson } from "./apiRequest.js";

async function createRecord({
    signalFile,
    annotationFile,
    displayName,
    leadName,
    samplingRateHz,
    allowUnvalidatedLead,
}) {
    const formData = new FormData();

    formData.append("signal_file", signalFile);
    formData.append("annotation_file", annotationFile);
    formData.append("format_hint", "csv");

    if (leadName.trim()) {
        formData.append("lead_name", leadName.trim());
    }

    if (samplingRateHz !== "") {
        formData.append("sampling_rate_hz", String(Number(samplingRateHz)));
    }

    formData.append("allow_unvalidated_lead", String(allowUnvalidatedLead));

    if (displayName.trim()) {
        formData.append("display_name", displayName.trim());
    }

    return requestJson("/records", {
        method: "POST",
        body: formData,
    });
}

export { createRecord };
