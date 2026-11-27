# Architecture

The React client calls the FastAPI service under `/api/v1`. B3 parses the uploaded signal CSV and annotation text. B4 creates inclusive 201-sample MLII windows and the frozen M2 Version A 17-feature matrix. B5 stores the resampled signal as compressed float32 bytes in PostgreSQL and stores one beat row per annotation, including prediction, probabilities, RR values, QC flags and review state. Human corrections update the final label and review fields; model outputs remain separately preserved.

