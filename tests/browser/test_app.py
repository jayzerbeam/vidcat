from browser.app import _BULK_ACTION_PROMPTS
from browser.metadata import BulkAction


def test_every_bulk_action_has_an_input_prompt() -> None:
    """A new BulkAction must not silently fall through to a stale dialog title."""
    assert set(_BULK_ACTION_PROMPTS) == set(BulkAction)
