"""Vacatures bij Delfland, Rijnland en Waternet met schaal, publicatie- en sluitingsdatum.

Gebruik: python3 vacatures/tools/waterschappen.py        (toont projectleiding in schaal 12 en 13)
         python3 vacatures/tools/waterschappen.py alle   (toont alles)
Delfland vermeldt een publicatiedatum; Rijnland en Waternet niet (dan leeg).
"""
import html
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

WATCH = ("12", "13")
# alleen projectleiding/projectmanagement, geen afdelingsmanagers e.d.
PROJECT = re.compile(r"project ?leider|project ?manager|programma ?manager|technisch manager|manager .*(realisatie|project)", re.I)
# dijkversterking / regionale keringen (wens gebruiker 26-11-2026): ook (omgevings-/technisch) managers en leiders
KERING = re.compile(r"dijk|kering|waterveiligheid|hwbp", re.I)
GEEN = re.compile(r"afdelingsmanager|teamleider|teammanager|stage", re.I)


def past(titel_):
    return bool((PROJECT.search(titel_) or (KERING.search(titel_) and re.search(r"manager|leider|lead", titel_, re.I)))
                and not GEEN.search(titel_))


def veilig(fn):
    def wrapper(*args):
        try:
            return fn(*args)
        except Exception:  # vacature net offline of site antwoordt even niet
            return None
    return wrapper


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")


def text(page):
    page = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


def titel(page):
    m = re.search(r"<title>([^<|]+)", page)
    t = re.sub(r"\s+", " ", html.unescape(m.group(1))).strip() if m else ""
    return re.sub(r" - (Hoogheemraadschap van Rijnland|Waternet)$", "", t)


def schaal(s):
    m = re.search(r"\(schaal (\d{1,2})\)|[Ss]alarisschaal[^:]*: ?(\d{1,2})|schaal (\d{1,2})", s)
    return next((g for g in m.groups() if g), "") if m else ""


def delfland():
    base = "https://www.hhdelfland.nl"
    links = sorted(set(re.findall(r'href="((?:https://www.hhdelfland.nl)?/werken-bij-delfland/vacatures/[^"#?]+/)"',
                                  get(base + "/werken-bij-delfland/vacatures/"))))

    @veilig
    def one(link):
        url = link if link.startswith("http") else base + link
        p = get(url)
        per = re.search(r'dcterms:available" content="start=([\d-]+); end=([\d-]*)', p)
        return ("Delfland", titel(p), schaal(text(p)), per.group(1) if per else "", per.group(2) if per else "", url)

    with ThreadPoolExecutor(6) as ex:
        return [r for r in ex.map(one, links) if r and "stage" not in r[1].lower()]


def rijnland():
    # Sinds december 2026 staan de vacatures op werkenbijrijnland.nl; de sitemap noemt elke vacature als /<titel>-<id>/
    base = "https://www.werkenbijrijnland.nl"
    links = sorted(set(re.findall(r"<loc>(" + re.escape(base) + r"/[a-z0-9-]+-\d{6,}/)</loc>", get(base + "/sitemap.xml"))))

    @veilig
    def one(url):
        p = get(url)
        s = text(p)
        sluit = re.search(r"Reageer voor (\d{1,2} [a-z]+)", s)
        return ("Rijnland", titel(p), schaal(s), "", "voor " + sluit.group(1) if sluit else "", url)

    with ThreadPoolExecutor(6) as ex:
        return [r for r in ex.map(one, links) if r]


def waternet():
    base = "https://www.waternet.nl"
    links = sorted(set(re.findall(r'"Url":"(/werken-bij/vacatures/[^"]+)"', get(base + "/werken-bij/vacatures/"))))

    @veilig
    def one(link):
        p = get(base + link)
        s = text(p)
        sluit = re.search(r"Sluitingsdatum: ?(\d{1,2})-(\d{1,2})-(20\d\d)", s)
        return ("Waternet", titel(p), schaal(s), "",
                f"{sluit.group(3)}-{int(sluit.group(2)):02d}-{int(sluit.group(1)):02d}" if sluit else "", base + link)

    with ThreadPoolExecutor(6) as ex:
        return [r for r in ex.map(one, links) if r]


def vacatures():
    # een onbereikbare site (bv. Delfland offline na datalek Ubeeo, 31-12-2026) mag de rest niet blokkeren
    alle = []
    for f in (delfland, rijnland, waternet):
        try:
            alle += f()
        except Exception as e:
            print(f"{f.__name__} overgeslagen: {e}", file=sys.stderr)
    return alle


if __name__ == "__main__":
    alle = len(sys.argv) > 1 and sys.argv[1] == "alle"
    for werkgever, t, sch, start, sluit, url in vacatures():
        if alle or (past(t) and sch in WATCH + ("",)):
            print(f"schaal {sch or '?'} | {werkgever} | {t} | geplaatst {start or 'n.b.'} | sluit {sluit or 'n.b.'} | {url}")
