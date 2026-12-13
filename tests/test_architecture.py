import json
from dataclasses import replace
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from rhapsode.architecture import Architecture, Source, _spec
from rhapsode.architecture_server import serve
from rhapsode.config import Config

REVISION = "1234" * 10
SOURCE = {"repo": "owner/app", "revision": REVISION, "paths": ["start.py"]}
HOST = "good2.example.com"


def test_spec_requires_citations_within_source_and_known_edge_endpoints():
    source = Source("owner/app", REVISION, ("start.py",))
    answer = {
        "components": [
            {"label": "Client", "kind": "frontend", "path": "start.py", "line": 1, "end_line": 1},
            {"label": "API", "kind": "backend", "path": "start.py", "line": 2, "end_line": 3},
        ],
        "relationships": [{"label": "Fetches item", "origin": 1, "destination": 2}],
    }
    files = {"start.py": ["client", "api", "handler"]}
    spec = _spec(source, files, answer)
    assert spec["meta"]["repository"] == {"url": "https://github.com/owner/app.git", "revision": REVISION}
    assert spec["components"][1]["sources"] == [{"path": "start.py", "line": 2, "end_line": 3}]
    answer["relationships"][0]["destination"] = 3
    with pytest.raises(ValueError, match="known components"):
        _spec(source, files, answer)
    answer["components"][1]["end_line"] = 4
    with pytest.raises(ValueError, match="outside the supplied evidence"):
        _spec(source, files, answer)


@pytest.mark.parametrize("source", [
    {**SOURCE, "repo": "https://github.com/owner/app"},
    {**SOURCE, "repo": "owner/.git"},
    {**SOURCE, "revision": "main"},
    {**SOURCE, "paths": ["../private.txt"]},
])
def test_config_rejects_out_of_scope_sources(source):
    cfg = Config(architecture_base_url="https://diagrams.example.com", architecture_sources=json.dumps({HOST: source}))
    with pytest.raises(ValueError):
        Architecture(cfg)


def test_serves_only_active_pages():
    cfg = Config(architecture_base_url="https://diagrams.example.com")
    architecture = Architecture(cfg)
    path = "/architecture/test.html"
    architecture.pages = {path: b"<html>example</html>"}
    with serve(architecture, port=0) as port:
        url = f"http://127.0.0.1:{port}{path}"
        with urlopen(url, timeout=3) as response:
            assert response.read() == architecture.pages[path]
            assert response.headers["Content-Type"] == "text/html; charset=utf-8"
        with urlopen(Request(url, method="HEAD"), timeout=3) as response:
            assert response.read() == b""
        architecture.pages = {}
        with pytest.raises(HTTPError) as exc:
            urlopen(url, timeout=3)
        assert exc.value.code == 404


def test_config_host_is_case_insensitive():
    cfg = replace(Config(), architecture_base_url="https://diagrams.example.com",
                  architecture_sources=json.dumps({HOST.upper(): SOURCE}))
    assert Architecture(cfg).sources[HOST] == Source("owner/app", REVISION, ("start.py",))
