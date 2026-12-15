"""Shared helpers for the repository validators."""

from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    block, _, _ = text[4:].partition("\n---\n")
    return yaml.load(block, Loader=_Loader)


class _Loader(yaml.SafeLoader):
    """Keep dates as strings so JSON Schema can validate them."""


_Loader.yaml_implicit_resolvers = {
    key: [r for r in resolvers if r[0] != "tag:yaml.org,2002:timestamp"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_yaml(path):
    return yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader)


class UniqueLoader(_Loader):
    """Reject duplicate keys before PyYAML can silently discard a decision."""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(node.value) != len(result):
            raise ValueError(f"duplicate YAML key near line {node.start_mark.line + 1}")
        return result


def load_unique_yaml(path):
    return yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)


def schema_errors(data, schema_name, label):
    schema = yaml.safe_load((ROOT / "schemas" / schema_name).read_text())
    validator = jsonschema.Draft202012Validator(
        schema, format_checker=jsonschema.FormatChecker()
    )
    return [
        f"{label}: {'/'.join(map(str, e.path)) or '(root)'}: {e.message}"
        for e in validator.iter_errors(data)
    ]


def finish(errors, name):
    for error in errors:
        print(error)
    print(f"{name}: {'FAIL, ' + str(len(errors)) + ' error(s)' if errors else 'OK'}")
    raise SystemExit(1 if errors else 0)
