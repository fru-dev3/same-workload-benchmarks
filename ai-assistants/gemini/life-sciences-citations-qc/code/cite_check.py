# Do the 4 references Gemini gave exist? Check each DOI on CrossRef, then pull the abstract from OpenAlex.
import requests, textwrap
dois = ["10.1007/s00018-021-03916-5", "10.1371/journal.pcbi.1009290",
        "10.1186/s13059-016-0888-1", "10.1093/bioinformatics/btw777"]
H = {"User-Agent": "kr-demo-citation-check/1.0"}
for d in dois:
    r = requests.get(f"https://api.crossref.org/works/{d}", headers=H, timeout=30)
    if r.status_code != 200:
        print(d, "NOT FOUND on CrossRef", r.status_code); continue
    m = r.json()["message"]
    first = m["author"][0]["family"]; year = m["issued"]["date-parts"][0][0]
    print(f"{d}  FOUND  {first} {year}  {m['container-title'][0]}")
    print("   ", textwrap.shorten(m["title"][0], 110))
    oa = requests.get(f"https://api.openalex.org/works/doi:{d}", headers=H, timeout=30).json()
    inv = oa.get("abstract_inverted_index") or {}
    words = sorted((p, w) for w, ps in inv.items() for p in ps)
    ab = " ".join(w for _, w in words)
    open(f"abstract_{first}.txt", "w").write(ab)
    for kw in ["5%", "10%", "threshold", "mitochondrial"]:
        i = ab.find(kw)
        if i >= 0: print(f"    [{kw}] ...{ab[max(0,i-90):i+90]}..."); break
