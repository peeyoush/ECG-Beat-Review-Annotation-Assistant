# Decisions

- Initial upload is CSV signal + annotation text only; WFDB is postponed.
- Automatic R-peak detection is postponed; supplied beat positions are required.
- Processing grid is 360 Hz and model input is the frozen 17-feature M2 Version A contract.
- PostgreSQL is the application database. SQLite is used only by isolated integration tests.
- The current pipeline is deterministic `stub-v1`; its values are demonstration placeholders, never model performance.
- CSV/JSON export is enabled; PhysioNet `.atr` export remains disabled until mapping and round-trip tests are approved.
- Records expire after 168 hours and can be deleted manually.
