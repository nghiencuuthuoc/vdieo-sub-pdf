# MP4 → Subtitles (.srt/.txt) + PDF (Large Fonts)
*(English below — Bản tiếng Việt ở trên)*

## 🧩 Giới thiệu (VI)
Script chuyển **video (MP4/M4V/MOV/MKV)** thành phụ đề **.srt**, **.txt** và (tuỳ chọn) **PDF chữ lớn**.
- Mặc định lưu **cùng thư mục với file video** (sidecar). Có thể chuyển sang một thư mục trung tâm với `--no-sidecar --outdir`.
- **Tự bỏ qua** (skip) các file đã làm rồi; dùng `--overwrite` để xử lý lại.
- Hỗ trợ GPU (**CUDA**) hoặc CPU; nhiều tuỳ chọn PDF (size A4/LETTER, cỡ chữ, line-height, margin, font).

> Yêu cầu: `pip install faster-whisper reportlab`

---

## 🚀 Hướng dẫn sử dụng nhanh (VI)
### 1) Cài đặt
```bash
# Python 3.9+ khuyến nghị
pip install -U faster-whisper reportlab
```

### 2) Chạy thử nhanh
```bash
# Lưu .txt/.srt/.pdf cạnh từng file .mp4 trong thư mục ../video-output
python mp4_to_subtitle_pdf_v2.py   --input "../video-output"   --model large-v3   --device cuda   --compute float16   --beam 5   --pdf --pdf-font 18

# Lưu về một thư mục trung tâm (không sidecar)
python mp4_to_subtitle_pdf_v2.py --input "../video-output" --no-sidecar --outdir "./subs_out"

# Bỏ qua logic skip và xử lý lại toàn bộ
python mp4_to_subtitle_pdf_v2.py --input "../video-output" --overwrite
```

### 3) Tham số chính
- `--input PATH` : File .mp4 hoặc thư mục chứa video (mp4/m4v/mov/mkv).
- `--model` : Kích thước mô hình Whisper (`tiny/base/small/medium/large-v3`). Mặc định: `small`.
- `--device` : `cuda` hoặc `cpu`. Mặc định: `cuda`.
- `--compute` : `float16/float32/int8/int8_float16`. Mặc định: `float16`.
- `--beam` : Beam size (mặc định `5`).
- `--language` : Cố định mã ngôn ngữ (vd: `vi`, `en`). Bỏ trống để tự nhận.
- `--no-vad` : Tắt Voice Activity Detection (mặc định bật).
- `--overwrite` : Xử lý lại ngay cả khi đã có .txt/.srt/(.pdf).
- `--no-sidecar` : Không lưu cạnh file video, dùng `--outdir`.
- `--outdir` : Thư mục đích khi dùng `--no-sidecar` (mặc định `./subs_out`).

**PDF (tuỳ chọn với `--pdf`)**  
- `--pdf-font` : Cỡ chữ nội dung (mặc định `18`).  
- `--pdf-leading` : Dãn dòng (mặc định `1.35`).  
- `--pdf-size` : `A4` hoặc `LETTER` (mặc định `A4`).  
- `--pdf-margins-mm` : Margin trái,phải,trên,dưới (mm), ví dụ `20,20,20,20`.  
- `--pdf-font-path` : Đường dẫn tới font TTF (nếu muốn thay mặc định).

### 4) Ví dụ nâng cao
```bash
# Ép ngôn ngữ tiếng Việt, xuất PDF A4, font 20, margin rộng hơn
python mp4_to_subtitle_pdf_v2.py --input "./videos"   --model large-v3 --device cuda --compute float16 --beam 5   --language vi --pdf --pdf-size A4 --pdf-font 20 --pdf-margins-mm "25,25,25,25"

# Chạy bằng CPU, giảm model để nhẹ hơn
python mp4_to_subtitle_pdf_v2.py --input "./videos" --model small --device cpu --compute float32 --pdf
```

### 5) Kết quả xuất
- `video_name.txt` : Dòng thời gian `[start -> end]` + nội dung.
- `video_name.srt` : Chuẩn SubRip để add vào video.
- `video_name.pdf` : Bản PDF chữ lớn (nếu dùng `--pdf`).

> Gợi ý: Nếu dùng Windows và gặp lỗi font PDF, cung cấp `--pdf-font-path` trỏ tới `C:\Windows\Fonts\DejaVuSans.ttf` hoặc `arial.ttf`/`NotoSans-Regular.ttf`.

---

## 🇬🇧 Overview (EN)
A script that converts **videos (MP4/M4V/MOV/MKV)** into **.srt**, **.txt**, and optional **large‑font PDF**.
- By default, outputs are saved **next to each video** (sidecar). Switch to a central folder with `--no-sidecar --outdir`.
- **Skip logic**: already-processed files are skipped; use `--overwrite` to force re-run.
- Runs on **CUDA GPU** or CPU; rich PDF options (A4/LETTER, font size, line-height, margins, font).

> Requirements: `pip install faster-whisper reportlab`

### Quickstart
```bash
# Save .txt/.srt/.pdf next to each .mp4 under ../video-output
python mp4_to_subtitle_pdf_v2.py   --input "../video-output"   --model large-v3   --device cuda   --compute float16   --beam 5   --pdf --pdf-font 18

# Save to a central folder (no sidecar)
python mp4_to_subtitle_pdf_v2.py --input "../video-output" --no-sidecar --outdir "./subs_out"

# Force reprocess (ignore skip)
python mp4_to_subtitle_pdf_v2.py --input "../video-output" --overwrite
```

### Key Options
- `--input PATH` : A single .mp4 or a folder with videos (mp4/m4v/mov/mkv).
- `--model` : Whisper size (`tiny/base/small/medium/large-v3`). Default: `small`.
- `--device` : `cuda` or `cpu`. Default: `cuda`.
- `--compute` : `float16/float32/int8/int8_float16`. Default: `float16`.
- `--beam` : Beam size (default `5`).
- `--language` : Force language (e.g., `vi`, `en`). Leave empty for auto.
- `--no-vad` : Disable VAD (enabled by default).
- `--overwrite` : Reprocess even if outputs exist.
- `--no-sidecar` : Write to `--outdir` instead of next to videos.
- `--outdir` : Target directory when `--no-sidecar` is used (default `./subs_out`).

**PDF (with `--pdf`)**  
- `--pdf-font` : Body font size (default `18`).  
- `--pdf-leading` : Line height multiplier (default `1.35`).  
- `--pdf-size` : `A4` or `LETTER` (default `A4`).  
- `--pdf-margins-mm` : Left,right,top,bottom in mm, e.g., `20,20,20,20`.  
- `--pdf-font-path` : Path to a TTF font (overrides auto-pick).

### Advanced Examples
```bash
# Force Vietnamese, A4 PDF, font 20, wider margins
python mp4_to_subtitle_pdf_v2.py --input "./videos"   --model large-v3 --device cuda --compute float16 --beam 5   --language vi --pdf --pdf-size A4 --pdf-font 20 --pdf-margins-mm "25,25,25,25"

# Run on CPU with a smaller model
python mp4_to_subtitle_pdf_v2.py --input "./videos" --model small --device cpu --compute float32 --pdf
```

### Outputs
- `video_name.txt` : Lines `[start -> end]` + text.
- `video_name.srt` : SubRip subtitle file.
- `video_name.pdf` : Large-font PDF (when `--pdf` is used).

> Tip (Windows): if PDF font fails, pass `--pdf-font-path` to `C:\Windows\Fonts\DejaVuSans.ttf` or `arial.ttf`/`NotoSans-Regular.ttf`.

---

## 🧪 Lệnh demo gợi ý / Suggested demo commands
```bash
# 1) One-liner (CUDA, large-v3, float16, export PDF size 18)
python mp4_to_subtitle_pdf_v2.py --input "../video-output" --model large-v3 --device cuda --compute float16 --beam 5 --pdf --pdf-font 18

# 2) Central output folder
python mp4_to_subtitle_pdf_v2.py --input "../video-output" --no-sidecar --outdir "./subs_out" --pdf

# 3) CPU-only quick run
python mp4_to_subtitle_pdf_v2.py --input "./demo.mp4" --model small --device cpu --compute float32 --pdf

# 4) Force reprocess everything
python mp4_to_subtitle_pdf_v2.py --input "./videos" --overwrite --pdf

# 5) Wide margins and custom font path
python mp4_to_subtitle_pdf_v2.py --input "./videos" --pdf --pdf-font 20 --pdf-margins-mm "25,25,25,25" --pdf-font-path "C:\Windows\Fonts\NotoSans-Regular.ttf"
```

---

## 📁 Hỗ trợ định dạng / Supported formats
- Video extensions: **.mp4, .m4v, .mov, .mkv**
- Output: **.txt**, **.srt**, optional **.pdf**

---

## 🙌 Góp ý
PRs/issues luôn được hoan nghênh. Nếu bạn thấy cần thêm tính năng (ví dụ: batch log, CSV index, ngôn ngữ cố định, preset cấu hình), hãy mở issue nhé!

