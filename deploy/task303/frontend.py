"""EdForecast UI entrypoint. The pinned API/release and legacy UI are unchanged."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
# Streamlit prepends this script's directory. Put the repository first so this
# entrypoint's filename cannot shadow the frontend package.
if str(ROOT) in sys.path:
    sys.path.remove(str(ROOT))
sys.path.insert(0, str(ROOT))

from frontend.dashboard import main

if __name__ == "__main__":
    main()
