import json
from pathlib import Path

globals().update(json.loads((Path(__file__).parent / "data.json").read_text("utf-8")))
