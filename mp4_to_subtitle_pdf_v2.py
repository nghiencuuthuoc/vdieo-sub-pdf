#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MP4 -> Subtitle (.srt, .txt) + PDF exporter (large fonts)
v1.1 — Default save next to each MP4 (sidecar). Use --no-sidecar to write to --outdir.
       Includes skip logic and --overwrite flag.

Requirements:
  pip install faster-whisper reportlab

Usage examples:
  # Default: save .txt/.srt/.pdf next to each video
  python mp4_to_subtitle_pdf_v1_1.py --input "../video-output" --model large-v3 --device cuda --compute float16 --beam 5 --pdf --pdf-font 18

  # Save to central folder instead of sidecar
  python mp4_to_subtitle_pdf_v1_1.py --input "../video-output" --no-sidecar --outdir "./subs_out"

  # Force reprocess (ignore skip)
  python mp4_to_subtitle_pdf_v1_1.py --input "../video-output" --overwrite
"""

import os
import sys
import argparse
import time
import platform
from typing import Iterable, Tuple

# ---------------- faster-whisper ----------------
from faster_whisper import WhisperModel

# ---------------- reportlab (PDF) ----------------
from reportlab.lib.pagesizes import A4, LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


# ---------------- Helpers ----------------
def format_srt_time(t: float) -> str:
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int((t - int(t)) * 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def format_txt_time(t: float) -> str:
    return f"{t:.2f}s"


def is_video_file(path: str) -> bool:
    return os.path.splitext(path)[1].lower() in {".mp4", ".m4v", ".mov", ".mkv"}


def iter_files(input_path: str) -> Iterable[str]:
    if os.path.isdir(input_path):
        for root, _, files in os.walk(input_path):
            for fn in files:
                fpath = os.path.join(root, fn)
                if is_video_file(fpath):
                    yield fpath
    else:
        if is_video_file(input_path):
            yield input_path


def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


def register_font(font_name="BaseFont", font_path=None):
    # Try to pick a cross-platform font automatically
    def pick_font_path():
        cand = []
        if platform.system() == "Windows":
            cand += [
                r"C:\Windows\Fonts\DejaVuSans.ttf",
                r"C:\Windows\Fonts\arial.ttf",
                r"C:\Windows\Fonts\NotoSans-Regular.ttf",
            ]
        else:
            cand += [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
                "/Library/Fonts/Arial.ttf",  # macOS
            ]
        for p in cand:
            if os.path.exists(p):
                return p
        local = "DejaVuSans.ttf"
        if os.path.exists(local):
            return local
        raise FileNotFoundError(
            "No suitable TTF font found. Install DejaVuSans/NotoSans or pass --pdf-font-path."
        )

    if font_path is None:
        font_path = pick_font_path()
    try:
        pdfmetrics.getFont(font_name)
    except KeyError:
        pdfmetrics.registerFont(TTFont(font_name, font_path))
    return font_name, font_path


def build_pdf(out_pdf: str,
              title: str,
              segments: Iterable[Tuple[float, float, str]],
              pagesize=A4,
              margins=(20*mm, 20*mm, 20*mm, 20*mm),
              font_name="BaseFont",
              body_size=18,
              leading_mult=1.35):
    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        name="Body",
        fontName=font_name,
        fontSize=body_size,
        leading=int(body_size * leading_mult),
        spaceAfter=6,
    )
    h1 = ParagraphStyle(
        name="H1",
        fontName=font_name,
        fontSize=max(body_size + 6, 22),
        leading=int(max(body_size + 6, 22) * leading_mult),
        spaceAfter=10,
        alignment=1,  # center
    )

    doc = SimpleDocTemplate(
        out_pdf,
        pagesize=pagesize,
        leftMargin=margins[0],
        rightMargin=margins[1],
        topMargin=margins[2],
        bottomMargin=margins[3],
    )

    story = []
    story.append(Paragraph(title, h1))
    story.append(Spacer(1, 6))

    for i, (start, end, text) in enumerate(segments, start=1):
        ts = f"[{format_txt_time(start)} → {format_txt_time(end)}] "
        story.append(Paragraph(f"<b>{i:04d}</b> {ts}{text.strip()}", body))
        story.append(Spacer(1, 4))

    doc.build(story)


# ---------------- Core Transcribe ----------------
def transcribe_video(
    model: WhisperModel,
    video_path: str,
    beam_size: int = 5,
    language: str = None,
    vad_filter: bool = True,
):
    """
    Run transcription and return (segments, info).
    """
    segments, info = model.transcribe(
        video_path,
        beam_size=beam_size,
        language=language,
        vad_filter=vad_filter,
    )
    return segments, info


def write_txt(out_txt: str, segments: Iterable[Tuple[float, float, str]]):
    with open(out_txt, "w", encoding="utf-8") as f:
        for (start, end, text) in segments:
            f.write(f"[{format_txt_time(start)} -> {format_txt_time(end)}] {text.strip()}\n")


def write_srt(out_srt: str, segments: Iterable[Tuple[float, float, str]]):
    with open(out_srt, "w", encoding="utf-8") as f:
        for i, (start, end, text) in enumerate(segments, start=1):
            f.write(f"{i}\n")
            f.write(f"{format_srt_time(start)} --> {format_srt_time(end)}\n")
            f.write(f"{text.strip()}\n\n")


def outputs_already_exist(out_txt: str, out_srt: str, out_pdf: str, need_pdf: bool) -> bool:
    """
    Return True if all required outputs already exist.
    - Always require .txt and .srt
    - If need_pdf=True, also require .pdf
    """
    if need_pdf:
        return os.path.exists(out_txt) and os.path.exists(out_srt) and os.path.exists(out_pdf)
    else:
        return os.path.exists(out_txt) and os.path.exists(out_srt)


# ---------------- Main ----------------
def main():
    ap = argparse.ArgumentParser(description="Transcribe MP4 to .srt/.txt and export PDF subtitles.")
    ap.add_argument("--input", required=True, help="Path to an MP4 (or folder)")
    ap.add_argument("--outdir", default="./subs_out", help="Output directory when --no-sidecar is used")
    ap.add_argument("--no-sidecar", action="store_true", help="Save outputs under --outdir instead of next to video")
    ap.add_argument("--model", default="small", help="Whisper model size (tiny/base/small/medium/large-v3)")
    ap.add_argument("--device", default="cuda", choices=["cuda", "cpu"], help="Device for inference")
    ap.add_argument("--compute", default="float16", help="compute_type (float16/float32/int8/int8_float16)")
    ap.add_argument("--beam", type=int, default=5, help="Beam size (default: 5)")
    ap.add_argument("--language", default=None, help="Force language code (e.g., vi, en). Leave empty for auto.")
    ap.add_argument("--no-vad", action="store_true", help="Disable VAD filter")
    ap.add_argument("--overwrite", action="store_true", help="Reprocess even if outputs already exist")
    # PDF options
    ap.add_argument("--pdf", action="store_true", help="Also export PDF file")
    ap.add_argument("--pdf-font", type=int, default=18, help="PDF body font size (default: 18)")
    ap.add_argument("--pdf-leading", type=float, default=1.35, help="PDF line height multiplier (default: 1.35)")
    ap.add_argument("--pdf-size", choices=["A4","LETTER"], default="A4", help="PDF page size")
    ap.add_argument("--pdf-margins-mm", default="20,20,20,20", help="left,right,top,bottom in mm for PDF")
    ap.add_argument("--pdf-font-path", default=None, help="Override TTF font path for PDF")

    args = ap.parse_args()

    # Load model once
    print(f"Loading faster-whisper model: {args.model} on {args.device} ({args.compute}) ...")
    model = WhisperModel(args.model, device=args.device, compute_type=args.compute)

    # PDF settings
    pagesize = A4 if args.pdf_size == "A4" else LETTER
    lm, rm, tm, bm = [float(x) for x in args.pdf_margins_mm.split(",")]
    margins = (lm*mm, rm*mm, tm*mm, bm*mm)

    font_name = "BaseFont"
    if args.pdf:
        font_name, used_path = register_font(font_name, args.pdf_font_path)
        print(f"PDF using font: {used_path}")

    total_files = 0
    skipped = 0
    processed = 0

    for vpath in iter_files(args.input):
        total_files += 1
        base = os.path.splitext(os.path.basename(vpath))[0]

        # Decide outdir per-file
        if args.no_sidecar:
            out_dir = args.outdir
            ensure_dir(out_dir)
        else:
            out_dir = os.path.dirname(vpath)

        out_txt = os.path.join(out_dir, f"{base}.txt")
        out_srt = os.path.join(out_dir, f"{base}.srt")
        out_pdf = os.path.join(out_dir, f"{base}.pdf")

        need_pdf = args.pdf
        if (not args.overwrite) and outputs_already_exist(out_txt, out_srt, out_pdf, need_pdf):
            print(f"⏩ Skipping (already processed): {vpath}")
            skipped += 1
            continue

        print(f"\n▶ Processing: {vpath}")
        t0 = time.time()

        segments_iter, info = transcribe_video(
            model,
            vpath,
            beam_size=args.beam,
            language=args.language,
            vad_filter=(not args.no_vad),
        )

        # segments_iter is a generator; materialize once for multiple outputs
        segments = [(seg.start, seg.end, seg.text) for seg in segments_iter]

        print(f"Detected language: {info.language} (p={info.language_probability:.2f})")
        # Write .txt
        write_txt(out_txt, segments)
        print(f"✅ Saved TXT: {out_txt}")
        # Write .srt
        write_srt(out_srt, segments)
        print(f"✅ Saved SRT: {out_srt}")
        # PDF (optional)
        if args.pdf:
            title = f"Subtitles for: {base}"
            build_pdf(out_pdf, title, segments, pagesize, margins, font_name, args.pdf_font, args.pdf_leading)
            print(f"✅ Saved PDF: {out_pdf}")

        print(f"⏱  Done in {time.time()-t0:.1f}s")
        processed += 1

    if total_files == 0:
        print("No video files found (.mp4/.m4v/.mov/.mkv).")
    else:
        print(f"\nAll done. Files scanned: {total_files} | processed: {processed} | skipped: {skipped}")


if __name__ == "__main__":
    main()
