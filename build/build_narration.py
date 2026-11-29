# -*- coding: utf-8 -*-
"""Render a local synthetic audiobook from the canonical listening edition.

Requires FFmpeg with the flite lavfi filter and libmp3lame. No network or account.
Regenerate content.py and build_audio.py outputs first; an older text edition
will be rejected. Outputs a single MP3 with ID3 chapters and a chapter index.
"""
from array import array
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unicodedata
import wave

import build_audio as edition

STEM = "the-shifting-weight-of-nations-voice"
VOICE = "slt"  # Stock English synthetic voice; no voice matching or imitation.
DIGITS = "zero one two three four five six seven eight nine".split()
TERMS = {
    "GDP": "G D P", "PPP": "P P P", "WDI": "W D I", "IMF": "I M F",
    "WEO": "W E O", "WPP": "W P P", "EU": "E U", "UK": "U K", "UN": "U N",
    "USSR": "U S S R", "OECD": "O E C D", "NATO": "Nay-toe", "FX": "F X",
    "AI": "A I", "US": "U S", "R&D": "research and development",
    "Türkiye": "Tur-key-yeh", "Türkİye": "Tur-key-yeh",
    "Hulki Okan Tabak": "Hool-key Oh-kahn Tah-bahk",
    "URLs": "U R Ls", "Urls": "U R Ls",
}


def spoken(text):
    """Apply speech-only disambiguation. Leave the published transcript intact."""
    text = re.sub(r"(?<!\w)(" + "|".join(map(re.escape, TERMS)) + r")(?!\w)",
                  lambda m: TERMS[m[1]], text)
    text = text.replace("[link in the reading edition]", "See the reading edition for the link.")
    text = re.sub(r"(?<!\w)(\d+)\.(\d+)(?!\w)",
                  lambda m: m[1] + " point " + " ".join(DIGITS[int(n)] for n in m[2]), text)
    text = re.sub(r"(?<=[A-Za-z0-9])\s*\+\s*(?=[A-Za-z0-9])", " plus ", text)
    text = re.sub(r"\bvs\.?\s+", "versus ", text, flags=re.I)
    text = re.sub(r"\b(e\.g\.|i\.e\.)", lambda m: {"e.g.": "for example", "i.e.": "that is"}[m[1]], text)
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = text.replace("&", " and ")
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def chapters(lines):
    """Preserve every block; create an ID3 chapter at each primary heading."""
    title = "Introduction"
    group = []
    for tag, line in lines:
        if tag == "h2" and group:
            yield title, group
            title, group = line, []
        group.append(line)
    if group:
        yield title, group


def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True)


def add_silence(wav_out, rate, seconds):
    wav_out.writeframesraw(bytes(round(rate * seconds) * 2))


def sustain(lines):
    """Give Flite bounded paragraphs; never split numeric tokens."""
    for line in lines:
        text = spoken(line)
        # A bare heading otherwise runs into the next paragraph when narrated.
        if text and text[-1] not in ".!?":
            text += "."
        if text:
            yield text


def ff_escape(text):
    return re.sub(r"([\\=;#])", r"\\\1", text.replace("\n", " "))


def main():
    lines = edition.listening_editions()[1]
    expected = "\n\n".join(text for _, text in lines) + "\n"
    text_path = Path(edition.TEXT_OUT)
    if text_path.read_text(encoding="utf-8") != expected:
        raise ValueError("Listening text is stale; regenerate content.py and run build_audio.py.")
    outdir = Path(edition.OUTDIR)
    index = []
    with TemporaryDirectory() as scratch:
        temp = Path(scratch)
        txt = temp / "part.txt"
        wav = temp / "part.wav"
        pcm = temp / "edition.wav"
        rate = 16000
        frames = 0
        with wave.open(str(pcm), "wb") as complete:
            complete.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            groups = list(chapters(lines))
            groups[0][1].insert(1, "This recording uses a synthetic voice.")
            for title, group in groups:
                start = frames
                for paragraph in sustain(group):
                    txt.write_text(paragraph, encoding="ascii")
                    run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "lavfi", "-i", f"flite=voice={VOICE}:textfile={txt.name}",
                        "-ar", str(rate), "-ac", "1", "-c:a", "pcm_s16le", wav.name, cwd=temp)
                    with wave.open(str(wav), "rb") as part:
                        count = part.getnframes()
                        if not count:
                            raise ValueError(f"Silent synthesis in {title}")
                        raw = part.readframes(count)
                        samples = array("h", raw)
                        if not any(samples):
                            raise ValueError(f"No audio samples in {title}")
                        complete.writeframesraw(raw)
                    add_silence(complete, rate, .16)
                    frames += count + round(rate * .16)
                add_silence(complete, rate, .35)
                frames += round(rate * .35)
                index.append({"title": title, "start_ms": round(start * 1000 / rate),
                              "end_ms": round(frames * 1000 / rate)})
        meta = temp / "chapters.metadata"
        meta.write_text(";FFMETADATA1\n"
                        "title=The Shifting Weight of Nations: Listening Edition\n"
                        "comment=Synthetic narration; see the companion transcription.\n"
                        + "".join(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={c['start_ms']}\n"
                                  f"END={c['end_ms']}\ntitle={ff_escape(c['title'])}\n"
                                  for c in index), encoding="utf-8")
        local_mp3 = temp / "edition.mp3"
        run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(pcm), "-f", "ffmetadata", "-i", str(meta),
            "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1",
            "-c:a", "libmp3lame", "-b:a", "32k", "-id3v2_version", "3", str(local_mp3))
        mp3 = outdir / (STEM + ".mp3")
        shutil.copyfile(local_mp3, mp3)
    info = {"synthetic": True, "voice": "Flite SLT", "duration_ms": index[-1]["end_ms"],
            "chapters": index}
    (outdir / (STEM + ".json")).write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{mp3}: {len(index)} chapters; {info['duration_ms'] / 60000:.1f} minutes")


if __name__ == "__main__":
    main()
