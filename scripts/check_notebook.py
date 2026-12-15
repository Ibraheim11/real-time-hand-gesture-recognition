"""Execute an infrastructure notebook with the current interpreter explicitly."""

import json
import sys
from pathlib import Path

import nbformat
from jupyter_client import KernelManager
from nbclient import NotebookClient


def execute_smoke_notebook(output: Path, source: Path | None = None) -> dict:
    notebook = nbformat.v4.new_notebook(
        cells=[
            nbformat.v4.new_markdown_cell(
                "# M1 infrastructure smoke test\nNo project model or academic metrics."
            ),
            nbformat.v4.new_code_cell("import sys\nimport numpy as np"),
            nbformat.v4.new_code_cell(
                "assert np.arange(4).sum() == 6\n"
                "print(sys.executable)\nprint(sys.version.split()[0])\nprint('notebook-ok')"
            ),
        ],
        metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
        },
    )
    if source is not None:
        notebook = nbformat.read(source, as_version=4)
    manager = KernelManager(kernel_name="python3")
    manager.kernel_spec.argv = [
        sys.executable,
        "-m",
        "ipykernel_launcher",
        "-f",
        "{connection_file}",
    ]
    try:
        NotebookClient(notebook, km=manager, timeout=90).execute()
    finally:
        if manager.has_kernel:
            manager.shutdown_kernel(now=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, output)
    text = "".join(o.get("text", "") for o in notebook.cells[2].outputs)
    if sys.executable not in text or "notebook-ok" not in text:
        raise RuntimeError("Notebook did not execute with the requested interpreter")
    return {"interpreter": sys.executable, "version": sys.version.split()[0], "result": "PASS"}


if __name__ == "__main__":
    print(json.dumps(execute_smoke_notebook(Path("notebooks/infrastructure-smoke.ipynb"))))
