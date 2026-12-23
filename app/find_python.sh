# Sourced by ./start and ./labctl: sets PY to a Python >= 3.10 (STUDYLAB_PYTHON wins).
PY="${STUDYLAB_PYTHON:-}"
if [ -z "$PY" ]; then
  for c in python3 python3.14 python3.13 python3.12 python3.11 python3.10 python; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
      PY="$(command -v "$c")"; break
    fi
  done
fi
if [ -z "$PY" ]; then
  echo "StudyLab needs Python 3.10 or newer (no extra packages). Install it, or set STUDYLAB_PYTHON=/path/to/python3." >&2
  exit 1
fi
