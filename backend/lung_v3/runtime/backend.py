"""Backend entry point for the faithfully transferred V3 Keras models."""
import json,threading
from pathlib import Path
from pipeline import KerasV3
ROOT=Path(__file__).resolve().parent

class V3KerasBackend:
    def __init__(self):
        self.pipeline=KerasV3();self.lock=threading.Lock()
    def predict(self,path,intensity='auto',frame=0):
        with self.lock:return self.pipeline.analyze(path,intensity,frame)
