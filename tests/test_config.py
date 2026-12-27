import json

import pytest

from src.netwatch.config import load_hosts


def write(tmp_path, content):
    path = tmp_path / "hosts.json"
    path.write_text(content if isinstance(content, str) else json.dumps(content))
    return path


def test_valid_config_loads(tmp_path):
    path = write(tmp_path, {"hosts": [{"name": "A", "address": "1.1.1.1"}]})
    assert load_hosts(path) == [{"name": "A", "address": "1.1.1.1"}]


def test_missing_file_exits_cleanly(tmp_path):
    with pytest.raises(SystemExit):
        load_hosts(tmp_path / "nope.json")


def test_invalid_json_exits_cleanly(tmp_path):
    with pytest.raises(SystemExit):
        load_hosts(write(tmp_path, '{"hosts": [}'))


@pytest.mark.parametrize("content", [
    {"hosts": []},
    {"servers": []},
    [],
    {"hosts": [{"name": "A"}]},
    {"hosts": ["not-a-dict"]},
])
def test_bad_structure_exits_cleanly(tmp_path, content):
    with pytest.raises(SystemExit):
        load_hosts(write(tmp_path, content))


def test_bundled_example_config_is_valid():
    from src.netwatch.config import CONFIG_DIR
    assert len(load_hosts(CONFIG_DIR / "hosts.example.json")) >= 3
