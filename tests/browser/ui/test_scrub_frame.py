import tkinter as tk
from pathlib import Path
from typing import Any

import pytest
from PIL import Image
from stub_actions import StubActions

import browser.ui.scrub_frame as scrub_frame_module
from browser.ui.actions import UiContext
from browser.ui.scrub_frame import ScrubFrame, _fit_frame, _ScrubRequest
from browser.ui.state import UiState


class FakeFrame:
    """PIL image double: resize records the call and returns a frame at the requested size."""

    def __init__(self, size: tuple[int, int]) -> None:
        self.size = size
        self.resizes: list[tuple[tuple[int, int], object]] = []

    def resize(self, size: tuple[int, int], resample: object) -> FakeFrame:
        self.resizes.append((size, resample))
        return FakeFrame(size)


class FakeReader:
    """VideoReader double: always the same 1920x1080 frame, counting decodes."""

    duration = 60.0
    fps = 30.0

    def __init__(self) -> None:
        self.frame = FakeFrame((1920, 1080))
        self.frame_at_calls = 0

    def frame_at(self, time_s: float) -> FakeFrame:
        self.frame_at_calls += 1
        return self.frame

    def close(self) -> None:
        pass


def patch_reader(monkeypatch: pytest.MonkeyPatch) -> list[FakeReader]:
    """Swap the worker's reader for fakes; the list collects what it constructed, in order."""
    created: list[FakeReader] = []

    def factory(path: Path) -> FakeReader:
        reader = FakeReader()
        created.append(reader)
        return reader

    monkeypatch.setattr(scrub_frame_module, "VideoReader", factory)
    return created


def next_result(frame: ScrubFrame, timeout: float = 2.0) -> tuple[Any, ...]:
    """One worker result straight off the queue; the after-poller never runs without a main loop."""
    return frame._results.get(timeout=timeout)


def patch_shown(frame: ScrubFrame, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """Stub the Tk-bound render surface and record the image it hands to Tk."""
    shown: dict[str, Any] = {}

    class _Photo:
        def __init__(self, image: object) -> None:
            shown["image"] = image

    monkeypatch.setattr(scrub_frame_module.ImageTk, "PhotoImage", _Photo)
    monkeypatch.setattr(frame._widgets.video, "create_image", lambda *a, **kw: None)
    return shown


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
        "disabled" in frame._widgets.seek.state(),
        frame._widgets.seek.get(),
        "disabled" in frame._widgets.open.state(),
    )
    assert after_load == (tmp_path / "b.mp4", 0.0, None, True, 0.0, True)

    frame.clear()
    after_clear = (
        frame._path,
        frame._duration_ms,
        frame._frame_rate,
        "disabled" in frame._widgets.seek.state(),
        frame._widgets.seek.get(),
        "disabled" in frame._widgets.open.state(),
    )
    assert after_clear == (None, 0.0, None, True, 0.0, True)


def test_fit_frame_scales_to_the_box_keeping_aspect() -> None:
    frame = Image.new("RGB", (1920, 1080))

    exact = _fit_frame(frame, (320, 180))
    letterboxed = _fit_frame(frame, (320, 100))
    assert exact is not None and exact.size == (320, 180)  # the box matches the aspect
    assert letterboxed is not None and letterboxed.size == (177, 100)  # letterboxed by height


def test_fit_frame_returns_none_without_a_frame_or_a_mapped_canvas() -> None:
    assert _fit_frame(None, (320, 180)) is None
    assert _fit_frame(Image.new("RGB", (1920, 1080)), (1, 1)) is None


def test_worker_fit_resizes_loaded_frames(frame: ScrubFrame, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    created = patch_reader(monkeypatch)
    frame._load_seq += 1
    frame._requests.put((_ScrubRequest.LOAD, frame._load_seq, (tmp_path / "clip.mp4", (320, 180))))

    kind, seq, _duration, _fps, shipped = next_result(frame)

    # the worker ships the resized frame, not the full decode
    assert (kind, seq) == (_ScrubRequest.LOAD, frame._load_seq)
    assert shipped.size == (320, 180)
    assert created[0].frame.resizes == [((320, 180), Image.Resampling.LANCZOS)]


def test_worker_fit_resizes_sought_frames(frame: ScrubFrame, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    created = patch_reader(monkeypatch)
    frame._load_seq += 1
    frame._requests.put((_ScrubRequest.LOAD, frame._load_seq, (tmp_path / "clip.mp4", (320, 180))))
    next_result(frame)

    frame._seek_seq += 1
    frame._requests.put((_ScrubRequest.SEEK, frame._seek_seq, (1.5, (160, 90))))

    kind, seq, time_s, shipped = next_result(frame)

    # VID-09: the 50 ms scrub path pays its resize on the worker, not on the Tk thread
    assert (kind, seq, time_s) == (_ScrubRequest.SEEK, frame._seek_seq, 1.5)
    assert shipped.size == (160, 90)
    assert created[0].frame.resizes[-1] == ((160, 90), Image.Resampling.LANCZOS)


def test_worker_ships_nothing_while_the_canvas_is_unmapped(
    frame: ScrubFrame, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    patch_reader(monkeypatch)
    frame._load_seq += 1
    frame._requests.put((_ScrubRequest.LOAD, frame._load_seq, (tmp_path / "clip.mp4", (1, 1))))

    kind, _seq, _duration, _fps, shipped = next_result(frame)

    # the unmapped canvas draws nothing, exactly as before the resize moved to the worker
    assert (kind, shipped) == (_ScrubRequest.LOAD, None)


def test_canvas_resize_refits_the_cached_frame_without_a_redecode(
    frame: ScrubFrame, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    created = patch_reader(monkeypatch)
    frame._load_seq += 1
    frame._requests.put((_ScrubRequest.LOAD, frame._load_seq, (tmp_path / "clip.mp4", (320, 180))))
    next_result(frame)

    monkeypatch.setattr(frame._widgets.video, "winfo_width", lambda: 640)
    monkeypatch.setattr(frame._widgets.video, "winfo_height", lambda: 360)
    frame._queue_resize()

    kind, seq, refit = next_result(frame)

    # the RESIZE request carries the file era; the worker refits the raw cache without decoding
    assert (kind, seq) == (_ScrubRequest.RESIZE, frame._load_seq)
    assert refit.size == (640, 360)
    assert created[0].frame_at_calls == 1


def test_render_only_owns_the_tk_bound_work(frame: ScrubFrame, monkeypatch: pytest.MonkeyPatch) -> None:
    shown = patch_shown(frame, monkeypatch)

    stub: Any = object()  # a bare object: any resize attempt on the Tk thread fails the test loudly
    frame._seek_seq += 1
    frame._apply_frame(frame._seek_seq, 1.0, stub)

    assert shown["image"] is stub


def test_resize_results_from_a_superseded_era_are_dropped(frame: ScrubFrame, monkeypatch: pytest.MonkeyPatch) -> None:
    shown = patch_shown(frame, monkeypatch)
    frame._load_seq = 7

    stale: Any = FakeFrame((4, 4))
    frame._apply_resize(6, stale)
    assert "image" not in shown  # a stale resize must not repaint the reset canvas

    current: Any = FakeFrame((4, 4))
    frame._apply_resize(7, current)
    assert shown["image"] is current  # the current era's resize renders
