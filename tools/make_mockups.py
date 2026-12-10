"""Make one mock-up per lead from the trade demos.

Usage: python3 tools/make_mockups.py leads.json
leads.json: [{"name", "trade", "address", "phone", "rating", "reviews", "instagram"}, ...]
Writes mockups/<slug>/index.html and prints a JSON map of business name -> mock-up URL.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://gunjchhetri.github.io/websites/mockups/"
BIZ_RE = re.compile(r"/\*BIZ\*/.*?/\*ENDBIZ\*/", re.S)
IMG_RE = re.compile(r"(?<=[\s\"'(`,=])img/")


class Lead:
    def __init__(self, raw):
        self.raw = raw
        self.name = raw["name"].strip()
        self.trade = raw["trade"]

    @property
    def slug(self):
        s = re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")
        return s[:48].rstrip("-")

    def area_and_postcode(self):
        parts = [p.strip() for p in (self.raw.get("address") or "").split(",") if p.strip()]
        postcode = ""
        area = "Manchester"
        for i, p in enumerate(parts):
            m = re.search(r"\b((?:M|SK|OL|BL)\d{1,2})\s?\d[A-Z]{2}\b", p)
            if m:
                postcode = m.group(1)
                town = re.sub(r"\s*(?:M|SK|OL|BL)\d{1,2}\s?\d[A-Z]{2}\b", "", p).strip()
                prev = parts[i - 1] if i else ""
                if prev and not re.search(r"\d", prev):
                    area = prev
                elif town:
                    area = town
        street = r"\b(St|Rd|Road|Street|Ln|Lane|Way|Wy|Square|Ave|Avenue|Pl|Ct)\.?$"
        if area in ("Greater",) or re.search(street, area, re.I):
            area = "Manchester"
        if area == "Manchester" and postcode in ("M1", "M2", "M3", "M4"):
            area = "Manchester city centre"
        return area, postcode

    def phones(self):
        p = re.sub(r"[^\d+]", "", self.raw.get("phone") or "")
        if not p.startswith("+44"):
            return "", ""
        national = "0" + p[3:]
        if national.startswith("07"):
            display = f"{national[:5]} {national[5:]}"
        elif national.startswith(("080", "0333", "0330")):
            display = f"{national[:4]} {national[4:7]} {national[7:]}"
        else:
            display = f"{national[:4]} {national[4:7]} {national[7:]}"
        return display, p

    def biz(self):
        area, postcode = self.area_and_postcode()
        display, tel = self.phones()
        ig = (self.raw.get("instagram") or "").split("instagram.com/")[-1].strip("/")
        query = quote_plus(f"{self.name} {self.raw.get('address') or 'Manchester'}")
        return {
            "maps": f"https://www.google.com/maps/search/?api=1&query={query}",
            "name": self.name, "area": area, "postcode": postcode, "phone": display, "tel": tel,
            "rating": self.raw.get("rating"), "reviews": self.raw.get("reviews") or None,
            "instagram": ig, "mockup": True,
        }


class MockupBuilder:
    def __init__(self, root=ROOT):
        self.root = root

    def template(self, trade):
        html = (self.root / "demos" / trade / "index.html").read_text()
        if "/*BIZ*/" not in html:
            raise SystemExit(f"demos/{trade} has no BIZ config line yet")
        return html

    def render(self, lead):
        html = self.template(lead.trade)
        config = json.dumps(lead.biz(), ensure_ascii=False).replace("</", "<\\/")
        html = BIZ_RE.sub(lambda _: f"/*BIZ*/{config}/*ENDBIZ*/", html, count=1)
        return IMG_RE.sub(f"../../demos/{lead.trade}/img/", html)

    def write(self, lead):
        out = self.root / "mockups" / lead.slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(self.render(lead))
        return BASE_URL + lead.slug + "/"


def main(path):
    leads = [Lead(r) for r in json.loads(Path(path).read_text())]
    builder = MockupBuilder()
    urls = {lead.name: builder.write(lead) for lead in leads}
    print(json.dumps(urls, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
