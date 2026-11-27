import { requestJson } from "./apiRequest.js";

async function getClassCatalog() {
    return requestJson("/classes");
}

export { getClassCatalog };
