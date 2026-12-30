import csv
import io
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import checklist_cli as cli  # noqa: E402
import verify_manifest as vm  # noqa: E402

DATA = cli.load_rules()


def test_every_rule_is_cited():
    stats = vm.coverage(DATA)
    assert stats["cited"] == stats["rules"]


def test_ids_are_unique_and_fields_valid():
    ids = [r["id"] for r in DATA["rules"]]
    assert len(ids) == len(set(ids))
    for r in DATA["rules"]:
        assert r["basis"] in cli.BASIS_LABEL
        assert r["type"] in {"hold_point", "check"}
        assert set(r["scopes"]) <= set(DATA["scopes"])


def test_manifest_matches():
    assert vm.main([]) == 0


@pytest.mark.parametrize("scope", list(DATA["scopes"]))
def test_each_scope_renders(scope):
    md = cli.to_markdown(DATA, [scope])
    rows = list(csv.DictReader(io.StringIO(cli.to_csv(DATA, [scope]))))
    assert "HOLD POINT" in md
    assert len(rows) == len(cli.select(DATA, [scope]))


def test_scope_filtering():
    ids = {r["id"] for r in cli.select(DATA, ["ada-ramp-retrofit"])}
    assert "S3-HP2" in ids
    assert "S1-HP2" not in ids


def test_unknown_scope_rejected():
    with pytest.raises(ValueError):
        cli.select(DATA, ["bridge-deck"])


def test_csv_formula_text_is_neutralized():
    row = next(csv.DictReader(io.StringIO(cli.to_csv(DATA, ["loop-replacement"], "=1+1"))))
    assert row["project"] == "'=1+1"


def test_traceability_table_is_current():
    import generate_tables as gt
    assert gt.OUT.read_text(encoding="utf-8") == gt.build()
