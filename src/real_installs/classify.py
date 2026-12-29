import re
from importlib.resources import files

HUMAN_INSTALLERS = frozenset({"pip", "uv", "poetry", "pdm", "pipenv", "pipx"})


def group(installer: str, ci: str) -> str:
    """Return "human", "ci" or "other" for one row of pypi.pypi."""
    if ci == "true":
        return "ci"
    if ci == "false" and installer.lower() in HUMAN_INSTALLERS:
        return "human"
    return "other"


def normalize(name: str) -> str:
    """Normalize a package name as PEP 503 does. ClickPy stores names this way."""
    return re.sub(r"[-_.]+", "-", name).lower()


def query_sql() -> str:
    return files("real_installs").joinpath("downloads.sql").read_text()


def query_params(projects: list[str], days: int) -> dict[str, str]:
    """HTTP query parameters for downloads.sql. Values are sent as typed parameters."""
    if not projects:
        raise ValueError("projects must not be empty")
    if not 1 <= days <= 365:
        raise ValueError("days must be between 1 and 365")
    names = sorted({normalize(p) for p in projects})
    quoted = ",".join("'" + n.replace("\\", "\\\\").replace("'", "\\'") + "'" for n in names)
    return {"param_projects": f"[{quoted}]", "param_days": str(days)}
