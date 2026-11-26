"""Execute all module notebooks in place on fresh kernels and enforce clean outputs."""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import nbformat

REPO_ROOT = Path(__file__).resolve().parents[1]

NOTEBOOKS: tuple[Path, ...] = (
    REPO_ROOT / "00_the_misunderstood_p" / "00_the_misunderstood_p.ipynb",
    REPO_ROOT / "01_the_p_hacking_buffet" / "01_the_p_hacking_buffet.ipynb",
    REPO_ROOT / "02_harking_the_noise" / "02_harking_the_noise.ipynb",
    REPO_ROOT / "03_the_inconvenient_outlier" / "03_the_inconvenient_outlier.ipynb",
    REPO_ROOT / "04_the_005_cliff" / "04_the_005_cliff.ipynb",
)


def _setup_isolated_jupyter_env(tmp_dir: Path) -> None:
    """Point Jupyter dirs to ``tmp_dir`` and bind ``python3`` to ``sys.executable``."""
    data_dir = tmp_dir / "data"
    kernel_dir = data_dir / "kernels" / "python3"
    config_dir = tmp_dir / "config"
    runtime_dir = tmp_dir / "runtime"
    ipython_dir = tmp_dir / "ipython"
    for folder in (kernel_dir, config_dir, runtime_dir, ipython_dir):
        folder.mkdir(parents=True, exist_ok=True)

    kernel_spec = {
        "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "Python 3 (ipykernel)",
        "language": "python",
        "metadata": {"debugger": True},
    }
    (kernel_dir / "kernel.json").write_text(json.dumps(kernel_spec), encoding="utf-8")

    os.environ["JUPYTER_PATH"] = str(data_dir)
    os.environ["JUPYTER_DATA_DIR"] = str(data_dir)
    os.environ["JUPYTER_CONFIG_DIR"] = str(config_dir)
    os.environ["JUPYTER_RUNTIME_DIR"] = str(runtime_dir)
    os.environ["IPYTHONDIR"] = str(ipython_dir)


def execute_notebook(nb_path: Path, timeout: int = 300) -> float:
    """Execute one notebook top to bottom in a fresh kernel and validate outputs.

    Parameters
    ----------
    nb_path : Path
        Path to the target ``.ipynb`` file.
    timeout : int, default=300
        Per-cell execution timeout in seconds.

    Returns
    -------
    float
        Wall-clock execution runtime in seconds.
    """
    from nbclient import NotebookClient

    nb = nbformat.read(nb_path, as_version=4)
    client = NotebookClient(
        nb,
        timeout=timeout,
        kernel_name="python3",
        resources={"metadata": {"path": str(nb_path.parent)}},
    )
    t0 = time.perf_counter()
    client.execute()
    elapsed = time.perf_counter() - t0

    nb.metadata.pop("widgets", None)
    for idx, cell in enumerate(nb.cells):
        if cell.cell_type != "code":
            continue
        cleaned_outputs = []
        for out in cell.get("outputs", []):
            otype = out.get("output_type")
            if otype == "error":
                raise RuntimeError(
                    f"Error in {nb_path.name} cell {idx}: {out.get('ename')}: {out.get('evalue')}"
                )
            if otype == "stream" and out.get("name") == "stderr":
                raise RuntimeError(
                    f"Stderr warning in {nb_path.name} cell {idx}:\n{out.get('text')}"
                )
            if otype == "display_data" and "application/vnd.jupyter.widget-view+json" in out.get(
                "data", {}
            ):
                continue
            cleaned_outputs.append(out)
        cell["outputs"] = cleaned_outputs

    nbformat.write(nb, nb_path)
    return elapsed


def main() -> int:
    """Execute all module notebooks and print a runtime summary."""
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    print("Executing notebooks on fresh kernels...")
    timings: list[tuple[str, float]] = []
    with tempfile.TemporaryDirectory(prefix="torture_jup_", ignore_cleanup_errors=True) as tmp:
        _setup_isolated_jupyter_env(Path(tmp))
        for nb_path in NOTEBOOKS:
            if not nb_path.exists():
                print(f"MISSING: {nb_path}")
                return 1
            secs = execute_notebook(nb_path)
            timings.append((nb_path.name, secs))
            print(f"  OK  {nb_path.name:<38} {secs:5.2f}s")

    max_time = max(s for _, s in timings)
    if max_time >= 60.0:
        print(f"WARNING: slowest notebook took {max_time:.2f}s (target < 60s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
