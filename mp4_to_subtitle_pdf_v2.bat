@echo off
REM mode con: cols=95 lines=20
REM color A1
@echo on
@ Echo: +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
@ Echo: PharmApp // Copyright 2025 // NGHIEN CUU THUOC // RnD PHARMA PLUS // WWW.NGHIENCUUTHUOC.COM
@ Echo: Email: nghiencuuthuoc@gmail.com // LinkedIN: https://linkedin.com/in/nghiencuuthuoc
@ Echo: YouTube: https://youtube.com/@nghiencuuthuoc // Twitter: https://x.com/nghiencuuthuoc 
@ Echo: Zalo: +84888999311 // WhatsAapp: +84888999311 // Facebook: https://fb.com/nghiencuuthuoc
@ Echo: +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
REM @echo off
@echo on
Title mp4_to_subtitle_pdf_v2

python mp4_to_subtitle_pdf_v2.py --input "../DailyYoga1" --model large-v3 --device cuda --compute float16 --beam 5 --pdf --pdf-font 18

REM python mp4_to_subtitle_pdf_v2.py --input "../video-output" --model large-v3 --device cuda --compute float16 --beam 5 --pdf --pdf-font 18


pause
cls
mp4_to_subtitle_pdf_v2.bat