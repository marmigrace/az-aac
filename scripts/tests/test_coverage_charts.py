import sys
from pathlib import Path
from xml.dom import minidom

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from coverage_charts import domain_svg, summary_svg  # noqa: E402

NONE = ["–"] * 11


def cell(**kw):
    c = list(NONE)
    for key, i in {"ra": 1, "pattern": 2, "module": 3, "policy": 5, "standard": 6, "runbook": 8, "proof": 10}.items():
        if key in kw:
            c[i] = kw[key]
    return c


CELLS = [cell(ra="✓", pattern="1", module="✓", standard="✓"), cell(ra="✓"), cell()]
STATUSES = ["reference architecture only", "built, not tested in Azure", "tested in Azure 2026-12-10"]


def test_summary_is_valid_svg_and_prints_the_numbers():
    svg = summary_svg(CELLS, STATUSES)
    minidom.parseString(svg)
    assert "2 of 3  (67%)" in svg  # reference architecture
    assert "1 of 3  (33%)" in svg  # terraform module
    assert "0 of 3  (0%)" in svg  # tested in Azure
    assert "Programme: 3 topics by status" in svg
    assert "Tested in Azure: 1" in svg


def test_domain_grid_counts_each_domain_and_shades_by_share():
    rows = [("Data", CELLS[0]), ("Data", CELLS[1]), ("Net", CELLS[2])]
    svg = domain_svg(rows)
    minidom.parseString(svg)
    assert "2 of 2" in svg  # Data has reference architectures
    assert "1 of 2" in svg  # Data has a module
    assert "0 of 1" in svg  # Net has nothing
    assert "Data: 2 of 2 reference architecture" in svg  # description for screen readers


def test_text_is_escaped():
    svg = domain_svg([("R&D <x>", CELLS[0])])
    minidom.parseString(svg)
    assert "R&amp;D &lt;x&gt;" in svg


def test_every_chart_has_a_title_and_description():
    for svg in (summary_svg(CELLS, STATUSES), domain_svg([("Data", CELLS[0])])):
        assert "<title" in svg and "<desc" in svg and 'role="img"' in svg
