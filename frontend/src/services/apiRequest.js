import { API_BASE_URL } from "./api.js";

const CONFIGURED_BASE_URL = API_BASE_URL.replace(/\/+$/, "");
const API_V1_BASE_URL = CONFIGURED_BASE_URL.endsWith("/api/v1")
    ? CONFIGURED_BASE_URL
    : CONFIGURED_BASE_URL + "/api/v1";

const ERROR_MESSAGES = {
    NETWORK_ERROR: "Could not connect to the backend. Check that the FastAPI server is running and try again.",
    RECORD_NOT_FOUND: "The recording was not found or has expired. Check the Record ID and try again.",
    BEAT_NOT_FOUND: "The requested beat could not be found in this recording.",
    FILE_TOO_LARGE: "The selected files exceed the backend upload limit.",
    UNSUPPORTED_FORMAT: "The selected file format is not supported.",
    MISSING_ANNOTATIONS: "The annotation file is missing or contains no supported beat annotations.",
    SIGNAL_TOO_SHORT: "The ECG signal is too short to process.",
    UNSUPPORTED_LEAD: "The selected ECG lead is not supported by this model.",
    UNSUPPORTED_SAMPLING_RATE: "The supplied sampling frequency is not supported.",
    ANNOTATION_MISMATCH: "The signal and annotation files do not match.",
    MODEL_NOT_LOADED: "The model is not available on the backend right now.",
    INVALID_RESPONSE: "The backend returned an unexpected response. Check the API server and try again.",
    INTERNAL_ERROR: "The backend could not complete the request. Try again later.",
    INVALID_REQUEST: "The request could not be processed. Check the supplied information and try again.",
    NOT_FOUND: "The requested record or beat could not be found. It may have expired or been deleted.",
};

const STATUS_CODES = {
    400: "INVALID_REQUEST",
    404: "NOT_FOUND",
    413: "FILE_TOO_LARGE",
    415: "UNSUPPORTED_FORMAT",
    422: "INVALID_REQUEST",
    500: "INTERNAL_ERROR",
    503: "MODEL_NOT_LOADED",
};

class ApiRequestError extends Error {
    constructor(message, options = {}) {
        super(message);
        this.name = "ApiRequestError";
        this.status = options.status ?? 0;
        this.code = options.code ?? "REQUEST_FAILED";
        this.details = options.details ?? null;
        this.requestId = options.requestId ?? null;
    }
}

function getApiErrorMessage(error, fallbackMessage = "The request could not be completed.") {
    if (error && typeof error.message === "string" && error.message.trim()) {
        return error.message;
    }

    const code = error?.code;
    if (code && ERROR_MESSAGES[code]) {
        return ERROR_MESSAGES[code];
    }

    return fallbackMessage;
}

function buildRequestHeaders(options) {
    const headers = new Headers(options.headers || {});
    const requestBody = options.body;
    const isFormData = typeof FormData !== "undefined" && requestBody instanceof FormData;

    if (!headers.has("Accept")) {
        headers.set("Accept", "application/json");
    }

    if (typeof requestBody === "string" && !headers.has("Content-Type")) {
        headers.set("Content-Type", "application/json");
    }

    // Let the browser set the multipart boundary for FormData uploads.
    if (isFormData) {
        headers.delete("Content-Type");
    }

    return headers;
}

async function sendRequest(path, options = {}) {
    const headers = buildRequestHeaders(options);

    try {
        return await fetch(API_V1_BASE_URL + path, {
            ...options,
            headers,
        });
    } catch (requestError) {
        if (requestError?.name === "AbortError") {
            throw new ApiRequestError("The request was cancelled.", {
                code: "REQUEST_ABORTED",
            });
        }

        throw new ApiRequestError(ERROR_MESSAGES.NETWORK_ERROR + " Backend URL: " + API_BASE_URL, {
            code: "NETWORK_ERROR",
        });
    }
}

function parseErrorPayload(responseText) {
    if (!responseText) {
        return null;
    }

    try {
        return JSON.parse(responseText);
    } catch {
        return null;
    }
}

function getErrorDetails(payload) {
    const apiError = payload?.error;
    const detail = payload?.detail;

    if (apiError && typeof apiError === "object") {
        return {
            code: apiError.code || null,
            message: apiError.message || null,
            details: apiError.details ?? null,
            requestId: apiError.request_id || null,
        };
    }

    if (typeof detail === "object" && detail !== null) {
        const detailMessage = Array.isArray(detail)
            ? detail.map((item) => item?.msg || item?.message).filter(Boolean).join("; ")
            : (detail.message || detail.msg || null);
        return {
            code: detail.code || null,
            message: detailMessage || null,
            details: detail,
            requestId: detail.request_id || null,
        };
    }

    return {
        code: payload?.code || null,
        message: typeof detail === "string" ? detail : (payload?.message || null),
        details: payload?.details ?? null,
        requestId: payload?.request_id || null,
    };
}

async function createApiError(response) {
    const responseText = await response.text();
    const payload = parseErrorPayload(responseText);
    const errorDetails = getErrorDetails(payload);
    const code = errorDetails.code || STATUS_CODES[response.status] || "REQUEST_FAILED";
    const message = errorDetails.message
        || ERROR_MESSAGES[code]
        || "The backend returned HTTP " + response.status + ".";

    return new ApiRequestError(message, {
        status: response.status,
        code,
        details: errorDetails.details,
        requestId: errorDetails.requestId,
    });
}

async function requestJson(path, options = {}) {
    const response = await sendRequest(path, options);

    if (!response.ok) {
        throw await createApiError(response);
    }

    if (response.status === 204) {
        return null;
    }

    const responseText = await response.text();
    if (!responseText.trim()) {
        return null;
    }

    try {
        return JSON.parse(responseText);
    } catch {
        throw new ApiRequestError(ERROR_MESSAGES.INVALID_RESPONSE, {
            status: response.status,
            code: "INVALID_RESPONSE",
        });
    }
}

function extractDownloadFilename(contentDisposition, fallbackFilename) {
    if (!contentDisposition) {
        return fallbackFilename;
    }

    const encodedMatch = contentDisposition.match(/filename\*\s*=\s*UTF-8''([^;]+)/i);
    const plainMatch = contentDisposition.match(/filename\s*=\s*"?([^";]+)"?/i);
    let filename = fallbackFilename;

    if (encodedMatch) {
        try {
            filename = decodeURIComponent(encodedMatch[1].trim());
        } catch {
            filename = encodedMatch[1].trim();
        }
    } else if (plainMatch) {
        filename = plainMatch[1].trim();
    }

    return filename.replace(/[\\/:*?"<>|\u0000-\u001F]/g, "_") || fallbackFilename;
}

async function requestBlob(path, options = {}, fallbackFilename = "download") {
    const response = await sendRequest(path, options);

    if (!response.ok) {
        throw await createApiError(response);
    }

    const blob = await response.blob();
    if (blob.size === 0) {
        throw new ApiRequestError("The backend returned an empty file.", {
            status: response.status,
            code: "EMPTY_EXPORT",
        });
    }

    return {
        blob,
        filename: extractDownloadFilename(
            response.headers.get("Content-Disposition"),
            fallbackFilename
        ),
        contentType: response.headers.get("Content-Type") || blob.type || "application/octet-stream",
    };
}

export {
    ApiRequestError,
    getApiErrorMessage,
    requestJson,
    requestBlob,
};
