"""Download the state GDP and state population tables of the US Bureau of Economic Analysis (BEA) into archive/.
    python3 scripts/fetch.py        (standard library only)

BEA publishes them inside two large ZIP files (10 and 18 MB), which are not kept. From them this takes, unchanged:
  SAGDP1.csv  state GDP: current dollars, chained (inflation-adjusted) dollars
  SAGDP2.csv  state GDP by industry, current dollars
  SAINC1.csv  state personal income summary; used only for its population line (Census Bureau midyear estimates)
and writes archive/sources.json (URL, bytes and sha256 of each ZIP and each file, date).
"""
import datetime, hashlib, io, json, pathlib, re, time, urllib.request, zipfile

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
BASE = "https://apps.bea.gov/regional/zip/"
WANT = {"SAGDP.zip": ["SAGDP1", "SAGDP2"], "SAINC.zip": ["SAINC1"]}


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


def digest(body):
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


ARCHIVE.mkdir(exist_ok=True)
zips, files = [], []
for name, tables in WANT.items():
    body = get(BASE + name)
    zips.append({"name": name, "url": BASE + name, **digest(body)})
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        for table in tables:
            # one file holds every area; its name carries the years, e.g. SAGDP1__ALL_AREAS_1997_2025.csv
            hits = [n for n in z.namelist() if re.fullmatch(table + r"__ALL_AREAS_\d{4}_\d{4}\.csv", n)]
            if len(hits) != 1:
                raise SystemExit(f"fetch: expected one {table} file in {name}, found {hits}")
            data = z.read(hits[0])
            (ARCHIVE / f"{table}.csv").write_bytes(data)
            files.append({"name": f"{table}.csv", "from": f"{name}/{hits[0]}", **digest(data)})
            print(f"{table}.csv: {len(data)} bytes ({hits[0]})")
    time.sleep(1)
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "zips": zips, "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
