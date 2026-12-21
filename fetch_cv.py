"""Download the pinned Cross-Vandeth catalogue using the standard library."""

import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
from time import sleep

rev = "0dff1fd32da4a9a0e3c6cff8a0d00bb0445c6e25"


def fetch(n, digest):
    path = Path(f"codes_n_{n}_k_1.json")
    url = (
        f"https://raw.githubusercontent.com/qiskit-community/qiskit-qec/{rev}/"
        f"src/qiskit_qec/codes/codebase/data/base/base_data/n_{n}/{path.name}"
    )
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
        return
    for attempt in range(3):
        try:
            with urlopen(url, timeout=30) as response:
                data = response.read()
            break
        except OSError:
            if attempt == 2:
                raise
            sleep(2**attempt)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected catalogue digest for {path}")
    path.write_bytes(data)
    print("Verified", path)


if __name__ == "__main__":
    manifest = json.loads(Path("cv-results.json").read_bytes())
    if manifest["revision"] != rev:
        raise ValueError("Catalogue revision mismatch")
    for n in range(5, 9):
        fetch(n, manifest["files"][str(n)]["sha256"])
