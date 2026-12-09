"""Houdt Firan / Alliander Warmte en EBN-Nationale Deelneming Warmte (aandeelhouders Warmte Leidse Regio) in de gaten.

Gebruik: python3 vacatures/tools/firan.py
Firan publiceert vacatures via werkenbij.alliander.com (veld 'werkgever' = Firan) en meldt op www.firan.nl/werken-bij
of er vacatures zijn. Het script toont beide.
"""
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from drinkwater import get, veilig  # noqa: E402

GEEN = "Op dit moment zijn er geen openstaande vacatures"


@veilig
def alliander_vacature(url):
    t = get(url)
    veld = lambda k: (re.search(r'"vacancy\.' + k + r'":"([^"]*)"', t) or [None, ""])[1]
    # Firan zelf, of een warmtefunctie bij Alliander (Alliander Warmte, aandeelhouder Warmte Leidse Regio)
    if veld("employer").lower().startswith("firan") or re.search(r"warmte", veld("jobTitle") + " " + veld("department"), re.I):
        return (veld("jobTitle"), veld("location"), veld("salaryRangeTotal"), veld("compensationGrade"),
                veld("publicationDate")[:10], veld("endDate")[:10], url)


def vacatures():
    sm = get("https://werkenbij.alliander.com/sitemap.xml")
    urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", sm) if re.search(r"/vacatures/[^/]+/jr\d+", u, re.I)]
    with ThreadPoolExecutor(8) as ex:
        return [v for v in ex.map(alliander_vacature, urls) if v]


def ebn_ndw():
    """Vacatures bij EBN (waaronder Nationale Deelneming Warmte, aandeelhouder Warmte Leidse Regio)."""
    t = get("https://www.ebn.nl/werken-bij-ebn/vacatures/")
    return sorted({u for u in re.findall(r'href="(https://www\.ebn\.nl/werken-bij-ebn/vacatures/[^"#?]+/)"', t)
                   if "open-sollicitatie" not in u})


BEKEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "firan-nieuws.txt")


def firan_nieuws():
    """Nieuwe berichten op firan.nl (post-sitemap); werkt de lijst met bekende berichten bij."""
    urls = re.findall(r"<loc>([^<]+)</loc>", get("https://www.firan.nl/post-sitemap.xml"))
    bekend = set(open(BEKEND).read().split()) if os.path.exists(BEKEND) else None
    with open(BEKEND, "w") as f:
        f.write("\n".join(sorted(set(urls) | (bekend or set()))) + "\n")
    return [] if bekend is None else [u for u in urls if u not in bekend]


def eigen_site_heeft_vacatures():
    return GEEN not in get("https://www.firan.nl/werken-bij/")


if __name__ == "__main__":
    print("firan.nl/werken-bij:", "VACATURES GEMELD – bekijk de pagina" if eigen_site_heeft_vacatures() else "geen openstaande vacatures")
    v = vacatures()
    print(f"Firan-/warmtevacatures op werkenbij.alliander.com: {len(v)}")
    for titel, plaats, salaris, schaal, start, sluit, url in v:
        print(f"{titel} | {plaats} | {salaris} ({schaal}) | geplaatst {start} | sluit {sluit} | {url}")
    e = ebn_ndw()
    print(f"EBN/NDW-vacatures (www.ebn.nl): {len(e)}")
    for url in e:
        print("  " + url)
    n = firan_nieuws()
    print(f"Nieuwe berichten op firan.nl: {len(n)}")
    for url in n:
        ster = "★" if re.search(r"leiden|katwijk|oegstgeest|leiderdorp|voorschoten|zoeterwoude|warmtebedrijf|warmte-?net", url, re.I) else " "
        print(f"{ster} {url}")
