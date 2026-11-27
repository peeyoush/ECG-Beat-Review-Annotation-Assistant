# ECG Annotator — security and privacy notes (B6)

## Intended operating mode

The current build is a local coursework demonstration. Run Uvicorn bound to
`127.0.0.1` and do not expose this unauthenticated API to the public internet
or a shared network. Authentication and user/tenant isolation are not part of
this MVP contract and must be added before any multi-user or public deployment.

## Data stored

- The CSV upload and annotation text are read by the API for parsing; the
  original uploaded file bytes are not saved as files by the B5 ingestion flow.
- The resampled one-dimensional ECG signal is stored in PostgreSQL as a
  zlib-compressed binary blob (`ecg_records.signal_blob`). Compression is not
  encryption. Anyone with database access can recover the waveform.
- Beat positions, annotation-derived RR values, model outputs, review state,
  warnings and record metadata are stored in `ecg_beats` / `ecg_records`.
- The configured retention period is 168 hours (7 days). Expiry cleanup is
  opportunistic: it runs when a database-backed API request obtains a session.
  It is not a guaranteed scheduled deletion service while the app is idle.
- The DELETE record endpoint is the immediate user-requested deletion path;
  record/beat deletion uses the database relationship and foreign-key cascade.

## Logging

Application code and diagnostics must not log ECG sample arrays, uploaded file
contents, annotation file contents, database URLs, passwords, or model artifact
contents. Log request IDs, route names, error codes and timing only. Never paste
`.env` contents or database credentials into issue reports or screenshots.

## Upload controls

The current configuration uses a combined upload cap of 100 MiB. The API reads
only up to the configured cap plus one byte and rejects requests that exceed
it. Keep the limit explicit and review it before increasing it.

## Model and clinical-use boundary

Until B7 loads the frozen M7 artifact, `stub-v1` is a deterministic placeholder.
Its labels and probabilities are not classifier results. The app is an
educational and annotation-assistance demonstration, not a diagnostic tool.
A human reviewer remains responsible for accepting or changing annotations.

## Before any public deployment

1. Add authentication, authorization and per-user record ownership.
2. Use TLS and restrict CORS to the exact deployed frontend origin.
3. Encrypt database storage and backups at rest; manage keys outside the repo.
4. Use a scheduled retention/deletion worker and test backup-retention policy.
5. Add request throttling and operational monitoring appropriate to deployment.
6. Perform a security review of dependencies, upload parsing and database access.
7. Confirm applicable privacy, institutional and legal requirements.
