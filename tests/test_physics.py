import math

import numpy as np
import pytest

from src.physics import bin_edges, invariant_mass, load_config


def test_back_to_back():
    # massless, back-to-back: m = 2*pt
    assert invariant_mass(45.6, 0, 0, 0, 45.6, 0, math.pi, 0) == pytest.approx(91.2)


def test_numpy_matches_math():
    a = np.array([45.6, 0.0, 0.0, 0.0, 45.6, 0.0, math.pi, 0.0])
    assert invariant_mass(*a, xp=np) == invariant_mass(*a.tolist())


def test_config():
    assert load_config()["bins"] == {"n": 30000, "lo": 0.25, "hi": 300.0}


def test_bin_edges_match_numpy():
    b = load_config()["bins"]
    assert bin_edges(b) == np.linspace(b["lo"], b["hi"], b["n"] + 1).tolist()
