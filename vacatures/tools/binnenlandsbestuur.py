"""Vacatures via Binnenlands Bestuur voor gemeenten zonder eigen (leesbare) vacaturesite: Haarlemmermeer en Katwijk.

Gebruik: python3 vacatures/tools/binnenlandsbestuur.py
Zoekt op organisatienaam, leest per vacature werkgever (JSON-LD), salaris, schaal, uren en sluitdatum.
★ = projectleiding/projectmanagement (ook technisch manager, omgevingsmanager, ambtelijk/integraal opdrachtgever).
"""
import html
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drinkwater import get, veilig  # noqa: E402

BASIS = "https://www.binnenlandsbestuur.nl"
GEMEENTEN = {"haarlemmermeer": "Gemeente Haarlemmermeer", "katwijk": "Gemeente Katwijk"}
PROJECT = re.compile(r"project ?leider|project ?manager|programma ?manager|technisch manager|omgevingsmanager|"
                     r"opdrachtgever|kwartiermaker|gebiedsmanager", re.I)
NIET = re.compile(r"stage|stagiair|co[öo]rdinator|teamleider", re.I)


def tekst(t):
    t = re.sub(r"(?s)<(script|style|head).*?</\1>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


@veilig
def vacature(pad):
    t = get(BASIS + pad)
    w = tekst(t)
    org = (re.search(r'"hiringOrganization":\{"@type":"Organization","name":"([^"]+)"', t) or
           re.search(r'"name":"(Gemeente [^"]+)"', t))
    titel = (re.search(r'"title":"([^"]+)"', t) or [None, pad])[1]
    salaris = re.search(r"€\s?([\d.]+)\s?-\s?€\s?([\d.]+) p/m", w)
    schaal = re.search(r"[Ss]chaal (\d+(?:/\d+)?)", w)
    uren = re.search(r"(\d+(?:\s?-\s?\d+)?) uur", w)
    sluit = re.search(r'"validThrough":"(\d{4}-\d\d-\d\d)', t)
    geplaatst = re.search(r'"datePosted":"(\d{4}-\d\d-\d\d)', t)
    noemt = [n for n in GEMEENTEN.values() if n.lower() in w.lower()]
    return dict(noemt=noemt, org=org.group(1) if org else "", titel=html.unescape(titel), schaal=schaal.group(1) if schaal else "",
                salaris=f"€ {salaris.group(1)} – {salaris.group(2)}" if salaris else "", uren=uren.group(1) if uren else "",
                sluit=sluit.group(1) if sluit else "", geplaatst=geplaatst.group(1) if geplaatst else "", link=BASIS + pad)


def vacatures():
    uit = []
    for zoek, naam in GEMEENTEN.items():
        paden = set()
        for p in range(1, 8):
            nieuw = set(re.findall(r'href="(/vacatures/[a-z0-9-]+)"', get(f"{BASIS}/vacatures?search={zoek}&page={p}"))) - paden
            if not nieuw:
                break
            paden |= nieuw
        with ThreadPoolExecutor(6) as ex:
            uit += [v for v in ex.map(vacature, sorted(paden)) if v and (v["org"] == naam or naam in v["noemt"])]
    return uit


if __name__ == "__main__":
    for x in vacatures():
        ster = "★" if PROJECT.search(x["titel"]) and not NIET.search(x["titel"]) else " "
        print(f"{ster} {x['org'].replace('Gemeente ', '')} | {x['titel']} | schaal {x['schaal'] or '?'} | {x['salaris']} | "
              f"{x['uren']} u | geplaatst {x['geplaatst']} | sluit {x['sluit'] or 'n.b.'} | {x['link']}")
