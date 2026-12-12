
"""Reusable, renderer-independent geometry for crisp 2D cinematography."""
from bisect import bisect_right
from dataclasses import dataclass
import json
from math import dist, isfinite, pi, sin
from pathlib import Path

PRESETS = Path(__file__).resolve().parents[1] / "assets" / "camera-presets.json"


@dataclass(frozen=True)
class View:
    x: float
    y: float
    scale: float = 1.0

    def __post_init__(self):
        if not all(isfinite(n) for n in (self.x, self.y, self.scale)) or self.scale <= 0:
            raise ValueError("A camera view needs a finite position and positive scale")


def load_presets():
    return json.loads(PRESETS.read_text(encoding="utf-8"))["presets"]


def unit(value):
    return max(0.0, min(1.0, value))


def ease(progress, curve="smooth"):
    t = unit(progress)
    if curve == "linear":
        return t
    if curve == "smooth":
        return t*t*(3-2*t)
    if curve == "smoother":
        return t*t*t*(10+t*(-15+6*t))
    raise ValueError(f"Unknown easing {curve!r}")


def frame_progress(frame, first, last, curve="smooth"):
    if last <= first:
        raise ValueError("A camera move needs an increasing frame interval")
    return ease((frame-first)/(last-first), curve)


def lerp(a, b, p):
    return a+(b-a)*p


def interpolate(start, end, progress):
    t = unit(progress)
    return View(lerp(start.x,end.x,t),lerp(start.y,end.y,t),lerp(start.scale,end.scale,t))


class BeatPushIn:
    """Advance to each hit's view and hold it until the next approach."""

    def __init__(self, start, hits):
        self.start = start
        self.steps = []
        view = start
        for hit in sorted(hits, key=lambda row: row["frame"]):
            if "camera_step" not in hit:
                continue
            step = hit["camera_step"]
            end = hit["frame"]
            target = View(step["x"], step["y"], step["scale"])
            if target.scale <= view.scale:
                raise ValueError(f"{hit['marker']}: a beat push-in must advance the current scale")
            self.steps.append((step["start_frame"], end, target))
            view = target

    def at(self, frame):
        view = self.start
        for start, end, target in self.steps:
            if frame <= start:
                return view
            if frame < end:
                return interpolate(view, target, frame_progress(frame, start, end))
            view = target
        return view


class ArcPath:
    """Arc-length sampler over a polyline in native world pixels."""

    def __init__(self, coordinates):
        points = [tuple(point) for point in coordinates]
        if not points:
            raise ValueError("A tracking path needs at least two points")
        self.points = [points[0]]
        self.lengths = [0.0]
        for point in points[1:]:
            length = dist(self.points[-1], point)
            if length:
                self.points.append(point)
                self.lengths.append(self.lengths[-1]+length)
        if len(self.points)<2:
            raise ValueError("A tracking path needs at least two distinct points")
        self.total = self.lengths[-1]

    def at(self, progress):
        distance = self.total*unit(progress)
        idx = min(bisect_right(self.lengths,distance)-1,len(self.points)-2)
        t = (distance-self.lengths[idx])/(self.lengths[idx+1]-self.lengths[idx])
        return tuple(lerp(a,b,t) for a,b in zip(self.points[idx],self.points[idx+1]))


def tracking_view(path, progress, zoom, lead=0):
    t = unit(progress)
    x,y = path.at(t+lead*sin(pi*t))
    return View(x,y,zoom)


def pixel_affine(view, anchor, origin=(0,0), density=1):
    """Output-to-source affine for Pillow NEAREST. Both axes share one scale."""
    if density <= 0:
        raise ValueError("Output density must be positive")
    inverse = 1/(density*view.scale)
    return (inverse,0,origin[0]+view.x-anchor[0]/view.scale,
            0,inverse,origin[1]+view.y-anchor[1]/view.scale)


def projected_point(point, view, anchor):
    return (anchor[0]+(point[0]-view.x)*view.scale,anchor[1]+(point[1]-view.y)*view.scale)


def matched_view(world_anchor, screen_anchor, scale, camera_anchor):
    return View(world_anchor[0]+(camera_anchor[0]-screen_anchor[0])/scale,
                world_anchor[1]+(camera_anchor[1]-screen_anchor[1])/scale,scale)


def parallax_view(rest, active, depth):
    """Apply the offset to a whole depth group, including attached objects."""
    return View(lerp(rest.x,active.x,depth),lerp(rest.y,active.y,depth),active.scale)


def reveal_box(size, progress, axis="y", reverse=False):
    w,h = size
    t = unit(progress)
    if axis == "y":
        count = round(h*t)
        return (0,h-count,w,h) if reverse else (0,0,w,count)
    if axis == "x":
        count = round(w*t)
        return (w-count,0,w,h) if reverse else (0,0,count,h)
    raise ValueError("Reveal axis must be x or y")


def sample_view(preset, progress, *, start=None, end=None, path=None, zoom=None):
    """Evaluate an endpoint or tracking preset with optional shot overrides."""
    mode = preset["engine"]
    t = ease(progress,preset["curve"])
    if mode == "fixed" and start is not None:
        return start
    if mode == "interpolate" and start is not None and end is not None:
        return interpolate(start,end,t)
    if mode == "track" and path is not None:
        scale = zoom
        if scale is None:
            scale = lerp(*preset["zoom"],t)
        return tracking_view(path,t,scale,preset.get("lead",0))
    raise ValueError(f"Missing shot parameters or unsupported view mode {mode!r}")
