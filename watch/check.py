"""Which logos changed at their source since the pack was built. Writes changed.md; changes nothing else."""
import hashlib, json, pathlib, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

here = pathlib.Path(__file__).parent
sources = json.loads((here / "sources.json").read_text())

def check(item):
    identifier, source = item
    # Wikimedia refuses many requests at once.
    if "wikimedia.org" in source["url"]:
        time.sleep(5)
    try:
        request = urllib.request.Request(source["url"], headers={"User-Agent": "LogoWatch/1.0 (monthly logo check)"})
        data = urllib.request.urlopen(request, timeout=30).read()
    except Exception as error:
        return identifier, source["url"], f"could not be fetched: {error}"
    if hashlib.sha256(data).hexdigest() != source["sha256"]:
        return identifier, source["url"], "changed"

with ThreadPoolExecutor(6) as pool:
    found = [x for x in pool.map(check, sources.items()) if x]
changed = [x for x in found if x[2] == "changed"]
failed = [x for x in found if x[2] != "changed"]
if found:
    (here.parent / "changed.md").write_text(
        f"{len(changed)} logos changed at their source, {len(failed)} could not be fetched.\n\n"
        + "".join(f"- **{i}** {what}: {url}\n" for i, url, what in changed + failed)
        + "\nNothing in the pack was changed. Rebuild it on the Mac after looking at these.\n")
print(len(changed), "changed,", len(failed), "failed")
