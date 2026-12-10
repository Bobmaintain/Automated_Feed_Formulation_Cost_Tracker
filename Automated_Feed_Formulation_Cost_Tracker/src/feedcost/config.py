from pathlib import Path
import os

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_DB = Path(os.getenv("FEEDCOST_DB", PROJECT_ROOT / "feedcost.db"))
INGREDIENTS_CSV = Path(os.getenv("FEEDCOST_INGREDIENTS", DATA_DIR / "ingredients.csv"))
SPECIFICATIONS_JSON = Path(os.getenv("FEEDCOST_SPECS", DATA_DIR / "specifications.json"))
