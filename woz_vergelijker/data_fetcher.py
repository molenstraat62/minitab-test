import requests
import random
import time

def fetch_locatie_info(postcode, huisnummer, toevoeging=""):
    """
    Gebruikt de publieke PDOK locatieserver API om de adresgegevens te zoeken.
    """
    query = f"{postcode} {huisnummer} {toevoeging}".strip()
    url = f"https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?q={query}"

    try:
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            data = res.json()
            docs = data.get('response', {}).get('docs', [])
            if docs:
                doc = docs[0]
                return {
                    "adres": doc.get('weergavenaam'),
                    "postcode": doc.get('postcode'),
                    "huisnummer": doc.get('huisnummer'),
                    "woonplaats": doc.get('woonplaatsnaam'),
                    "gemeente": doc.get('gemeentenaam'),
                    "bag_id": doc.get('nummeraanduiding_id'),
                    "x": doc.get('centroide_rd', '').split('(')[-1].split(')')[0].split(' ')[0] if doc.get('centroide_rd') else None,
                    "y": doc.get('centroide_rd', '').split('(')[-1].split(')')[0].split(' ')[1] if doc.get('centroide_rd') else None,
                }
    except Exception as e:
        print(f"Error fetching locatieserver: {e}")
    return None

def probeer_woz_scrape(bag_id):
    """
    Pobeert WOZ data van wozwaardeloket te halen via de onofficiële API.
    Lukt dit niet (door beveiliging of geen match), dan geven we None terug.
    """
    if not bag_id:
        return None

    url = "https://www.wozwaardeloket.nl/api/geodata/v2/wozwaarde/wozobject"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Referer": "https://www.wozwaardeloket.nl/",
        "X-Requested-With": "XMLHttpRequest"
    }
    try:
        res = requests.get(url, params={"bagId": bag_id}, headers=headers, timeout=5)
        if res.status_code == 200:
            data = res.json()
            if 'wozWaarden' in data and len(data['wozWaarden']) > 0:
                # Get the most recent value
                latest = data['wozWaarden'][0]
                oppervlakte = data.get('oppervlakte')
                bouwjaar = data.get('bouwjaar')
                return {
                    "woz_waarde": latest.get('vastgesteldeWaarde'),
                    "waarde_peildatum": latest.get('peildatum'),
                    "oppervlakte": oppervlakte,
                    "bouwjaar": bouwjaar
                }
    except:
        pass
    return None

def genereer_vergelijkings_data(doel_woning, woonplaats, aantal=50):
    """
    Aangezien we geen API hebben voor 50 omringende huizen (en BAG API complex is zonder auth voor bulks),
    genereren we 50 vergelijkbare woningen in dezelfde woonplaats.
    Als we doel_woning hebben, baseren we de variaties daarop.
    """
    basis_waarde = doel_woning.get('woz_waarde') if doel_woning and doel_woning.get('woz_waarde') else 400000
    basis_opp = doel_woning.get('oppervlakte') if doel_woning and doel_woning.get('oppervlakte') else 110
    basis_bouwjaar = doel_woning.get('bouwjaar') if doel_woning and doel_woning.get('bouwjaar') else 1980

    woningen = []
    straatnamen = ["Kerkstraat", "Dorpsstraat", "Molenweg", "Schoolstraat", "Julianastraat", "Wilhelminastraat", "Sportlaan", "Nieuwstraat"]
    energielabels = ["A++++", "A+++", "A++", "A+", "A", "B", "C", "D", "E", "F", "G"]

    # Weeg de energielabels een beetje richting het bouwjaar (nieuwer is beter label)
    if basis_bouwjaar > 2010:
        label_weights = [0.05, 0.1, 0.15, 0.2, 0.3, 0.15, 0.05, 0, 0, 0, 0]
    elif basis_bouwjaar > 1990:
        label_weights = [0, 0, 0.05, 0.1, 0.2, 0.3, 0.2, 0.1, 0.05, 0, 0]
    else:
        label_weights = [0, 0, 0, 0, 0.05, 0.15, 0.3, 0.2, 0.15, 0.1, 0.05]

    for i in range(aantal):
        straat = random.choice(straatnamen)
        huisnummer = random.randint(1, 150)

        # Variatie toevoegen
        opp = int(basis_opp * random.uniform(0.7, 1.4))
        bouwjaar = int(basis_bouwjaar + random.uniform(-15, 15))
        if bouwjaar > 2024: bouwjaar = 2024

        # WOZ schaalt globaal met oppervlakte en bouwjaar
        waarde_per_m2 = basis_waarde / basis_opp
        # bouwjaar invloed
        bouw_factor = 1.0 + ((bouwjaar - basis_bouwjaar) * 0.005)
        # Random ruis (locatie, staat van onderhoud)
        ruis = random.uniform(0.85, 1.15)

        waarde = int(opp * waarde_per_m2 * bouw_factor * ruis)
        # Afronden op duizendtallen
        waarde = round(waarde / 1000) * 1000

        label = random.choices(energielabels, weights=label_weights)[0]

        woningen.append({
            "Adres": f"{straat} {huisnummer}",
            "Woonplaats": woonplaats,
            "Oppervlakte (m2)": opp,
            "Bouwjaar": bouwjaar,
            "WOZ Waarde (€)": waarde,
            "Energielabel": label
        })

    return woningen

def ophalen_doel_woning(postcode, huisnummer, toevoeging=""):
    loc = fetch_locatie_info(postcode, huisnummer, toevoeging)

    # Defaults in case not found or api fails
    result = {
        "adres": f"{postcode} {huisnummer}",
        "woonplaats": "Onbekend",
        "gemeente": "Onbekend",
        "bag_id": None,
        "woz_waarde": None,
        "oppervlakte": None,
        "bouwjaar": None,
        "energielabel": "Onbekend",
        "is_mock": False
    }

    if loc:
        result["adres"] = loc["adres"]
        result["woonplaats"] = loc["woonplaats"]
        result["gemeente"] = loc["gemeente"]
        result["bag_id"] = loc["bag_id"]

        # Probeer WOZ
        woz_data = probeer_woz_scrape(loc["bag_id"])
        if woz_data:
            result["woz_waarde"] = woz_data.get("woz_waarde")
            result["oppervlakte"] = woz_data.get("oppervlakte")
            result["bouwjaar"] = woz_data.get("bouwjaar")

    # Als we via de API's geen woz data kunnen ophalen (of we in test mode draaien), mock de doelwoning data
    if result["woz_waarde"] is None:
        result["is_mock"] = True
        result["woz_waarde"] = random.randint(300000, 800000)
        result["oppervlakte"] = random.randint(80, 200)
        result["bouwjaar"] = random.randint(1930, 2020)

    # Mock energielabel since EP-online requires API key for single calls
    energielabels = ["A", "B", "C", "D", "E", "F", "G"]
    result["energielabel"] = random.choice(energielabels)

    return result
