"""Run generated CadQuery code and clean up model replies.

Same behaviour as the code used for the paper runs: the code is executed with
``exec`` in a child process, stdout is captured, and a traceback is returned on
failure. Generated code is untrusted: run the baselines in a sandbox or
container.
"""
from __future__ import annotations

import contextlib
import io
import queue as queue_module
import traceback
from multiprocessing import Process, Queue


def run_process(code: str, timeout: float = 60) -> dict[str, object]:
    """Execute ``code`` in a child process.

    Returns ``{"exit_code": 0|1|2, "output": str}``: 0 on success, 1 when the
    code raised (output ends with the traceback) or the process crashed, 2 on
    timeout.
    """
    queue: Queue = Queue()
    process = Process(target=run_code, args=(code, queue))
    process.start()
    process.join(timeout)
    if process.is_alive():
        process.terminate()
        process.join()
        return {"exit_code": 2, "output": "Execution timed out."}
    try:
        output = queue.get(timeout=10)
    except queue_module.Empty:
        # The child died without reporting (e.g. a crash in OpenCascade). The
        # original code waited here forever.
        return {
            "exit_code": 1,
            "output": f"An exception occurred:\nProcess crashed (exit code {process.exitcode}).",
        }
    return {"exit_code": output[0], "output": output[1]}


def run_code(code: str, queue: Queue) -> None:
    buffer = io.StringIO()
    exit_code = 0
    with contextlib.redirect_stdout(buffer):
        try:
            exec(code, {})
        except Exception:
            buffer.write("An exception occurred:\n")
            buffer.write(traceback.format_exc())
            exit_code = 1
    queue.put((exit_code, buffer.getvalue()))


def codestring_refine(code_string: str) -> str:
    """Keep the last ```python``` block of a reply and drop display calls."""
    strings_to_remove = [".show()", "show_object", "```python", "```"]

    code_blocks = []
    current_block: list = []
    inside_block = False
    for line in code_string.splitlines():
        if line.strip().startswith("```python"):
            current_block = []
            inside_block = True
        elif line.strip() == "```":
            if inside_block:
                code_blocks.append("\n".join(current_block))
                inside_block = False
        elif inside_block:
            current_block.append(line)

    content_to_process = code_blocks[-1] if code_blocks else code_string
    return "\n".join(
        line
        for line in content_to_process.splitlines()
        if not any(s in line for s in strings_to_remove)
    )
