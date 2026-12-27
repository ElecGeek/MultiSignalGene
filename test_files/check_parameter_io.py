"""Check parameter conversion without opening an audio device or writing audio."""

import argparse
from pathlib import Path
import re
import subprocess
import tempfile


def check_parameters(executable):
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        source = root / "input.txt"
        text = root / "parameters.txt"
        mnemonics = root / "parameters.mnm"
        # Terminate the input channel explicitly so the dry run cannot idle at EOF.
        source.write_text("0 1 OF 440Hz\n0 1 OA 50%\n0 1 OA 0%\n0 1 NQ 0\n", encoding="ascii")
        subprocess.run(
            [str(executable.resolve()), "-i", str(source), "-F", "mnemo",
             "-o", str(text), "-F", "text", "-o", str(mnemonics), "-F", "mnemo"],
            cwd=root, check=True, timeout=15,
        )
        report = text.read_text(encoding="ascii")
        if "Set base frequency" not in report or report.count("Sets the amplitude") != 2:
            raise ValueError("Missing frequency or amplitude in text output")
        commands = [line.split()[:4] for line in mnemonics.read_text(encoding="ascii").splitlines()]
        if [row[1:3] for row in commands[:3]] != [["1", "OF"], ["1", "OA"], ["1", "OA"]]:
            raise ValueError(f"Unexpected channel or command order: {commands}")
        # Frequency and amplitude are quantized by the conversion.
        if not re.fullmatch(r"440(?:\.\d+)?Hz", commands[0][3]):
            raise ValueError(f"Unexpected frequency: {commands[0]}")
        if commands[1][3] not in ("49%", "50%") or commands[2][3] != "0%":
            raise ValueError(f"Unexpected amplitude: {commands[1:3]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    check_parameters(parser.parse_args().executable)
    print("Parameter I/O passed")
