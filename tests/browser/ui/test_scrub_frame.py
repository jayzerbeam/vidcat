import tkinter as tk
from pathlib import Path

import pytest
from stub_actions import StubActions

from browser.ui.actions import UiContext
from browser.ui.scrub_frame import ScrubFrame
from browser.ui.state import UiState


@pytest.fixture
def root():
    window = tk.Tk()
    yield window
    window.destroy()


@pytest.fixture
def frame(root: tk.Tk):
    ctx = UiContext(state=UiState(root, thumb_interval=0, thumb_height=0), actions=StubActions())
    frame = ScrubFrame(root, ctx)
    yield frame
    frame.destroy()


def simulate_scrubbed(frame: ScrubFrame, path: Path) -> None:
    """Leave the widget as a loaded and scrubbed video does: enabled bar, stale fraction."""
    frame._path = path
    frame._duration_ms = 60_000.0
    frame._widgets.seek.state(["!disabled"])
    frame._widgets.seek.set(0.6)
    assert frame._widgets.seek.get() == 0.6


def test_load_resets_seek_while_scale_is_disabled(frame: ScrubFrame, tmp_path: Path) -> None:
    simulate_scrubbed(frame, tmp_path / "a.mp4")

    frame.load(tmp_path / "b.mp4")

    # the scale is disabled at this moment, where set() is a no-op
    assert "disabled" in frame._widgets.seek.state()
    assert frame._widgets.seek.get() == 0.0


def test_clear_resets_seek_while_scale_is_disabled(frame: ScrubFrame, tmp_path: Path) -> None:
    simulate_scrubbed(frame, tmp_path / "a.mp4")

    frame.clear()

    assert "disabled" in frame._widgets.seek.state()
    assert frame._widgets.seek.get() == 0.0


def test_loaded_video_reports_zero_ms_at_reset_seek(frame: ScrubFrame, tmp_path: Path) -> None:
    simulate_scrubbed(frame, tmp_path / "a.mp4")
    frame.load(tmp_path / "b.mp4")

    frame._apply_loaded(frame._load_seq, 60.0, 30.0, None)

    # a stale 0.6 fraction would report 36000 ms into the newly loaded 60 s video
    assert frame._current_ms() == 0


def test_load_and_clear_reset_the_same_player_state(frame: ScrubFrame, tmp_path: Path) -> None:
    """load() and clear() share one reset, so they must leave identical state apart from the path."""
    simulate_scrubbed(frame, tmp_path / "a.mp4")

    frame.load(tmp_path / "b.mp4")
    after_load = (
        frame._path,
        frame._duration_ms,
        frame._frame_rate,
        frame._current_frame,
        "disabled" in frame._widgets.seek.state(),
        frame._widgets.seek.get(),
        "disabled" in frame._widgets.open.state(),
    )
    assert after_load == (tmp_path / "b.mp4", 0.0, None, None, True, 0.0, True)

    frame.clear()
    after_clear = (
        frame._path,
        frame._duration_ms,
        frame._frame_rate,
        frame._current_frame,
        "disabled" in frame._widgets.seek.state(),
        frame._widgets.seek.get(),
        "disabled" in frame._widgets.open.state(),
    )
    assert after_clear == (None, 0.0, None, None, True, 0.0, True)
