Read AGENTS.md. It is the entry point for teaching with this repo; follow it.

When changing the StudyLab code itself (not teaching), keep `app/` Python-stdlib-only and the web app
build-free vanilla JS, and test with `STUDYLAB_HOME=<temp dir>` so no real course data is touched:
`python3 tests/run_all.py`.
