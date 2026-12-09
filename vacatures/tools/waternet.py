"""Waternet: vaste vacatures (waternet.nl) én inhuuropdrachten (MiPublic, met tarief en of zzp mag).

Gebruik: python3 vacatures/tools/waternet.py
★ = projectleiding/projectmanagement/technisch manager/assetmanagement in schaal 11+ of opdracht vanaf € 100/uur.
Reistijd vanuit Leiden: met vroeg vertrek ca. 30 min (±), in de spits 45–60 min.
"""
import html
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drinkwater import get, veilig  # noqa: E402
import waterschappen  # noqa: E402

PROJECT = re.compile(r"project ?leider|project ?manager|programma ?manager|technisch manager|asset|omgevingsmanager|"
                     r"contract ?manager|opdrachtgever", re.I)


def tekst(t):
    t = re.sub(r"(?s)<(script|style|head).*?</\1>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


@veilig
def opdracht(pad):
    t = get("https://mipublic.nl" + pad)
    w = tekst(t)
    h1 = re.search(r"(?s)<h1[^>]*>(.*?)</h1>", t)
    kop = re.search(r"(.{3,90}?) Stichting Waternet € ?(\d+) p/u .*? (\d+(?:-\d+)?) uur p/w Start ([\d-]+) Tot ([\d-]+)", w)
    tot = re.search(r"Reageren (?:kan|was mogelijk) tot en met ([\d-]+)", w)
    zzp = "geen zzp (alleen detachering)" if re.search(r"ZZP Is niet toegestaan", w) else "zzp toegestaan"
    gesloten = "gesloten" in (tot.group(0) if tot else "") or "Deze opdracht is gesloten" in w
    if not kop:
        return None
    return dict(titel=tekst(h1.group(1)).strip() if h1 else kop.group(1).strip(), tarief=kop.group(2), uren=kop.group(3), start=kop.group(4), eind=kop.group(5),
                tot=tot.group(1) if tot else "", zzp=zzp, gesloten=gesloten, link="https://mipublic.nl" + pad)


def opdrachten():
    t = get("https://mipublic.nl/opdrachtgevers/stichting-waternet")
    paden = sorted(set(re.findall(r'href="(/vacature/[^"#?]+)"', t)))
    with ThreadPoolExecutor(6) as ex:
        return [o for o in ex.map(opdracht, paden) if o and not o["gesloten"]]


if __name__ == "__main__":
    vast = waterschappen.waternet()
    print(f"Waternet vast: {len(vast)} vacatures")
    for _, titel, schaal, _, sluit, link in vast:
        ster = "★" if PROJECT.search(titel) and schaal.isdigit() and int(schaal) >= 11 else " "
        print(f"{ster} {titel} | schaal {schaal or '?'} | sluit {sluit or 'n.b.'} | {link}")
    o = opdrachten()
    print(f"Waternet inhuur (MiPublic, open): {len(o)}")
    for x in o:
        ster = "★" if PROJECT.search(x["titel"]) and int(x["tarief"]) >= 100 else " "
        print(f"{ster} {x['titel']} | € {x['tarief']}/u | {x['uren']} u | {x['start']} t/m {x['eind']} | {x['zzp']} | "
              f"reageren t/m {x['tot'] or 'n.b.'} | {x['link']}")
