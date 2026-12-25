Read AGENTS.md. It is the entry point for teaching with this repo; follow it.

**The rule for every product decision:** the skill tree, and how solid each skill is, are the one truth (`teacher/principles.md`). Before adding or
changing anything, ask: *does it make a skill solid, or show whether it is?* If not, leave it out. When two parts of the app disagree about what's next, the tree wins.

When changing the StudyLab code itself (not teaching), keep `app/` Python-stdlib-only and the web app
build-free vanilla JS, and test with `STUDYLAB_HOME=<temp dir>` so no real course data is touched:
`python3 tests/run_all.py`.
