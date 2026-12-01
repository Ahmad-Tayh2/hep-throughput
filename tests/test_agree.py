import subprocess
import sys


def run(module, tmp_path, *extra):
    out = tmp_path / f"{module}.txt"
    subprocess.run([sys.executable, "-m", f"src.{module}", "--output", str(out), *extra], check=True)
    return out.read_text()


def test_loop_vs_columnar(tmp_path):
    loop = run("impl_loop", tmp_path)
    assert sum(map(int, loop.split())) == 4478  # sample: non-empty histogram
    assert run("impl_columnar", tmp_path) == loop
