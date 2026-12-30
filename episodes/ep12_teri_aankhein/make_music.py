"""The end music of the maker's reference video, whole and once: nothing cut, nothing repeated. Only silence is added after it."""
import sys
from pathlib import Path
import numpy as np, soundfile as sf

y, sr = sf.read(Path(sys.argv[1]))
sf.write(Path(__file__).parent / "sounds/end_music.wav", np.concatenate([y, np.zeros((sr // 2, y.shape[1]))]), sr, subtype="PCM_16")
print("clip", round(len(y) / sr, 3), "s")
