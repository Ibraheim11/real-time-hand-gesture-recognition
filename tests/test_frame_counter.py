"""Receive-path diagnostics must count safely without retaining private frames."""

from concurrent.futures import ThreadPoolExecutor

from src.ui.live import FrameCounter


def test_frame_counter_returns_frames_without_retaining_them():
    counter = FrameCounter()
    frame = object()
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(counter.receive, [frame] * 100))
    assert counter.count() == 100
    assert all(result is frame for result in results)
    assert set(vars(counter)) == {"_lock", "_count"}
