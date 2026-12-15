"""Exercise only the file reservation primitive on synthetic temporary paths."""

import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from src.evaluation.final_test import _claim_access


@pytest.mark.parametrize("prior", [b"", b'{"completed":false}', b'{"completed":true}'])
def test_preserve_prior_claim(tmp_path, prior):
    path = tmp_path / "synthetic.json"
    path.write_bytes(prior)
    with pytest.raises(PermissionError):
        _claim_access(path, {"synthetic": True})
    assert path.read_bytes() == prior


def test_one_writer(tmp_path):
    path = tmp_path / "synthetic.json"

    def attempt(number):
        try:
            _claim_access(path, {"writer": number})
            return number
        except PermissionError:
            return None

    with ThreadPoolExecutor(max_workers=4) as pool:
        winners = [n for n in pool.map(attempt, range(8)) if n is not None]
    assert winners == [json.loads(path.read_text())["writer"]]
