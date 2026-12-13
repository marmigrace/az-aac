"""Exercise the joins between coverage, selectable patterns and executable examples."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_resource_coverage import supporting_modules
from repo_docs import ROOT, load_yaml


def resources():
    return load_yaml(ROOT / "architecture/resource-coverage.yaml")["resources"]


def catalogue():
    entries = load_yaml(ROOT / "architecture/pattern-catalogue.yaml")["patterns"]
    return {e["pattern_doc"]: e for e in entries if e["pattern_doc"]}


def test_patterns_link_to_the_design_registered_for_their_resource():
    entries = catalogue()
    for row in resources():
        for path in row.get("patterns", []):
            assert entries[path]["reference_architecture"] == row["architecture"], path


def test_each_implementation_has_a_selectable_example_consuming_that_module():
    entries = catalogue()
    for row in resources():
        modules = [row["module"]] if row.get("module") else supporting_modules(row)
        examples = set()
        for path in row.get("patterns", []):
            entry = entries[path]
            if entry["terraform_root"]:
                examples.add(entry["terraform_root"])
            examples.update(entry.get("component_roots", []))
        for module in modules:
            example = f"infra/terraform/examples/{Path(module).name}"
            assert example in examples, (module, examples)
            assert (ROOT / example / ".terraform.lock.hcl").is_file(), example
            sources = {
                (config.parent / relative).resolve()
                for config in (ROOT / example).glob("*.tf")
                for relative in re.findall(r'^\s*source\s*=\s*"(\.[^"]+)"', config.read_text(), re.M)
            }
            assert ROOT / module in sources, example


def test_registered_module_and_example_pairs_include_mock_tests():
    for row in resources():
        modules = [row["module"]] if row.get("module") else supporting_modules(row)
        for module in modules:
            for path in (ROOT / module, ROOT / "infra/terraform/examples" / Path(module).name):
                suite = "\n".join(file.read_text() for file in (path / "tests").glob("*.tftest.hcl"))
                assert re.search(r'^mock_provider\s+"(?:azurerm|azapi)"', suite, re.M), path
                assert re.search(r'^run\s+"[^"]+"\s*\{', suite, re.M), path
