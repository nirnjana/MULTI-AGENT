# Submission Inventory

This folder is the complete project submission package. Keep the directory structure unchanged when compressing or uploading it.

## Required artifacts

| Artifact | Location | Status |
|---|---|---|
| Setup and usage guide | `README.md` | Complete |
| Backend source code | `app/` | Complete |
| Frontend source code | `web/` | Complete |
| Automated tests | `tests/` | Complete - 12 tests pass |
| Knowledge-base documents | `knowledge_base/` | Complete - 5 documents |
| Evaluation dataset | `datasets/evaluation.json` | Complete - 10 labelled cases |
| Evaluation scripts | `scripts/evaluate.py`, `scripts/evaluate_api.py` | Complete |
| Architecture documentation | `docs/ARCHITECTURE.md` | Complete |
| Evaluation evidence | `docs/EVALUATION_RESULTS.md` | Complete |
| Demonstration script | `docs/DEMO_SCRIPT.md` | Complete |
| Project report source | `docs/PROJECT_REPORT.md` | Complete |
| Final project report | `output/pdf/Multi_Agent_AI_Project_Report.pdf` | Complete |
| Deployment configuration | `Dockerfile`, `docker-compose.yml`, `render.yaml` | Complete |
| Environment-variable template | `.env.example` | Complete |

## Do not submit

The following local/runtime files are not required in the uploaded archive: `.venv/`, `.pytest_cache/`, `tmp/`, `data/support.db`, `.env`, and Python `__pycache__` folders. They are runtime or QA artifacts rather than source deliverables.

## Final student actions

1. Add any institution-required identity details (student name, student ID, course, supervisor) to the report.
2. Record the demonstration video using `docs/DEMO_SCRIPT.md` if a video is compulsory.
3. Add a public deployment URL only if the marking instructions require a hosted application.
4. Run `python -m pytest -q` and confirm all tests pass before creating the final archive.
5. Submit the project folder as a ZIP while preserving its internal directory structure.
