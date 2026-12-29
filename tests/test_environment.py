import sys
from io import BytesIO
from pathlib import Path

import ipykernel
import notebook
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure
from scipy.special import expit
from sklearn.metrics import confusion_matrix

import bank_fraud


def test_runtime():
    root = Path(__file__).resolve().parents[1]
    assert sys.version_info[:2] == (3, 12)
    assert Path(sys.prefix).samefile(root / ".venv")
    assert sys.prefix != sys.base_prefix
    assert Path(bank_fraud.__file__).is_relative_to(root / "src")
    assert ipykernel.__version__ and notebook.__version__


def test_analysis_stack():
    # Fixed toy values exercise numerical libraries without fitting a model.
    frame = pd.DataFrame({"amount": [10, 20, 30]})
    assert np.mean(frame["amount"]) == 20
    assert expit(0) == 0.5
    assert confusion_matrix([0, 1], [0, 0]).tolist() == [[1, 0], [1, 0]]
    figure = Figure()
    sns.histplot(data=frame, x="amount", bins=3, ax=figure.subplots())
    output = BytesIO()
    figure.savefig(output, format="png")
    assert output.getvalue().startswith(b"\x89PNG")
