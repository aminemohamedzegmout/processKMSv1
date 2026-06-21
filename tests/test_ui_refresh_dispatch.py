"""Structural tests for ui_infra/ui_refresh.py dispatch coverage.

The sidebar restructure (commit 116981c) renamed six canonical page names.
These tests parse the source with ``ast`` so they check actual dict keys
rather than a raw substring search, giving precise regression protection
without needing to import tkinter.

Also verifies that ui.py's ``is_page_active`` resolves NAV_ALIASES so that
tab-refresh guards written against old page names still fire for the new names.
"""
import ast
import pathlib

_ROOT = pathlib.Path(__file__).resolve().parents[1]
_REFRESH_SRC = (_ROOT / 'ui_infra' / 'ui_refresh.py').read_text()
_UI_SRC = (_ROOT / 'ui.py').read_text()
_FRAMEWORK_SRC = (_ROOT / 'pages' / 'framework_page.py').read_text()
_HOME_SRC = (_ROOT / 'pages' / 'home_page.py').read_text()

_NEW_PAGES = ['Dashboard', 'Framework Health', 'My Tasks', 'Reports', 'Review & Approve', 'Administration']
_OLD_PAGES = ['Home', 'Framework', 'My Work', 'Insights', 'Governance', 'Admin']


def _string_keys_from_return_dict(source, func_name):
    """Return the set of string literal keys in the dict returned by ``func_name``."""
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            for stmt in ast.walk(node):
                if isinstance(stmt, ast.Return) and isinstance(stmt.value, ast.Dict):
                    return {
                        k.value for k in stmt.value.keys
                        if isinstance(k, ast.Constant) and isinstance(k.value, str)
                    }
    return set()


def _string_keys_from_local_dict(source, func_name, var_name):
    """Return string literal keys from a local dict assignment inside ``func_name``."""
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            for stmt in ast.walk(node):
                if (
                    isinstance(stmt, ast.Assign)
                    and any(
                        isinstance(t, ast.Name) and t.id == var_name
                        for t in stmt.targets
                    )
                    and isinstance(stmt.value, ast.Dict)
                ):
                    return {
                        k.value for k in stmt.value.keys
                        if isinstance(k, ast.Constant) and isinstance(k.value, str)
                    }
    return set()


def test_refresh_dispatch_covers_new_canonical_page_names():
    """Every renamed page must be a key in _refresh_dispatch."""
    keys = _string_keys_from_return_dict(_REFRESH_SRC, '_refresh_dispatch')
    for page in _NEW_PAGES:
        assert page in keys, (
            f"'{page}' is missing from _refresh_dispatch in ui_infra/ui_refresh.py — "
            "role-switch refresh will be silently skipped for this page"
        )


def test_refresh_dispatch_still_covers_legacy_page_names():
    """Legacy names must remain for backwards-compatible callers."""
    keys = _string_keys_from_return_dict(_REFRESH_SRC, '_refresh_dispatch')
    for page in _OLD_PAGES:
        assert page in keys, (
            f"Legacy name '{page}' was removed from _refresh_dispatch"
        )


def test_tab_pages_dict_in_role_change_refresh_includes_new_names():
    """Reports, Review & Approve, and Administration must be keys in the
    _TAB_PAGES local dict so tab-access is re-enforced on role switch."""
    keys = _string_keys_from_local_dict(
        _REFRESH_SRC, 'refresh_current_page_after_role_change', '_TAB_PAGES'
    )
    for page in ('Reports', 'Review & Approve', 'Administration'):
        assert page in keys, (
            f"'{page}' missing from _TAB_PAGES in refresh_current_page_after_role_change"
        )


def test_no_debug_prints_in_refresh_functions():
    """refresh_current_page_after_role_change must not contain debug print calls."""
    tree = ast.parse(_REFRESH_SRC)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == 'refresh_current_page_after_role_change':
            for child in ast.walk(node):
                if isinstance(child, ast.Call):
                    func = child.func
                    name = func.id if isinstance(func, ast.Name) else None
                    assert name != 'print', (
                        "debug print() call found in refresh_current_page_after_role_change — "
                        "remove it before merging to main"
                    )
            return
    raise AssertionError("refresh_current_page_after_role_change not found in ui_infra/ui_refresh.py")


def test_is_page_active_resolves_nav_aliases():
    """is_page_active must reference NAV_ALIASES so old-name guards in tab
    refresh methods fire when current_page_name holds a new canonical name."""
    tree = ast.parse(_UI_SRC)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == 'is_page_active':
            source_segment = ast.get_source_segment(_UI_SRC, node)
            assert source_segment is not None
            assert 'NAV_ALIASES' in source_segment, (
                "is_page_active does not consult NAV_ALIASES — "
                "tab-refresh guards using old names will still return early "
                "when current_page_name holds a new canonical name"
            )
            return
    raise AssertionError("is_page_active not found in ui.py")


def test_status_text_keys_uses_safe_get():
    """Inside function bodies, _STATUS_TEXT_KEYS must not be accessed with a
    non-literal key (e.g. a variable) via direct subscript, which would raise
    KeyError on unexpected status values. Using .get() with a literal-key
    fallback is allowed."""
    tree = ast.parse(_FRAMEWORK_SRC)
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for child in ast.walk(node):
            if not isinstance(child, ast.Subscript):
                continue
            val = child.value
            if not (isinstance(val, ast.Name) and val.id == '_STATUS_TEXT_KEYS'):
                continue
            # Allow literal-key access like _STATUS_TEXT_KEYS['attention'] used
            # as a safe fallback; only flag variable-key access.
            slice_node = child.slice
            if isinstance(slice_node, ast.Constant):
                continue
            func_name = node.name
            raise AssertionError(
                f"Direct subscript _STATUS_TEXT_KEYS[<variable>] found in {func_name} "
                "at pages/framework_page.py — use .get() with a fallback to "
                "avoid KeyError on unexpected status values"
            )


def test_format_relative_time_catches_value_error_only():
    """_format_relative_time must catch ValueError from fromisoformat, not
    the broad Exception which would silently swallow programming errors."""
    tree = ast.parse(_HOME_SRC)
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef) or node.name != '_format_relative_time':
            continue
        for child in ast.walk(node):
            if not isinstance(child, ast.ExceptHandler):
                continue
            if child.type is None:
                raise AssertionError(
                    "_format_relative_time has a bare 'except:' clause — "
                    "use 'except ValueError:' to narrow the catch"
                )
            exc_name = child.type.id if isinstance(child.type, ast.Name) else None
            if exc_name == 'Exception':
                raise AssertionError(
                    "_format_relative_time catches 'Exception' broadly — "
                    "use 'except ValueError:' instead so programming errors surface"
                )
        return
    raise AssertionError("_format_relative_time not found in pages/home_page.py")
