"""Map an output frame to a continuous action time for a keyed scene."""

def action_time(frame, first, last, source_first, source_last, *, smooth=False):
    """Return the scene time between two inclusive output-frame endpoints.

    Use decreasing source times for rewind. A longer output span between
    the same source times gives a slower replay. Keep the returned value
    fractional while evaluating geometry, camera and masks.
    """
    if last <= first:
        raise ValueError("last must be greater than first")
    q = max(0.0, min(1.0, (frame - first) / (last - first)))
    if smooth:
        q = q * q * (3.0 - 2.0 * q)
    return source_first + (source_last - source_first) * q
