"""`app/presence.py` est le même dans les huit workers (chacun construit son image depuis son dossier) ; la
référence est celui de worker/document_process."""

from pathlib import Path

WORKER = Path(__file__).resolve().parents[2]


def test_the_presence_module_is_the_canonical_one():
    canonical = WORKER / "document_process" / "app" / "presence.py"
    copy = Path(__file__).resolve().parents[1] / "app" / "presence.py"
    assert copy.read_text() == canonical.read_text(), f"cp {canonical} {copy}"
