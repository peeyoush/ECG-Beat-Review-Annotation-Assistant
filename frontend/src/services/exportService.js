import { requestBlob } from "./apiRequest.js";

async function downloadRecordExport(recordId, format) {
    if (format !== "csv" && format !== "json") {
        throw new Error("Only CSV and JSON exports are currently available.");
    }

    const encodedRecordId = encodeURIComponent(recordId);
    const query = new URLSearchParams({ format });
    const endpoint = "/records/" + encodedRecordId + "/export?" + query.toString();
    const safeRecordId = String(recordId).replace(/[^a-zA-Z0-9_-]/g, "_");
    const fallbackFilename = "ecg-record-" + safeRecordId + "." + format;
    const accept = format === "csv" ? "text/csv" : "application/json";

    const { blob, filename } = await requestBlob(
        endpoint,
        {
            method: "GET",
            headers: { Accept: accept },
        },
        fallbackFilename
    );

    const downloadUrl = window.URL.createObjectURL(blob);
    const downloadLink = document.createElement("a");
    downloadLink.href = downloadUrl;
    downloadLink.download = filename;
    downloadLink.style.display = "none";

    try {
        document.body.appendChild(downloadLink);
        downloadLink.click();
    } finally {
        downloadLink.remove();
        window.setTimeout(() => window.URL.revokeObjectURL(downloadUrl), 1000);
    }

    return filename;
}

export { downloadRecordExport };
