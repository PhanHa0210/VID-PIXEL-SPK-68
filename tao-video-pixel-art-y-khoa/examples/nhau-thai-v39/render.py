"""Portable entry point for the V39 example."""
import importlib.util
from pathlib import Path

from frame39 import frame

PROJECT=Path(__file__).resolve().parent
REFERENCE=PROJECT.parents[1]/'assets'/'mau-tham-chieu-v39.mp4'
ENGINE=PROJECT.parent/'nhau-thai-v38'/'render.py'

if __name__=='__main__':
    spec=importlib.util.spec_from_file_location('example_video_renderer',ENGINE)
    engine=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    engine.main(frame_fn=frame,reference=REFERENCE,version=39)
