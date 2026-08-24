# -*- coding: utf-8 -*-
"""
============================================================
 워터마크 자동화 프로그램 (폴더 감시형)
------------------------------------------------------------
 [입력폴더]에 PDF를 넣으면 몇 초 안에 회사 로고 워터마크가
 입혀진 PDF가 [출력폴더]에 자동으로 생성됩니다.

 사용법: 실행.bat 더블클릭 → 창을 켜 둔 상태로 사용
 종료:   창을 닫거나 Ctrl+C
============================================================
"""

import os
import sys
import time
import shutil
import traceback

# ==========================================================
# ★ 설정 (여기만 수정하면 됩니다) ★
# ==========================================================

# 감시할 폴더 (여기에 PDF를 넣으세요)
INPUT_DIR = r"C:\워터마크\입력"

# 완성본이 저장되는 폴더
OUTPUT_DIR = r"C:\워터마크\출력"

# 처리 완료된 원본이 이동되는 폴더
DONE_DIR = r"C:\워터마크\원본보관"

# 회사 로고 파일 경로 (투명배경 PNG 권장)
LOGO_PATH = r"C:\워터마크\logo.png"

# 워터마크 투명도 (0.0 = 완전투명 ~ 1.0 = 완전불투명)
# 배경 워터마크는 0.08 ~ 0.15 정도가 은은하고 적당합니다
OPACITY = 0.10

# 로고 크기 (페이지 너비 대비 비율. 0.5 = 페이지 폭의 50%)
LOGO_SCALE = 0.5

# 위치: "center"(가운데) / "bottom-right"(우측하단) / "top-right"(우측상단)
POSITION = "center"

# 회전 각도 (0 = 수평, 45 = 대각선)
ROTATION = 0

# 폴더를 몇 초마다 확인할지
CHECK_INTERVAL = 3

# ==========================================================
# 이하 프로그램 본체 (수정 불필요)
# ==========================================================

try:
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    from PIL import Image
    import io
except ImportError:
    print("=" * 50)
    print(" 필요한 프로그램이 설치되지 않았습니다.")
    print(" 먼저 [1_설치.bat] 를 더블클릭해서 설치해 주세요.")
    print("=" * 50)
    input("아무 키나 누르면 닫힙니다...")
    sys.exit(1)


def prepare_logo(opacity):
    """로고에 투명도를 적용한 이미지 객체를 만든다."""
    img = Image.open(LOGO_PATH).convert("RGBA")
    alpha = img.getchannel("A")
    alpha = alpha.point(lambda a: int(a * opacity))
    img.putalpha(alpha)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return img.size, buf


def make_watermark_page(page_w, page_h, logo_size, logo_buf):
    """페이지 크기에 맞는 워터마크 1장짜리 PDF를 메모리에 만든다."""
    from reportlab.lib.utils import ImageReader

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(page_w, page_h))

    lw, lh = logo_size
    draw_w = page_w * LOGO_SCALE
    draw_h = draw_w * (lh / lw)

    if POSITION == "center":
        x = (page_w - draw_w) / 2
        y = (page_h - draw_h) / 2
    elif POSITION == "bottom-right":
        x = page_w - draw_w - 20
        y = 20
    elif POSITION == "top-right":
        x = page_w - draw_w - 20
        y = page_h - draw_h - 20
    else:
        x = (page_w - draw_w) / 2
        y = (page_h - draw_h) / 2

    logo_buf.seek(0)
    img_reader = ImageReader(logo_buf)

    if ROTATION:
        c.saveState()
        c.translate(x + draw_w / 2, y + draw_h / 2)
        c.rotate(ROTATION)
        c.drawImage(img_reader, -draw_w / 2, -draw_h / 2,
                    width=draw_w, height=draw_h, mask="auto")
        c.restoreState()
    else:
        c.drawImage(img_reader, x, y,
                    width=draw_w, height=draw_h, mask="auto")

    c.save()
    buf.seek(0)
    return PdfReader(buf).pages[0]


def apply_watermark(src_path, dst_path, logo_size, logo_buf):
    """PDF 전체 페이지에 워터마크를 입힌다."""
    reader = PdfReader(src_path)
    writer = PdfWriter()

    cache = {}  # 페이지 크기별 워터마크 캐시
    for page in reader.pages:
        w = float(page.mediabox.width)
        h = float(page.mediabox.height)
        key = (round(w), round(h))
        if key not in cache:
            cache[key] = make_watermark_page(w, h, logo_size, logo_buf)
        page.merge_page(cache[key], over=True)
        writer.add_page(page)

    with open(dst_path, "wb") as f:
        writer.write(f)


def is_file_ready(path, wait=1.0):
    """파일 복사가 끝났는지(크기 변화가 멈췄는지) 확인."""
    try:
        s1 = os.path.getsize(path)
        time.sleep(wait)
        s2 = os.path.getsize(path)
        return s1 == s2 and s1 > 0
    except OSError:
        return False


def main():
    # 폴더 자동 생성
    for d in (INPUT_DIR, OUTPUT_DIR, DONE_DIR):
        os.makedirs(d, exist_ok=True)

    if not os.path.exists(LOGO_PATH):
        print(f"[오류] 로고 파일이 없습니다: {LOGO_PATH}")
        print("logo.png 를 해당 위치에 넣어 주세요.")
        input("아무 키나 누르면 닫힙니다...")
        return

    logo_size, logo_buf = prepare_logo(OPACITY)

    print("=" * 52)
    print("  워터마크 자동화 가동 중")
    print(f"  입력폴더 : {INPUT_DIR}")
    print(f"  출력폴더 : {OUTPUT_DIR}")
    print(f"  투명도 {int(OPACITY*100)}% / 크기 {int(LOGO_SCALE*100)}% / 위치 {POSITION}")
    print("  이 창을 켜 둔 상태로 입력폴더에 PDF를 넣으세요.")
    print("  종료하려면 이 창을 닫으면 됩니다.")
    print("=" * 52)

    while True:
        try:
            for name in os.listdir(INPUT_DIR):
                if not name.lower().endswith(".pdf"):
                    continue
                src = os.path.join(INPUT_DIR, name)
                if not is_file_ready(src):
                    continue

                base = os.path.splitext(name)[0]
                dst = os.path.join(OUTPUT_DIR, f"{base}_워터마크.pdf")

                try:
                    print(f"[처리중] {name} ...", end=" ", flush=True)
                    apply_watermark(src, dst, logo_size, logo_buf)
                    # 원본은 보관 폴더로 이동 (같은 이름 있으면 번호 붙임)
                    keep = os.path.join(DONE_DIR, name)
                    n = 1
                    while os.path.exists(keep):
                        keep = os.path.join(DONE_DIR, f"{base}({n}).pdf")
                        n += 1
                    shutil.move(src, keep)
                    print("완료!")
                except Exception:
                    print("실패")
                    print(traceback.format_exc())
                    # 실패한 파일은 이름을 바꿔서 무한 재시도 방지
                    fail = os.path.join(INPUT_DIR, f"[실패]{name}")
                    if not os.path.exists(fail):
                        shutil.move(src, fail)

            time.sleep(CHECK_INTERVAL)
        except KeyboardInterrupt:
            print("\n종료합니다.")
            break


if __name__ == "__main__":
    main()
