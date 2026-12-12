"""Keep test scratch files in a fresh, ignored workspace directory."""

import tempfile


def pytest_configure(config):
    if config.option.basetemp is None:
        scratch = config.rootpath / "tmp"
        scratch.mkdir(exist_ok=True)
        config.option.basetemp = tempfile.mkdtemp(prefix="pytest-", dir=scratch)
