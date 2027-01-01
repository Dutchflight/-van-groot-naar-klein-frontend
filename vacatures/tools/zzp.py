"""Houdt zzp/interim-opdrachten bij van Freep, MiPublic en De Publieke Partner.

Gebruik: python3 vacatures/tools/zzp.py
Schrijft vacatures/data/zzp-opdrachten.csv bij: projectleiding in civiel/infra/ruimte/energie/water in Zuid-Holland en Amsterdam, één rij per opdracht
(dezelfde opdracht op meerdere platforms telt één keer). Oude rijen blijven staan, zodat de telling per week klopt.
"""
import csv
import datetime
import html
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import freep  # noqa: E402
import mipublic  # noqa: E402
from drinkwater import get, veilig  # noqa: E402
from publicaties import REGIO  # noqa: E402

CSV = "vacatures/data/zzp-opdrachten.csv"
VELDEN = ["sleutel", "opdracht", "opdrachtgever", "plaats", "uren", "tarief", "contract", "geplaatst", "gevonden", "week", "maand",
          "sluit", "domein", "platforms", "link", "link_freep", "link_mipublic", "link_dpp", "link_freelance", "voorkeur"]


# voorkeur gebruiker: tarief >= € 100, 24-32 uur per week, korte reistijd vanuit Leiden (Katwijk extra interessant)
DICHTBIJ = re.compile(r"leiden|katwijk|oegstgeest|leiderdorp|voorschoten|zoeterwoude|noordwijk|teylingen|voorhout|sassenheim|warmond|wassenaar|"
                      r"kaag en braassem|alphen aan den rijn|midden-delfland|schipluiden|maasland|lisse|hillegom|rijnland|den haag|'s-gravenhage|delft|zoetermeer|rijswijk|"
                      r"leidschendam|haarlemmermeer|hoofddorp", re.I)

VERDER = re.compile(r"rotterdam|capelle|schiedam|vlaardingen|gouda|westland|amsterdam|haarlem|amstelveen|dordrecht", re.I)


def voorkeur(r):
    """Korte beoordeling t.o.v. de wensen van de gebruiker, bv. 'tarief ✓ · uren ✓ · reistijd ✓ (Katwijk)'."""
    getallen = [int(x) for x in re.findall(r"\d{2,3}", r["tarief"].replace(".", ""))]
    tarief = "tarief ✓" if getallen and max(getallen) >= 100 else ("tarief ✗" if getallen else "tarief ?")
    uren = [int(x) for x in re.findall(r"\d+", r["uren"])]
    if not uren:
        u = "uren ?"
    elif min(uren) <= 32 and max(uren) >= 24:
        u = "uren ✓"
    else:
        u = "uren ✗ (" + r["uren"] + ")"
    plek = r["opdrachtgever"] + " " + r["plaats"]
    reis = ("reistijd ✓" if DICHTBIJ.search(plek) else
            "reistijd ± (ca. 45-60 min)" if VERDER.search(plek) else "reistijd ?")
    if re.search(r"katwijk", plek, re.I):
        reis += " (Katwijk)"
    return " · ".join((tarief, u, reis))


NIET = re.compile(r"ondersteun|\bpmo\b|assistent|secretar|co[öo]rdin|officer|\bict\b|\bit\b|informatie|digital|\bai\b|"
                  r"data|huisvesting|vastgoed|facilit|sourcing|portal|jeugd|zorg|onderwijs", re.I)


# alleen het vakgebied van de gebruiker: civiel, infra, openbare ruimte, gebiedsontwikkeling, energie/warmte, water
VAKGEBIED = re.compile(r"civiel(?!e?\s*recht)|civieltechn|kunstwerk|infra|openbare ruimte|buitenruimte|wegen|brug|riool|"
                       r"water|dijk|kade|gebiedsontwikkel|deelgebied|ruimtelijk|energie|warmte|netbeheer|netcongestie|natuur|tractie|spoor|metro", re.I)
# opdrachtgevers die Freep onder Zuid-Holland zet maar buiten de regio liggen
BUITEN = re.compile(r"vijfheerenlanden|utrecht|lopik|heerlen|arnhem|abg.organisatie|alphen-chaam|baarle|gilze|dcmr", re.I)
ORG_VAKGEBIED = re.compile(r"stedin|tennet|alliander|waternet|dunea|evides|oasen|hoogheemraad|waterschap", re.I)


def relevant(titel, org=""):
    # vakgebied uit de titel; bij netbeheerders/waterbedrijven telt de opdrachtgever mee (ICT e.d. valt al af via NIET)
    if "verordening" in titel.lower():
        return False
    return bool(freep.ROL.search(titel)) and not NIET.search(titel) and bool(VAKGEBIED.search(titel) or ORG_VAKGEBIED.search(org))


def sleutel(titel, org):
    titel = re.sub(r"^\s*vacature( functiedomein \w+)?\s*:\s*", "", titel, flags=re.I)
    titel = re.sub(r"\s+[-–]\s+(cluster|team|afdeling|directie)\b.*$", "", titel, flags=re.I)
    org = re.sub(r"port of rotterdam", "havenbedrijf rotterdam", org, flags=re.I)
    titel = re.sub(r"\(.*?\)|\b(sr|senior|medior|junior)\b\.?", " ", titel, flags=re.I)
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower().replace("gemeente ", "").replace("stichting ", "")).strip()
    return norm(titel)[:60] + "|" + norm(org)[:40]


def bedrag(x):
    try:
        f = float(x)
    except (TypeError, ValueError):
        return ""
    return str(int(f)) if f == int(f) else f"{f:.2f}".replace(".", ",")


def van_freep():
    rijen = []
    for j in freep.opdrachten():
        if not (relevant(j["title"], j.get("company_name", "")) and freep.in_regio(j)) or BUITEN.search(j.get("company_name", "")):
            continue
        tarief = j.get("rate_max")
        rijen.append(dict(opdracht=j["title"], opdrachtgever=j.get("company_name", ""), plaats=j.get("location_province", ""),
                          uren=str(j.get("hours") or ""), tarief=tarief if tarief not in (None, "", "0") else "n.b.",
                          contract="", geplaatst=j["created_date"][:10], sluit="", platform="freep",
                          link="https://www.freep.nl/opdracht/" + j["slug"]))
    return rijen


def van_mipublic():
    rijen = []
    for o in mipublic.opdrachten():
        if not (relevant(o["titel"], o["org"]) and mipublic.in_regio(o)):
            continue
        rijen.append(dict(opdracht=o["titel"], opdrachtgever=o["org"], plaats=o["plaats"], uren=o["uren"],
                          tarief=bedrag(o["tarief"]) or "geen maximum",
                          contract="", geplaatst=o["geplaatst"], sluit=o["sluit"], platform="mipublic", link=o["url"]))
    return rijen


@veilig
def dpp_dag(url):
    p = get(url)
    datum = re.search(r"(\d{2})-(\d{2})-(20\d\d)/?$", url)
    geplaatst = f"{datum.group(3)}-{datum.group(2)}-{datum.group(1)}" if datum else ""
    rijen = []
    for blok in re.findall(r"<p><b>(.*?)</p>", p, re.S):
        titel = html.unescape(re.sub(r"<[^>]+>", "", blok.split("</b>")[0])).lstrip("* ").strip()
        tekst = html.unescape(re.sub(r"<[^>]+>", " ", blok.replace("<br />", "\n")))
        veld = lambda k: (re.search(k + r":\s*([^\n]+)", tekst) or [None, ""])[1].strip()
        link = re.findall(r'href="(https://depubliekepartner.nl/(?!zzp-of-detachering)[^"]+)"', blok)
        contract = " + ".join(c for c in ("Detachering", "ZZP") if re.search(r">\s*" + c + r"\s*<", blok))
        tarief = veld("Tarief").replace(" per uur", "").replace("–", "-")
        rijen.append(dict(opdracht=titel, opdrachtgever=veld("Organisatie"), plaats=veld("Locatie"),
                          uren=re.sub(r"\s*(uren|uur)?\s*per week", "", veld("Uren")), contract=contract,
                          tarief="geen maximum" if "geen" in tarief.lower() else tarief or "n.b.",
                          geplaatst=geplaatst, sluit="", platform="dpp", link=link[-1] if link else url))
    return rijen


def van_freelance():
    """Freelance.nl (civiele techniek): alleen status 'Gepubliceerd' en niet ouder dan 30 dagen."""
    script = __file__.rsplit("/", 1)[0] + "/freelance_nl.mjs"
    try:
        uit = subprocess.run(["node", script], capture_output=True, text=True, timeout=600).stdout
        lijst = json.loads(uit or "[]")
    except (subprocess.SubprocessError, ValueError, OSError):
        return []
    grens = datetime.date.today() - datetime.timedelta(days=30)
    rijen = []
    for o in lijst:
        try:
            d, m, j = (int(x) for x in o["geplaatst"].split("-"))
            geplaatst = datetime.date(j, m, d)
        except (ValueError, KeyError):
            continue
        plaats = o.get("plaats", "")
        if o.get("status") != "Gepubliceerd" or geplaatst < grens or not relevant(o["titel"]):
            continue
        if plaats and not REGIO.search(plaats):
            continue
        rijen.append(dict(opdracht=o["titel"], opdrachtgever="", plaats=plaats or "onbekend", uren=o.get("uren", ""),
                          tarief="n.b. (na inloggen)", contract="", geplaatst=geplaatst.isoformat(), sluit="",
                          platform="freelance", link=o["url"]))
    return rijen


def van_dpp(dagen=10):
    try:
        sm = get("https://depubliekepartner.nl/nieuwste-opdrachten-sitemap.xml")
    except Exception as e:  # bv. 429 Too Many Requests: overslaan, volgende week opnieuw
        print("De Publieke Partner overgeslagen:", e, file=sys.stderr)
        return []
    urls = re.findall(r"<loc>(https://depubliekepartner.nl/nieuwste-opdrachten/[^<]+)</loc>", sm)[-dagen:]
    with ThreadPoolExecutor(4) as ex:
        alle = [r for dag in ex.map(dpp_dag, urls) if dag for r in dag]
    # De Publieke Partner: de standplaats beslist (RVO in Heerlen valt af, ook al zit RVO ook in Den Haag)
    return [r for r in alle if relevant(r["opdracht"], r["opdrachtgever"]) and REGIO.search(r["plaats"])]


def samenvoegen(rows):
    """Voeg rijen samen met dezelfde (genormaliseerde) titel en dezelfde of een onbekende opdrachtgever."""
    groepen = {}
    for r in sorted(rows.values(), key=lambda r: (r["opdrachtgever"] == "", r["geplaatst"])):
        r["sleutel"] = sleutel(r["opdracht"], r["opdrachtgever"])
        titel, org = r["sleutel"].split("|", 1)
        titel, org = titel.replace(" ", ""), org[:15]
        doel = next((g for (t, o), g in groepen.items() if t == titel and (o == org or not org or not o)), None)
        if doel is None:
            groepen[(titel, org)] = r
            continue
        for veld in ("opdrachtgever", "plaats", "uren", "contract", "sluit", "gevonden"):
            if not doel.get(veld) and r.get(veld):
                doel[veld] = r[veld]
        if doel["tarief"] in ("", "n.b.", "n.b. (na inloggen)") and r["tarief"] not in ("", "n.b.", "n.b. (na inloggen)"):
            doel["tarief"] = r["tarief"]
        if r["geplaatst"] and r["geplaatst"] < doel["geplaatst"]:
            doel.update(geplaatst=r["geplaatst"], week=r["week"], maand=r["maand"])
        for p in ("freep", "mipublic", "dpp", "freelance"):
            doel["link_" + p] = doel.get("link_" + p) or r.get("link_" + p, "")
        extra = " + overheidzzp" if "overheidzzp" in doel["platforms"] + r["platforms"] else ""
        doel["platforms"] = " + ".join(p for p in ("freep", "mipublic", "dpp", "freelance") if doel.get("link_" + p)) + extra
    return {r["sleutel"]: r for r in groepen.values()}


if __name__ == "__main__":
    try:
        rows = {r["sleutel"]: r for r in csv.DictReader(open(CSV))
                if relevant(r["opdracht"], r["opdrachtgever"]) and not BUITEN.search(r["opdrachtgever"] + " " + r["plaats"])}
    except FileNotFoundError:
        rows = {}
    nieuw = 0
    def veilig_bron(f):
        try:
            return f()
        except Exception as e:  # bv. Freep achter Cloudflare-check (01-01-2027): overslaan, niet omzeilen
            print(f"{f.__name__} overgeslagen: {e}", file=sys.stderr)
            return []
    for r in [r for f in (van_freep, van_mipublic, van_dpp, van_freelance) for r in veilig_bron(f)]:
        k = sleutel(r["opdracht"], r["opdrachtgever"])
        oud = rows.get(k)
        if not oud:
            nieuw += 1
            d = datetime.date.fromisoformat(r["geplaatst"]) if r["geplaatst"] else datetime.date.today()
            oud = rows[k] = {v: "" for v in VELDEN}
            oud.update(sleutel=k, opdracht=r["opdracht"], opdrachtgever=r["opdrachtgever"], geplaatst=d.isoformat(),
                       gevonden=datetime.date.today().isoformat(),
                       week=str(d.isocalendar()[1]), maand=d.strftime("%Y-%m"), link=r["link"])
        for veld in ("plaats", "uren", "contract", "sluit"):
            if r[veld] and not oud[veld]:
                oud[veld] = r[veld]
        if r["tarief"] not in ("", "n.b.") and oud["tarief"] in ("", "n.b."):
            oud["tarief"] = r["tarief"]
        elif not oud["tarief"]:
            oud["tarief"] = r["tarief"]
        if r["geplaatst"] and r["geplaatst"] < oud["geplaatst"]:
            d = datetime.date.fromisoformat(r["geplaatst"])
            oud.update(geplaatst=r["geplaatst"], week=str(d.isocalendar()[1]), maand=d.strftime("%Y-%m"))
        oud["link_" + r["platform"]] = r["link"]
        extra = " + overheidzzp" if "overheidzzp" in oud.get("platforms", "") else ""
        oud["platforms"] = " + ".join(p for p in ("freep", "mipublic", "dpp", "freelance") if oud.get("link_" + p)) + extra

        oud["domein"] = "ja"
    rows = samenvoegen(rows)
    rows = {k: r for k, r in rows.items() if not BUITEN.search(r["opdrachtgever"] + " " + r["plaats"])}
    for r in rows.values():
        r["voorkeur"] = voorkeur(r)
    with open(CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=VELDEN)
        w.writeheader()
        w.writerows(sorted(rows.values(), key=lambda r: r["geplaatst"], reverse=True))
    print(f"{nieuw} nieuw, {len(rows)} totaal")
