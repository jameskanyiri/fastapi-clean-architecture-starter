import ast
from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1] / "app"
COUNTRY_ROOT = APP_ROOT / "features" / "country"


def python_files(path: Path) -> list[Path]:
    return sorted(path.rglob("*.py"))


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text())
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module)
    return imports


def assert_no_forbidden_imports(paths: list[Path], forbidden_prefixes: tuple[str, ...]) -> None:
    violations: list[str] = []
    for path in paths:
        for module in imported_modules(path):
            if any(module == prefix or module.startswith(f"{prefix}.") for prefix in forbidden_prefixes):
                violations.append(f"{path.relative_to(APP_ROOT)} imports {module}")
    assert violations == []


def test_domain_layer_is_framework_and_adapter_free():
    assert_no_forbidden_imports(
        python_files(COUNTRY_ROOT / "domain"),
        (
            "fastapi",
            "sqlalchemy",
            "app.features.country.api",
            "app.features.country.application",
            "app.features.country.infrastructure",
        ),
    )


def test_application_layer_does_not_depend_on_frameworks_or_adapters():
    assert_no_forbidden_imports(
        python_files(COUNTRY_ROOT / "application"),
        (
            "fastapi",
            "sqlalchemy",
            "app.features.country.api",
            "app.features.country.infrastructure",
        ),
    )


def test_infrastructure_layer_does_not_depend_on_http_api():
    assert_no_forbidden_imports(
        python_files(COUNTRY_ROOT / "infrastructure"),
        (
            "fastapi",
            "app.features.country.api",
        ),
    )


def test_core_does_not_depend_on_features():
    assert_no_forbidden_imports(
        python_files(APP_ROOT / "core"),
        ("app.features",),
    )
