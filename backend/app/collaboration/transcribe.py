"""One bounded decoding/inference subprocess; no network downloads at runtime."""

import json
import sys

import av
from faster_whisper import WhisperModel

from app.config import settings


def run(path, language):
    with av.open(path) as container:
        if not container.streams.audio or (
            container.duration is not None and container.duration > 180 * av.time_base
        ):
            raise ValueError("Split audio into chunks of up to three minutes")
        if container.duration is None:
            seconds = 0
            for frame in container.decode(audio=0):
                seconds += frame.samples / frame.sample_rate
                if seconds > 180:
                    raise ValueError("Split audio into chunks of up to three minutes")
    model = WhisperModel(
        settings.whisper_model,
        device="cpu",
        compute_type="int8",
        cpu_threads=2,
        download_root=settings.ai_model_dir,
        local_files_only=True,
    )
    segments, info = model.transcribe(
        path,
        language=None if language == "auto" else language,
        vad_filter=True,
        beam_size=1,
    )
    rows = [{"start": s.start, "end": s.end, "text": s.text} for s in segments]
    return {
        "content": "".join(s["text"] for s in rows).strip(),
        "language": info.language,
        "uncertain": info.language_probability < 0.7,
        "segments": rows,
    }


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], sys.argv[2]), ensure_ascii=False))
