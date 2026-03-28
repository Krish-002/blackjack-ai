"""ByteTrack-style tracking wrapper for card-level persistence."""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class TrackState:
    """Track lifecycle state.

    Args:
        label: Card label.
        missing_frames: Consecutive frames where track was not observed.
    """

    label: str
    missing_frames: int = 0


class CardTracker:
    """Lightweight tracker abstraction with occlusion tolerance."""

    def __init__(self, max_missing_frames: int = 10) -> None:
        self.max_missing_frames = max_missing_frames
        self.tracks: Dict[int, TrackState] = {}

    def update(self, detections: List[dict]) -> List[dict]:
        """Update track map from detections.

        Args:
            detections: Detection dictionaries.

        Returns:
            Tracked detections with stable `track_id` when available.
        """
        for track in self.tracks.values():
            track.missing_frames += 1
        for idx, det in enumerate(detections):
            track_id = int(det.get("track_id", idx))
            self.tracks[track_id] = TrackState(label=det.get("label", ""), missing_frames=0)
            det["track_id"] = track_id
        expired = [tid for tid, state in self.tracks.items() if state.missing_frames > self.max_missing_frames]
        for tid in expired:
            del self.tracks[tid]
        return detections
