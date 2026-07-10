from pathlib import Path

from tibia_bot.capture.replay import FrameReplayCapture
from tibia_bot.vision.models import FrameSource


def test_frame_replay_returns_supported_images_in_order(tmp_path: Path) -> None:
    (tmp_path / "002.jpg").write_bytes(b"fake")
    (tmp_path / "001.png").write_bytes(b"fake")
    (tmp_path / "notes.txt").write_text("ignored")

    capture = FrameReplayCapture(tmp_path, width=800, height=600)

    first = capture.next_frame()
    second = capture.next_frame()

    assert first is not None
    assert first.frame_id == "frame-000001"
    assert first.image_ref.name == "001.png"
    assert first.source == FrameSource.FRAME_REPLAY
    assert first.width == 800
    assert first.height == 600

    assert second is not None
    assert second.frame_id == "frame-000002"
    assert second.image_ref.name == "002.jpg"

    assert capture.next_frame() is None
