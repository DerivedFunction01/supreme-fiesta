#!/usr/bin/env bash
# Lane13 gold staging (acquisition re-route form): the extractor's
# resolution leg rides the edgar acquisition system, vendored into
# the job's pkg.tar.gz (the index-capture exposure form); every fetch
# routes through the host-local SecBroker, whose package roots are
# not on a job's default sys.path.
set -u
cd "$(dirname "$0")"
python3 - <<'PYEOF'
import tarfile
from pathlib import Path
tgz = Path("pkg.tar.gz")
if tgz.exists() and not Path("pkg").exists():
    with tarfile.open(tgz) as tf:
        tf.extractall("pkg", filter="data")
try:
    import selectolax  # noqa: F401
except ImportError:
    import subprocess
    import sys
    subprocess.run([sys.executable, "-m", "pip", "install", "selectolax"],
                   check=False)
PYEOF
export PYTHONPATH="$PWD/pkg:/home/agent/venue-broker/pylibs:/home/agent/venue-broker/pkg${PYTHONPATH:+:$PYTHONPATH}"
python3 stage_extract.py
echo "extract rc=$?"
ls -la *.txt counts.json stage-report.json 2>/dev/null
