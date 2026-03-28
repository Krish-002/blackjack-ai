"""ByteTrack-like tracking wrapper for stable card track IDs with occlusion handling."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple


def _bbox_center(bbox: Tuple[float, float, float, float]) -> Tuple[float, float]:
    x1, y1, x2, y2 = bbox
    return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)


def _distance(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


@dataclass
class TrackState:
    """Per-track state used for persistence across frames.

    Args:
        label: Most recent card label for this track.
        bbox: Last seen bounding box.
        missing_frames: Number of consecutive missed frames.
    """

    label: str
    bbox: Tuple[float, float, float, float]
    missing_frames: int = 0


class CardTracker:
    """Track cards via nearest-center assignment and missing-frame retention."""

    def __init__(self, max_missing_frames: int = 10, assignment_distance: float = 40.0) -> None:
        self.max_missing_frames = max_missing_frames
        self.assignment_distance = assignment_distance
        self.tracks: Dict[int, TrackState] = {}
        self._next_id = 1

    def update(self, detections: List[dict]) -> List[dict]:
        """Update tracker from raw detections.

        A track that disappears for fewer than `max_missing_frames` frames is retained;
        after that threshold it is evicted.

        Args:
            detections: Detection dicts with at least `bbox` and optional `label`.

        Returns:
            Detections with stable `track_id` field attached.
        """
        for state in self.tracks.values():
            state.missing_frames += 1

        unmatched_track_ids = set(self.tracks.keys())
        for det in detections:
            bbox = tuple(det.get("bbox", (0.0, 0.0, 0.0, 0.0)))
            center = _bbox_center(bbox)
            best_id = None
            best_dist = float("inf")

            for track_id in unmatched_track_ids:
                track = self.tracks[track_id]
                dist = _distance(center, _bbox_center(track.bbox))
                if dist < best_dist:
                    best_dist = dist
                    best_id = track_id

            if best_id is not None and best_dist <= self.assignment_distance:
                self.tracks[best_id].bbox = bbox
                self.tracks[best_id].label = det.get("label", self.tracks[best_id].label)
                self.tracks[best_id].missing_frames = 0
                det["track_id"] = best_id
                unmatched_track_ids.remove(best_id)
            else:
                track_id = self._next_id
                self._next_id += 1
                self.tracks[track_id] = TrackState(label=det.get("label", ""), bbox=bbox, missing_frames=0)
                det["track_id"] = track_id

        expired = [tid for tid, state in self.tracks.items() if state.missing_frames > self.max_missing_frames]
        for tid in expired:
            del self.tracks[tid]

        return detections
