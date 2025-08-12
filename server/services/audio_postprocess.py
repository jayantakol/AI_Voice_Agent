import os
import uuid
from typing import Optional, Tuple

import numpy as np
import librosa
import soundfile as sf
from scipy.signal import butter, lfilter


SPEAKER_PROFILE_TO_PARAMS = {
    "Baby (0–2 years)": {"semitones": 6.0, "speed": 1.10, "clarity": 0.3},
    "Young Child (3–7)": {"semitones": 4.0, "speed": 1.05, "clarity": 0.2},
    "Boy (8–12)": {"semitones": 2.0, "speed": 1.00, "clarity": 0.1},
    "Girl (8–12)": {"semitones": 3.0, "speed": 1.00, "clarity": 0.1},
    "Teenage Boy (13–18)": {"semitones": -0.5, "speed": 1.00, "clarity": 0.1},
    "Teenage Girl (13–18)": {"semitones": 1.0, "speed": 1.00, "clarity": 0.1},
    "Adult Man (18–50)": {"semitones": -2.0, "speed": 0.98, "clarity": 0.1},
    "Adult Woman (18–50)": {"semitones": 0.0, "speed": 1.00, "clarity": 0.1},
    "Elderly Man (50+)": {"semitones": -3.0, "speed": 0.95, "clarity": 0.2},
    "Elderly Woman (50+)": {"semitones": -1.0, "speed": 0.95, "clarity": 0.2},
}


def high_shelf(y: np.ndarray, sr: int, gain_db: float = 3.0, cutoff_hz: float = 2500.0) -> np.ndarray:
    # Simple first-order high-shelf approximation using a high-pass + mix
    nyq = 0.5 * sr
    normal_cutoff = cutoff_hz / nyq
    b, a = butter(1, normal_cutoff, btype='high', analog=False)
    boosted = lfilter(b, a, y)
    gain = 10 ** (gain_db / 20.0)
    return (y + boosted * (gain - 1.0))


def time_stretch(y: np.ndarray, rate: float) -> np.ndarray:
    if rate is None or abs(rate - 1.0) < 1e-3:
        return y
    return librosa.effects.time_stretch(y, rate)


def pitch_shift(y: np.ndarray, sr: int, semitones: float) -> np.ndarray:
    if semitones is None or abs(semitones) < 1e-3:
        return y
    return librosa.effects.pitch_shift(y, sr=sr, n_steps=semitones)


def apply_voice_profile(input_path: str, speaker_type: str, speed: Optional[float], clarity: Optional[float], out_dir: str) -> str:
    y, sr = librosa.load(input_path, sr=24000, mono=True)

    params = SPEAKER_PROFILE_TO_PARAMS.get(speaker_type, {"semitones": 0.0, "speed": 1.0, "clarity": 0.0})

    target_speed = speed if speed is not None else params["speed"]
    target_clarity = clarity if clarity is not None else params["clarity"]
    semitones = params["semitones"]

    y = pitch_shift(y, sr, semitones)
    y = time_stretch(y, target_speed)

    if target_clarity and target_clarity > 0:
        # Simple clarity: mild high-shelf + light high-pass denoise
        y = high_shelf(y, sr, gain_db=2.0 + 4.0 * target_clarity)

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"processed_{uuid.uuid4().hex}.wav")
    sf.write(out_path, y, sr)
    return out_path 