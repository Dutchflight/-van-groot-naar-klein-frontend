"""Vacatures Dunea (drinkwater Den Haag/Leiden/Zoetermeer; cao Waterbedrijven).

Gebruik: python3 vacatures/tools/dunea.py
Leest www.werkbijdunea.nl/sitemap.xml en per vacature schaal, salaris, uren en sluitingsdatum.
★ = projectleiding/projectmanagement/manager (assetmanagement, projecten) in schaal 11-13.
"""
import html
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drinkwater import get, veilig  # noqa: E402

PROJECT = re.compile(r"project ?leider|project ?manager|programma ?manager|technisch manager|manager (asset|project|grote)", re.I)


def tekst(t):
    t = re.sub(r"(?s)<(script|style|head).*?</\1>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


@veilig
def vacature(url):
    w = tekst(get(url))
    titel = re.search(r"Solliciteren Over Dunea (.+?) (?:Zoetermeer|Den Haag|Scheveningen|Leiden|Katwijk|Monster|Bergambacht|Wassenaar|\d)", w)
    schaal = re.search(r"schaal (\d+(?: of \d+)?)", w, re.I)
    salaris = re.search(r"minimaal € ?([\d.]+),?-? (?:tot|en) maximaal € ?([\d.]+)", w)
    uren = re.search(r"(\d+ ?- ?\d+|\d+) uur", w)
    sluit = re.search(r"sluitingsdatum van (\d+ \w+ \d{4})", w)
    return dict(titel=titel.group(1) if titel else url.rsplit("/", 1)[1], schaal=schaal.group(1) if schaal else "",
                salaris=f"€ {salaris.group(1)} – {salaris.group(2)} (40 u, + 16,51% FAB)" if salaris else "",
                uren=uren.group(1) if uren else "", sluit=sluit.group(1) if sluit else "", link=url)


def vacatures():
    sm = get("https://www.werkbijdunea.nl/sitemap.xml")
    urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", sm) if "/vacatures/" in u and "open-sollicitatie" not in u]
    with ThreadPoolExecutor(6) as ex:
        return [v for v in ex.map(vacature, urls) if v]


if __name__ == "__main__":
    v = vacatures()
    print(f"{len(v)} vacatures bij Dunea")
    for x in v:
        hoog = any(s in x["schaal"] for s in ("11", "12", "13"))
        ster = "★" if PROJECT.search(x["titel"] + " " + x["link"]) and hoog else " "
        print(f"{ster} {x['titel']} | schaal {x['schaal'] or '?'} | {x['salaris']} | {x['uren']} u | sluit {x['sluit'] or 'n.b.'} | {x['link']}")
