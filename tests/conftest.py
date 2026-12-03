import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import config as C  # noqa: E402


@pytest.fixture(scope="session")
def apps():
    return pd.read_csv(C.ATS)


@pytest.fixture(scope="session")
def reqs():
    return pd.read_csv(C.REQUISITIONS)
