import re
from pathlib import Path

import telperion.api
import telperion.reports


def section():
    text = Path("README.md").read_text()
    assert text.count("\n## Errors\n") == 1
    return re.split(r"\n## |\nStatus:", text.split("\n## Errors\n")[1])[0]


def test_every_exception_has_its_own_bullet():
    names = {n for mod in (telperion.api, telperion.reports) for n, v in vars(mod).items()
             if isinstance(v, type) and issubclass(v, Exception) and v.__module__.startswith("telperion")}
    bullets = [line for line in section().splitlines() if re.match(r"[-*] ", line)]
    for name in sorted(names):
        assert any(re.match(rf"[-*] \W*{name}\b", b) for b in bullets), name


def test_says_where_they_sit():
    assert "ValueError" in section()


def test_the_rest_of_the_readme_is_still_there():
    text = Path("README.md").read_text()
    for line in ("# Telperion", "store.record(signer.sign(report))", "Status: pre-alpha.", "ROADMAP.md"):
        assert line in text
