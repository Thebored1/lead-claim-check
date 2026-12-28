"""Country|adjective|region|capital|other big cities"""
import re

RAW = """Portugal|Portuguese|Iberia,southern Europe|Lisbon|Porto,Braga,Coimbra
Spain|Spanish|Iberia,southern Europe|Madrid|Barcelona,Valencia,Seville,Bilbao,Malaga,Zaragoza
France|French|western Europe|Paris|Lyon,Marseille,Toulouse,Nantes,Lille,Bordeaux,Nice,Strasbourg,Rennes
Germany|German|DACH,central Europe|Berlin|Munich,Hamburg,Cologne,Frankfurt,Stuttgart,Leipzig,Dusseldorf,Düsseldorf,Dortmund,Bremen,Hanover,Nuremberg,Dresden,Essen,Bonn
Austria|Austrian|DACH,central Europe|Vienna|Graz,Linz,Salzburg,Innsbruck
Switzerland|Swiss|DACH,central Europe|Bern|Zurich,Geneva,Basel,Lausanne
Italy|Italian|southern Europe|Rome|Milan,Turin,Bologna,Naples,Florence,Venice,Genoa,Verona,Palermo
Netherlands|Dutch|Benelux,Holland,western Europe|Amsterdam|Rotterdam,Utrecht,Eindhoven,The Hague,Groningen
Belgium|Belgian|Benelux,western Europe|Brussels|Antwerp,Ghent,Bruges,Liège
Luxembourg|Luxembourgish|Benelux,western Europe|Luxembourg|
United Kingdom|British|UK,England,English,Britain,Great Britain|London|Manchester,Birmingham,Leeds,Bristol,Liverpool,Sheffield,Newcastle,Nottingham,Leicester,Cambridge,Oxford,Reading,Brighton
Scotland|Scottish|UK,British,Britain,United Kingdom,Great Britain|Edinburgh|Glasgow,Aberdeen,Dundee,Inverness
Wales|Welsh|UK,British,Britain,United Kingdom,Great Britain|Cardiff|Swansea
Northern Ireland|Northern Irish|UK,United Kingdom|Belfast|
Ireland|Irish|western Europe|Dublin|Cork,Galway,Limerick
Sweden|Swedish|Nordic,Nordics,Scandinavia,Scandinavian,northern Europe|Stockholm|Gothenburg,Malmö,Malmo,Uppsala
Norway|Norwegian|Nordic,Nordics,Scandinavia,Scandinavian,northern Europe|Oslo|Bergen,Trondheim,Stavanger
Denmark|Danish|Nordic,Nordics,Scandinavia,Scandinavian,northern Europe|Copenhagen|Aarhus,Odense,Aalborg
Finland|Finnish|Nordic,Nordics,northern Europe|Helsinki|Tampere,Turku,Espoo,Oulu
Iceland|Icelandic|Nordic,Nordics|Reykjavik|
Estonia|Estonian|Baltic,Baltics|Tallinn|Tartu
Latvia|Latvian|Baltic,Baltics|Riga|
Lithuania|Lithuanian|Baltic,Baltics|Vilnius|Kaunas
Poland|Polish|central Europe,eastern Europe|Warsaw|Krakow,Kraków,Gdansk,Gdańsk,Wroclaw,Wrocław,Poznan,Poznań,Lodz,Katowice
Czech Republic|Czech|Czechia,central Europe|Prague|Brno,Ostrava,Plzen
Slovakia|Slovak|central Europe|Bratislava|Kosice
Hungary|Hungarian|central Europe|Budapest|Debrecen
Slovenia|Slovenian|central Europe|Ljubljana|Maribor
Croatia|Croatian|Balkans|Zagreb|Split
Serbia|Serbian|Balkans|Belgrade|Novi Sad
Romania|Romanian|eastern Europe|Bucharest|Cluj,Iasi,Timisoara
Bulgaria|Bulgarian|Balkans,eastern Europe|Sofia|Plovdiv,Varna
Greece|Greek|southern Europe|Athens|Thessaloniki
Turkey|Turkish|Türkiye|Ankara|Istanbul,Izmir
Ukraine|Ukrainian|eastern Europe|Kyiv|Lviv,Odesa,Kharkiv
United States|American|US,USA,America,States,North America|Washington|New York,Boston,Chicago,Austin,Denver,Seattle,San Francisco,Los Angeles,San Diego,Dallas,Houston,Atlanta,Miami,Philadelphia,Phoenix,Portland,Nashville,Detroit,Minneapolis,Charlotte,Tampa
Canada|Canadian|North America|Ottawa|Toronto,Montreal,Montréal,Vancouver,Calgary,Edmonton,Winnipeg,Halifax
Mexico|Mexican|Latin America|Mexico City|Guadalajara,Monterrey
Brazil|Brazilian|Latin America,South America|Brasilia|Sao Paulo,São Paulo,Rio de Janeiro,Curitiba,Porto Alegre
Argentina|Argentine|Latin America,South America,Argentinian|Buenos Aires|Cordoba,Rosario
Chile|Chilean|Latin America,South America|Santiago|Valparaiso
Colombia|Colombian|Latin America,South America|Bogota|Medellin,Cali
Peru|Peruvian|Latin America,South America|Lima|
India|Indian|South Asia,Asia|New Delhi|Delhi,Mumbai,Bangalore,Bengaluru,Pune,Hyderabad,Chennai,Kolkata,Ahmedabad,Jaipur,Gurgaon,Noida
Pakistan|Pakistani|South Asia,Asia|Islamabad|Karachi,Lahore
Bangladesh|Bangladeshi|South Asia,Asia|Dhaka|Chittagong
Singapore|Singaporean|Southeast Asia,Asia|Singapore|
Malaysia|Malaysian|Southeast Asia,Asia|Kuala Lumpur|Penang
Indonesia|Indonesian|Southeast Asia,Asia|Jakarta|Surabaya,Bandung
Philippines|Filipino|Southeast Asia,Asia|Manila|Cebu
Thailand|Thai|Southeast Asia,Asia|Bangkok|Chiang Mai
Vietnam|Vietnamese|Southeast Asia,Asia|Hanoi|Ho Chi Minh City
Japan|Japanese|Asia|Tokyo|Osaka,Kyoto,Nagoya
South Korea|Korean|Asia,Korea|Seoul|Busan
China|Chinese|Asia|Beijing|Shanghai,Shenzhen,Guangzhou
Hong Kong|Hong Kong|Asia|Hong Kong|
Taiwan|Taiwanese|Asia|Taipei|
Australia|Australian|Oceania|Canberra|Sydney,Melbourne,Brisbane,Perth,Adelaide
New Zealand|Kiwi|Oceania|Wellington|Auckland,Christchurch
United Arab Emirates|Emirati|UAE,Emirates,Gulf,Middle East|Abu Dhabi|Dubai,Sharjah
Saudi Arabia|Saudi|Gulf,Middle East|Riyadh|Jeddah
Israel|Israeli|Middle East|Jerusalem|Tel Aviv,Haifa
Egypt|Egyptian|North Africa,Africa|Cairo|Alexandria
Morocco|Moroccan|North Africa,Africa|Rabat|Casablanca,Marrakesh
Kenya|Kenyan|East Africa,Africa|Nairobi|Mombasa
Nigeria|Nigerian|West Africa,Africa|Abuja|Lagos,Ibadan
Ghana|Ghanaian|West Africa,Africa|Accra|Kumasi
South Africa|South African|Africa|Pretoria|Cape Town,Johannesburg,Durban"""
def _adj(rs): return [re.sub(r"(Africa|Asia|America)$", r"\1n", x) for x in rs if re.search(r"(?:Africa|Asia|America)$", x)]
CITY, WORDS = {}, set()
for _l in RAW.split("\n"):
    _c, _a, _r, _k, _o = _l.split("|"); _r = [x for x in _r.split(",") if x]
    for _t in [_k] + [x for x in _o.split(",") if x]: CITY[_t.lower()] = (_t, _c, _a, _r, _t == _k); WORDS.add(_t.lower())
    WORDS.update(x.lower() for x in (_c, _a, *_r))
EU = ("Europe", "European")
WORDS.update(("europe", "european"))
WORDS.update(x.lower() for v in CITY.values() for x in _adj(v[3]))
_EUR = {"Iberia", "southern Europe", "western Europe", "DACH", "central Europe", "eastern Europe", "Benelux", "Nordic", "Baltic", "Balkans", "UK"}


def describe(loc):
    """location text -> (short description, set of lower-case words that fit it)"""
    for part in [loc] + loc.split(","):
        h = CITY.get(part.strip().lower())
        if h:
            _, c, a, r, cap = h; fit = {x.lower() for x in (c, a, *r, *_adj(r))} | ({x.lower() for x in EU} if set(r) & _EUR else set())
            return f"{'capital of ' if cap else ''}{c}, {a}" + (f", {r[0]}" if r else ""), fit
    for l in RAW.split("\n"):
        c, a, r, *_ = l.split("|")
        if c.lower() in loc.lower(): return f"{c}, {a}", {x.lower() for x in (c, a, *r.split(","))}
    return "", set()
