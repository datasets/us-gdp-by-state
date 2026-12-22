"""Build data/gdp-by-state.csv, data/us-and-regions.csv and data/gdp-by-industry.csv from archive/.
    python3 scripts/build.py        (standard library only)

Stops if columns, units or lines change, an area or year is missing, a key repeats, the states don't add up to the
regions or to the US total less activity abroad, or the industries don't add up to a state's GDP.
What BEA withholds, or gives only as "less than $50,000", stays blank, never 0.
"""
import csv, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
US = "United States"
REGIONS = {"1": "New England", "2": "Mideast", "3": "Great Lakes", "4": "Plains", "5": "Southeast",
           "6": "Southwest", "7": "Rocky Mountain", "8": "Far West"}
CODES = dict(p.split(":") for p in (
    "Alabama:AL|Alaska:AK|Arizona:AZ|Arkansas:AR|California:CA|Colorado:CO|Connecticut:CT|Delaware:DE|"
    "District of Columbia:DC|Florida:FL|Georgia:GA|Hawaii:HI|Idaho:ID|Illinois:IL|Indiana:IN|Iowa:IA|Kansas:KS|"
    "Kentucky:KY|Louisiana:LA|Maine:ME|Maryland:MD|Massachusetts:MA|Michigan:MI|Minnesota:MN|Mississippi:MS|"
    "Missouri:MO|Montana:MT|Nebraska:NE|Nevada:NV|New Hampshire:NH|New Jersey:NJ|New Mexico:NM|New York:NY|"
    "North Carolina:NC|North Dakota:ND|Ohio:OH|Oklahoma:OK|Oregon:OR|Pennsylvania:PA|Rhode Island:RI|"
    "South Carolina:SC|South Dakota:SD|Tennessee:TN|Texas:TX|Utah:UT|Vermont:VT|Virginia:VA|Washington:WA|"
    "West Virginia:WV|Wisconsin:WI|Wyoming:WY").split("|"))
# line number in SAGDP2: (BEA's label, name used here). Together these 15 make up all of GDP.
INDUSTRIES = {
    3: ("Agriculture, forestry, fishing and hunting", "Agriculture, forestry and fishing"),
    6: ("Mining, quarrying, and oil and gas extraction", "Mining, oil and gas"),
    10: ("Utilities", "Utilities"),
    11: ("Construction", "Construction"),
    12: ("Manufacturing", "Manufacturing"),
    34: ("Wholesale trade", "Wholesale trade"),
    35: ("Retail trade", "Retail trade"),
    36: ("Transportation and warehousing", "Transportation and warehousing"),
    45: ("Information", "Information"),
    50: ("Finance, insurance, real estate, rental, and leasing", "Finance, insurance and real estate"),
    59: ("Professional and business services", "Professional and business services"),
    68: ("Educational services, health care, and social assistance", "Education and health care"),
    75: ("Arts, entertainment, recreation, accommodation, and food services", "Arts, recreation, hotels and restaurants"),
    82: ("Other services (except government and government enterprises)", "Other services"),
    83: ("Government and government enterprises", "Government"),
}
FIRST, FIRST_INDUSTRY, ABROAD = 1997, 2021, 100  # the industry file starts in 2021 to stay small; line 100 of SAGDP2 is US activity abroad
HEAD = ["GeoFIPS", "GeoName", "Region", "TableName", "LineCode", "IndustryClassification", "Description", "Unit"]


def check(ok, msg):
    if not ok:
        raise SystemExit(f"build: {msg}")


def load(table, lines):
    """{(area, line): {year: number or None}} for the lines asked for: {line: (label starts with, unit)}."""
    with open(ROOT / "archive" / f"{table}.csv", newline="", encoding="latin-1") as f:
        rows = [r for r in csv.reader(f) if len(r) > 1]  # drops the four lines of notes at the end
    check(rows[0][:8] == HEAD, f"{table}: columns changed: {rows[0][:8]}")
    years = [int(y) for y in rows[0][8:]]
    check(years == list(range(years[0], years[-1] + 1)) and years[-1] >= 2025, f"{table}: years {years[0]}-{years[-1]}")
    out, regions = {}, {}
    for r in rows[1:]:
        check(len(r) == len(rows[0]) and r[3] == table, f"{table}: odd row {r[:5]}")
        area, line = re.sub(r"\s*\*$", "", r[1].strip()), int(r[4])
        regions[area] = r[2].strip()
        if line not in lines:
            continue
        label, unit = lines[line]
        check(r[6].strip().startswith(label) and r[7].strip() == unit, f"{table} line {line} is now {r[6]!r}, {r[7]!r}")
        check((area, line) not in out, f"{table}: repeated {area} {line}")
        cells = {}
        for y, v in zip(years, r[8:]):
            v = v.strip()
            check(v in ("(D)", "(L)", "(NA)", "(NM)") or re.fullmatch(r"-?\d+(\.\d+)?", v), f"{table}: odd value {v!r}")
            cells[y] = None if v.startswith("(") else float(v)
        out[area, line] = cells
    check(set(regions) == {US, *CODES, *REGIONS.values()}, f"{table}: areas changed: {sorted(regions)}")
    for line in lines:
        want = [US] if line == ABROAD else regions
        check(sorted(a for a, k in out if k == line) == sorted(want), f"{table}: line {line} is missing for some area")
    return out, regions, years


M = "Millions of current dollars"
gdp, region_of, years = load("SAGDP1", {1: ("Real GDP (millions of chained 2017 dollars)", "Millions of chained 2017 dollars"),
                                        3: ("Current-dollar GDP", M)})
people, _, people_years = load("SAINC1", {2: ("Population (persons)", "Number of persons")})
ind, _, ind_years = load("SAGDP2", {1: ("All industry total", M), ABROAD: ("All industry total, overseas activity", M),
                                   **{k: (v[0], M) for k, v in INDUSTRIES.items()}})
check(years[0] == FIRST and ind_years == years, "SAGDP1 and SAGDP2 cover different years")
check(set(years[:-1]) <= set(people_years), "population is missing for some years")


def row(area, y):
    current, real, pop = gdp[area, 3][y], gdp[area, 1][y], people[area, 2].get(y)
    check(current and real and current > 0 and real > 0, f"no GDP for {area} {y}")
    check(y == years[-1] or pop, f"no population for {area} {y}")  # the newest year may come a little later
    per_head = lambda v: round(v * 1e6 / pop) if pop else ""  # noqa: E731
    return {"gdp_usd_millions": round(current, 1), "real_gdp_2017_usd_millions": round(real, 1),
            "share_of_us_gdp_percent": round(100 * current / gdp[US, 3][y], 3),
            "population": int(pop) if pop else "", "gdp_per_person_usd": per_head(current),
            "real_gdp_per_person_2017_usd": per_head(real)}


states, areas, industries = [], [], []
for y in years:
    for s, code in CODES.items():
        states.append({"year": y, "state": s, "state_code": code, "region": REGIONS[region_of[s]], **row(s, y)})
    for a in (US, *REGIONS.values()):
        areas.append({"year": y, "area": a, "area_type": "country" if a == US else "region", **row(a, y)})
    # cross-checks, in millions of dollars
    total = sum(gdp[s, 3][y] for s in CODES)
    check(abs(total + ind[US, ABROAD][y] - gdp[US, 3][y]) < 25, f"{y}: states plus activity abroad miss the US total")
    for a in REGIONS.values():
        part = sum(gdp[s, 3][y] for s in CODES if REGIONS[region_of[s]] == a)
        check(abs(part - gdp[a, 3][y]) < 5, f"{y}: the states of {a} add up to {part}, not {gdp[a, 3][y]}")
    if people[US, 2].get(y):
        check(sum(people[s, 2][y] for s in CODES) == people[US, 2][y], f"{y}: state populations don't add up")
    for s, code in CODES.items():
        whole = gdp[s, 3][y]
        check(abs(ind[s, 1][y] - whole) < 0.2, f"{y}: {s} differs between SAGDP1 and SAGDP2")
        parts = [ind[s, k][y] for k in INDUSTRIES]
        check(abs(sum(p or 0 for p in parts) - whole) < 1 or None in parts, f"{y}: industries of {s} don't add up")
        check(sum(p or 0 for p in parts) > 0.9 * whole, f"{y}: too much withheld in {s}")
        if y >= FIRST_INDUSTRY:
            for (_, name), v in zip(INDUSTRIES.values(), parts):
                industries.append({"year": y, "state": s, "state_code": code, "industry": name,
                                   "gdp_usd_millions": "" if v is None else round(v, 1),
                                   "share_of_state_gdp_percent": "" if v is None else round(100 * v / whole, 2)})

for name, data, key in (("gdp-by-state", states, ("year", "state")), ("us-and-regions", areas, ("year", "area")),
                        ("gdp-by-industry", industries, ("year", "state", "industry"))):
    keys = [tuple(r[k] for k in key) for r in data]
    check(len(keys) == len(set(keys)), f"{name}: repeated key")
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print(f"data/{name}.csv: {len(data)} rows, {data[0]['year']}-{data[-1]['year']}")
