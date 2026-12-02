import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import os
os.environ["CLAIMS_REGISTER"] = "fixtures/redteam/claims-register.fixture.yaml"
