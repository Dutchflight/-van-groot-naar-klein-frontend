"""Inhuuropdrachten via Van Dijk Employment Services (o.a. raamcontract Hoogheemraadschap van Rijnland).

Gebruik: python3 vacatures/tools/vandijk.py
Toont opdrachten over keringen/dijkversterking/waterveiligheid of bij Rijnland/Delfland, met uren, looptijd en gespreksdatum.
"""
import html
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drinkwater import get, veilig  # noqa: E402

BASIS = "https://www.vandijkwerkt.nl/"
THEMA = re.compile(r"kering|dijkversterking|dijken|waterveiligheid|hwbp|hoogheemraadschap van rijnland|delfland", re.I)


def tekst(t):
    t = re.sub(r"(?s)<(script|style|head|nav|footer).*?</\1>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


@veilig
def opdracht(pad):
    w = re.sub(r"(?i)van dijk", "", tekst(get(BASIS + pad)))
    if not THEMA.search(w):
        return None
    veld = lambda k: (re.search(k + r":? ([^:]{0,80}?)(?= [A-Z][a-z]+:| Gesprek| Locatie| Looptijd|$)", w) or [None, ""])[1]
    titel = re.sub(r"^\d+-", "", pad.rsplit("/", 1)[1][:-5]).replace("-", " ").capitalize()
    org = "Rijnland" if re.search(r"hoogheemraadschap van rijnland", w, re.I) else "Delfland" if re.search(r"delfland", w, re.I) else ""
    uren = re.search(r"(?:Parttime|Fulltime): ([\d\-– ]+uur)", w)
    return dict(titel=titel, org=org, uren=uren.group(1) if uren else "", looptijd=veld("Looptijd"),
                locatie=veld("Locatie"), gesprek=veld("Gesprek"), link=BASIS + pad)


def opdrachten():
    paden = set()
    for p in range(1, 15):
        nieuw = set(re.findall(r'(vacature-overzicht/\d+-[^"#?]+\.html)', get(BASIS + f"vacature-overzicht/?page={p}"))) - paden
        if not nieuw:
            break
        paden |= nieuw
    with ThreadPoolExecutor(6) as ex:
        return len(paden), [o for o in ex.map(opdracht, sorted(paden)) if o]


if __name__ == "__main__":
    n, o = opdrachten()
    print(f"{n} opdrachten bij Van Dijk; keringen/Rijnland/Delfland:")
    for x in o:
        ster = "★" if re.search(r"kering|dijk|waterveiligheid|hwbp", x["titel"] + x["looptijd"], re.I) or x["org"] else " "
        print(f"{ster} {x['titel']} | {x['org'] or '?'} | {x['uren']} | looptijd {x['looptijd']} | {x['locatie']} | gesprek {x['gesprek']} | {x['link']}")
