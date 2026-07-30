# Law Crawler

Crawler for vbpl.vn that downloads Vietnamese legal documents as JSON files grouped by document type.

## ⚠️ Broken: vbpl.vn has been rebuilt

**Verified 2026-07-30 — this crawler no longer returns any documents.** The
site was rewritten from ASP.NET WebForms into a Next.js application, so both
the URLs and the DOM this code targets are gone.

| Check | Result |
|---|---|
| `GET /TW/Pages/vanban.aspx?idLoaiVanBan=15&dvid=13` (the URL in `config.py`) | **404** |
| `GET /TW/Pages/Home.aspx` | 200 |
| Current listing URLs | `/van-ban/trung-uong`, `/van-ban/dia-phuong` |
| `ul.listLaw` (page parsing) | **absent** |
| `div.toanvancontent` (document body) | **absent** |
| `div.paging` (page counting) | **absent** |
| `p.title` (document links) | **absent** |

Every BeautifulSoup selector in `main.py` therefore matches nothing. Guessable
JSON endpoints (`/api/van-ban`, `/api/vanban`, `/api/v1/van-ban`) all return
404 as well; locating the real data source means reading the client bundle or
capturing the app's network traffic.

Reviving ingestion requires rewriting this crawler against the new site. Note
that no crawled corpus ships with the repository, so until then there is
nothing for `preprocess/ingest_data_*.py` to load into Qdrant.

## ⚠️ Do not run `main.py` unmodified

`ID_LISTS = range(15, 24)` crawls **nine document types across every page**
with ten worker threads — a full scrape of Vietnam's national legal portal.
Use `crawl_sample.py` instead (one type, one page, two workers) to check
whether the selectors match before pointing anything larger at the site.

```bash
cd law_crawler
python crawl_sample.py
```

## How it works
- Entry point loops over configured document type IDs and kicks off per-type crawling in [law-crawler/main.py](law-crawler/main.py#L105-L113).
- Each list page is paginated; page counting and URL building live in [law-crawler/main.py](law-crawler/main.py#L53-L104).
- Individual document pages are fetched, validity-checked, and written to disk as JSON in [law-crawler/main.py](law-crawler/main.py#L19-L52).
- Base URLs, ID ranges, and output folder are set in [law-crawler/config.py](law-crawler/config.py#L1-L4).

## Prerequisites
- Python 3.8+
- Dependencies: requests, beautifulsoup4

Install deps:
```bash
pip install requests beautifulsoup4
```

## Running the crawler
From the law-crawler folder:
```bash
python main.py
```
The script will iterate through the IDs in `ID_LISTS`, crawl each document type, and save results under `vbpl_documents/<document_type>/`.

## Configuration
- BASE_URL / START_URL: Target site and base list page.
- ID_LISTS: Document type IDs to crawl; adjust to expand or narrow coverage.
- DOWNLOAD_FOLDER: Root folder for saved JSON files.

Edit these in [law-crawler/config.py](law-crawler/config.py#L1-L4).

## Output
- Files: `vbpl_documents/<document_type>/<document_id>.json`
- JSON shape:
```json
{
	"Id": "170620",
	"Content": "Full document text..."
}
```

## Notes
- The crawler skips documents that are expired or partially expired, and it will not re-download files already on disk.
- A short delay between requests is included to reduce load on the source site; increase the delay if you crawl larger ID ranges.
