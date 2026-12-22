"""Generate explicitly synthetic codec fixtures in /evidence, never product assets."""
from fractions import Fraction

import av
import numpy as np


def encode_audio(output, path):
    stream = output.add_stream("aac", rate=16000)
    stream.layout = "mono"
    resampler = av.AudioResampler(format="fltp", layout="mono", rate=16000)
    with av.open(path) as source:
        for frame in source.decode(audio=0):
            for converted in resampler.resample(frame):
                for packet in stream.encode(converted):
                    output.mux(packet)
    for converted in resampler.resample(None):
        for packet in stream.encode(converted):
            output.mux(packet)
    for packet in stream.encode(None):
        output.mux(packet)


with av.open("/evidence/voice22-synthetic.m4a", "w", format="mp4") as output:
    output.metadata["comment"] = "SYNTHETIC QA AUDIO; NOT A CUSTOMER RECORDING"
    encode_audio(output, "/evidence/voice21-synthetic.wav")
with av.open("/evidence/qa-video22.mp4", "w", format="mp4") as output:
    output.metadata["comment"] = "SYNTHETIC COLOUR TEST; NOT BRAND PRODUCT MEDIA"
    stream = output.add_stream("libx264", rate=6)
    stream.width = 128
    stream.height = 72
    stream.pix_fmt = "yuv420p"
    for index in range(18):
        pixels = np.zeros((72, 128, 3), dtype=np.uint8)
        pixels[:, :, index % 3] = 150
        frame = av.VideoFrame.from_ndarray(pixels, format="rgb24")
        frame.pts = index
        frame.time_base = Fraction(1, 6)
        for packet in stream.encode(frame):
            output.mux(packet)
    for packet in stream.encode(None):
        output.mux(packet)
print("Created synthetic AAC/MP4 audio and H.264 colour-video fixtures; no product media changed.")
