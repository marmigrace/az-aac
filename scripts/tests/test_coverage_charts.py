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
    svg = summary_svg(CELLS, STATUSES, "light")
    minidom.parseString(svg)
    assert "2 of 3  (67%)" in svg  # reference architecture
    assert "1 of 3  (33%)" in svg  # terraform module
    assert "0 of 3  (0%)" in svg  # tested in Azure
    assert "Programme: 3 topics by status" in svg
    assert "Tested in Azure: 1" in svg


def test_domain_grid_counts_each_domain_and_shades_by_share():
    rows = [("Data", CELLS[0]), ("Data", CELLS[1]), ("Net", CELLS[2])]
    svg = domain_svg(rows, "light")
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
    for svg in (summary_svg(CELLS, STATUSES, "light"), domain_svg([("Data", CELLS[0])])):
        assert "<title" in svg and "<desc" in svg and 'role="img"' in svg


def test_dark_chart_uses_the_dark_tokens_and_green_is_only_for_proof():
    from coverage_charts import TOKENS

    dark, light = TOKENS["dark"], TOKENS["light"]
    svg = summary_svg(CELLS[:1] + [cell(proof="2026-12-10")], STATUSES, "dark")
    assert dark["bg"] in svg and light["bg"] not in svg
    proven = svg.count(dark["ok"])
    plain = summary_svg(CELLS, STATUSES[:2], "light").count(light["ok"])
    assert plain == 1  # only the legend swatch outline, because nothing is proven
    assert proven > plain  # a tested resource adds a green bar and a green strip segment


def test_warm_appears_only_in_the_stripe():
    from coverage_charts import TOKENS

    svg = domain_svg([("Data", CELLS[0])], "light")
    assert svg.count(TOKENS["light"]["warm"]) == 1


def test_all_registered_programme_topics_have_a_chart_segment():
    from check_resource_coverage import REGISTER, ROOT, load_yaml, status
    from coverage_charts import status_counts

    topics = [r for r in load_yaml(ROOT / REGISTER)["resources"] if r["programme"]]
    counts = status_counts([status(r, r.get("azure_proof")) for r in topics])
    assert sum(count for _, _, _, count in counts) == len(topics)
