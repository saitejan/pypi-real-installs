import pytest

from real_installs.classify import group, normalize, query_params, query_sql


@pytest.mark.parametrize(
    ("installer", "ci", "expected"),
    [
        ("pip", "false", "human"),
        ("uv", "false", "human"),
        ("poetry", "false", "human"),
        ("pdm", "false", "human"),
        ("pipenv", "false", "human"),
        ("pipx", "false", "human"),
        ("PIP", "false", "human"),
        ("pip", "true", "ci"),
        ("uv", "true", "ci"),
        ("", "true", "ci"),
        ("pip", "unknown", "other"),
        ("", "false", "other"),
        ("bandersnatch", "false", "other"),
        ("devpi", "false", "other"),
        ("Nexus", "false", "other"),
        ("Browser", "false", "other"),
        ("requests", "false", "other"),
        ("setuptools", "false", "other"),
    ],
)
def test_group(installer, ci, expected):
    assert group(installer, ci) == expected


def test_sample_rows_sum_by_group():
    rows = [
        ("", "false", 904),
        ("bandersnatch", "false", 237),
        ("Browser", "false", 178),
        ("requests", "false", 118),
        ("pip", "false", 39),
        ("pip", "true", 6),
        ("uv", "false", 2),
    ]
    totals = {"human": 0, "ci": 0, "other": 0}
    for installer, ci, n in rows:
        totals[group(installer, ci)] += n
    assert totals == {"human": 41, "ci": 6, "other": 1437}


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("requests", "requests"),
        ("Typing_Extensions", "typing-extensions"),
        ("zope.interface", "zope-interface"),
        ("a__b--c..d", "a-b-c-d"),
    ],
)
def test_normalize(name, expected):
    assert normalize(name) == expected


def test_query_params_normalizes_sorts_and_dedupes():
    params = query_params(["Requests", "mcp_lockfile", "requests"], 30)
    assert params == {"param_projects": "['mcp-lockfile','requests']", "param_days": "30"}


def test_query_params_escapes_quotes():
    params = query_params(["a'b\\c"], 1)
    assert params["param_projects"] == "['a\\'b\\\\c']"


@pytest.mark.parametrize("days", [0, 366])
def test_query_params_rejects_bad_days(days):
    with pytest.raises(ValueError):
        query_params(["requests"], days)


def test_query_params_rejects_empty_list():
    with pytest.raises(ValueError):
        query_params([], 30)


def test_query_sql_uses_typed_parameters():
    sql = query_sql()
    assert "{projects:Array(String)}" in sql
    assert "{days:UInt16}" in sql
    assert "GROUP BY date, project, installer, ci" in sql
