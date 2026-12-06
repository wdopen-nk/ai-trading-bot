from importlib import import_module
from importlib.metadata import version


def test_installed_package_is_importable() -> None:
    """The documented editable install exposes the package and its metadata."""
    assert import_module("ai_trading_bot").__name__ == "ai_trading_bot"
    assert version("ai-trading-bot") == "0.1.0"
