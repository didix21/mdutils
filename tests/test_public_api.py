import importlib
import inspect

import pytest

import mdutils
from mdutils import Header, HeaderStyle

PUBLIC_PACKAGES = ["mdutils", "mdutils.tools", "mdutils.fileutils", "mdutils.elements"]


@pytest.mark.parametrize("package_name", PUBLIC_PACKAGES)
def test_every_name_in_all_can_be_imported(package_name):
    package = importlib.import_module(package_name)
    for name in package.__all__:
        namespace: dict[str, object] = {}
        exec(f"from {package_name} import {name}", namespace)
        assert namespace[name] is getattr(package, name)


@pytest.mark.parametrize("package_name", PUBLIC_PACKAGES)
def test_all_exports_no_modules(package_name):
    package = importlib.import_module(package_name)
    for name in package.__all__:
        assert not inspect.ismodule(getattr(package, name)), f"{package_name}.{name} is a module"


@pytest.mark.parametrize("package_name", PUBLIC_PACKAGES)
def test_all_is_sorted_and_has_no_duplicates(package_name):
    names = importlib.import_module(package_name).__all__
    assert names == sorted(set(names))


def test_root_exports_everything_mdutils_tools_exports_except_exceptions():
    tools = importlib.import_module("mdutils.tools")
    expected = {name for name in tools.__all__ if not issubclass(getattr(tools, name), Exception)}
    assert expected <= set(mdutils.__all__)


def test_star_import_gives_exactly_all():
    namespace: dict[str, object] = {}
    exec("from mdutils import *", namespace)
    assert set(namespace) - {"__builtins__"} == set(mdutils.__all__)


def test_private_shared_package_is_not_exported():
    assert "_shared" not in mdutils.__all__
    assert not any(
        name.startswith("_") for package in PUBLIC_PACKAGES for name in importlib.import_module(package).__all__
    )


def test_elements_exports_the_same_align():
    assert importlib.import_module("mdutils.elements").Align is mdutils.Align


def test_header_from_package_root():
    assert str(Header(1, "x", HeaderStyle.ATX)) == "\n# x\n"


def test_module_paths_still_import():
    from mdutils.fileutils.fileutils import MarkDownFile
    from mdutils.tools.Header import Header as ModuleHeader
    from mdutils.tools.Link import Inline, Reference
    from mdutils.tools.Table import Table

    assert ModuleHeader is mdutils.Header
    assert Table is mdutils.Table
    assert Inline is mdutils.Inline
    assert Reference is mdutils.Reference
    assert MarkDownFile is mdutils.MarkDownFile
