import subprocess
import sys

import pytest


def run(module, tmp_path, *extra):
    out = tmp_path / f"{module}.txt"
    subprocess.run([sys.executable, "-m", f"src.{module}", "--output", str(out), *extra], check=True)
    return out.read_text()


def test_loop_vs_columnar(tmp_path):
    loop = run("impl_loop", tmp_path)
    assert sum(map(int, loop.split())) == 4478  # sample: non-empty histogram
    assert run("impl_columnar", tmp_path) == loop


@pytest.mark.parametrize("workers", [1, 4])
def test_parallel(tmp_path, workers):
    assert run("impl_parallel", tmp_path, "--workers", str(workers)) == run("impl_columnar", tmp_path)


def test_cpp(tmp_path):
    # needs `make build` (build/dimuon) first
    out = tmp_path / "cpp.txt"
    subprocess.run(["build/dimuon", "tests/data/sample_10k.root", str(out), "4"], check=True)
    assert out.read_text() == run("impl_columnar", tmp_path)


def test_dask_local(tmp_path):
    assert run("impl_dask", tmp_path, "--workers", "2") == run("impl_columnar", tmp_path)
