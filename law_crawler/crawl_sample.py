"""Crawl giới hạn để verify pipeline — KHÔNG phải bản chạy thật.

Bản gốc main.py quét 9 loại văn bản x toàn bộ trang x 10 worker song song
=> scrape toàn bộ vbpl.vn. Script này giới hạn còn 1 loại, 1 trang, 2 worker
để kiểm tra selector và định dạng JSON đầu ra vẫn đúng.

Chạy từ thư mục law_crawler/:  python crawl_sample.py
"""
import os
from concurrent.futures import ThreadPoolExecutor

# Giới hạn concurrency TRƯỚC khi import main (main đọc env var lúc import)
os.environ.setdefault("CRAWLER_MAX_WORKERS", "2")

from config import START_URL, DOWNLOAD_FOLDER  # noqa: E402
from main import build_session, process_page, get_page_number  # noqa: E402
from bs4 import BeautifulSoup  # noqa: E402

ID_LOAI_VAN_BAN = 15   # chỉ 1 loại văn bản
MAX_PAGES = 1          # chỉ trang đầu


def main():
    session = build_session()
    url = START_URL.replace("idInput", str(ID_LOAI_VAN_BAN))
    print(f"[sample] GET {url}")

    resp = session.get(url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.content, "html.parser")

    total_pages = get_page_number(soup)
    selected = soup.find("a", class_="selected")
    law_type = selected.text.strip() if selected else "(không xác định)"
    print(f"[sample] loại văn bản: {law_type}")
    print(f"[sample] tổng số trang bản gốc sẽ quét: {total_pages}  -> chỉ lấy {MAX_PAGES}")

    law_type_str = (
        law_type.split(":")[1].strip().split(".")[0].strip().replace(" ", "_")
        if ":" in law_type else "sample"
    )
    out = os.path.join(DOWNLOAD_FOLDER, law_type_str)
    os.makedirs(out, exist_ok=True)

    with ThreadPoolExecutor(max_workers=2) as doc_executor:
        for page in range(1, MAX_PAGES + 1):
            process_page(session, f"{url}&Page={page}", out, doc_executor)

    files = os.listdir(out)
    print(f"[sample] tải được {len(files)} file JSON vào {out}")
    for f in files[:5]:
        print("   -", f)


if __name__ == "__main__":
    main()
