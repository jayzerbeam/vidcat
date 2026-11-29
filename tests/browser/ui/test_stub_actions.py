from stub_actions import StubActions

from browser.ui.actions import AppActions


def test_stub_implements_the_app_actions_protocol() -> None:
    """A member gained by AppActions must land in the shared stub too, not just in pyright."""
    assert isinstance(StubActions(), AppActions)
