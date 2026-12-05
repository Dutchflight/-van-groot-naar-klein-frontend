"""Vacatures gemeente Den Haag (werkenvoor.denhaag.nl), met nadruk op het Ingenieursbureau Den Haag (IbDH).

Gebruik: python3 vacatures/tools/denhaag.py
Toont projectleiding (projectleider/-manager, technisch/omgevings-/contractmanager) en alles van het Ingenieursbureau,
met schaal, salaris, sluitdatum. ★ = projectleiding in schaal 11-13.
"""
import html
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drinkwater import get, veilig  # noqa: E402

PROJECT = re.compile(r"project ?leider|project ?manager|programma ?manager|technisch manager|omgevingsmanager|"
                     r"projectdirecteur|kwartiermaker", re.I)


def tekst(t):
    t = re.sub(r"(?s)<(script|style|head).*?</\1>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


@veilig
def vacature(url):
    t = get(url)
    w = tekst(t)
    titel = (re.search(r'"title":"([^"]+)"', t) or [None, url.rstrip("/").rsplit("/", 1)[1]])[1]
    ibdh = "Ingenieursbureau" in w
    if not (ibdh or PROJECT.search(titel)):
        return None
    schaal = re.search(r"\(schaal ([\d/]+)\)", w)
    salaris = re.search(r"minimaal €\s?([\d.]+),?-? en maximaal €\s?([\d.]+)", w)
    sluit = re.search(r"tot en met (\d+ \w+ \d{4})", w)
    geplaatst = re.search(r'"datePosted":"(\d{4}-\d\d-\d\d)', t)
    return dict(titel=html.unescape(titel), ibdh=ibdh, schaal=schaal.group(1) if schaal else "",
                salaris=f"€ {salaris.group(1)} – {salaris.group(2)} (36 u)" if salaris else "",
                sluit=sluit.group(1) if sluit else "", geplaatst=geplaatst.group(1) if geplaatst else "", link=url)


def vacatures():
    sm = get("https://werkenvoor.denhaag.nl/vacancy-sitemap.xml")
    urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", sm) if "/vacature/" in u]
    with ThreadPoolExecutor(6) as ex:
        return len(urls), [v for v in ex.map(vacature, urls) if v]


if __name__ == "__main__":
    n, v = vacatures()
    print(f"{n} vacatures gemeente Den Haag; projectleiding en Ingenieursbureau:")
    for x in v:
        hoog = any(s in x["schaal"] for s in ("11", "12", "13"))
        ster = "★" if PROJECT.search(x["titel"]) and hoog else " "
        print(f"{ster} {x['titel']} | {'IbDH' if x['ibdh'] else 'gemeente'} | schaal {x['schaal'] or '?'} | {x['salaris']} | "
              f"geplaatst {x['geplaatst']} | sluit {x['sluit'] or 'n.b.'} | {x['link']}")
