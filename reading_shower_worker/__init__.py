from pathlib import Path
import sys

__path__ = [str(Path(__file__).resolve().parent.parent / "worker")]
sys.modules["worker"] = sys.modules[__name__]
