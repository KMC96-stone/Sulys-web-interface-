#!/usr/bin/env python3
"""
Sulys MotorSports inventory server - MOBILE EDITION
Written for Zach's phone Python app, Dec 25 2026.

ONE file. No folders, no other files needed.
The car list and web pages are baked right into this code.

Run it, then tap "Open server" in the app.
"""
import csv
import io
import json
import os
import re
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

# ---------------------------------------------------------------------------
# THE CAR LIST (Sulys lot, Dec 25 2026, oldest-listed first)
# This is the inventory.csv file, pasted straight into the code.
# ---------------------------------------------------------------------------
INVENTORY_CSV = """#,Year,Make,Model,Trim,Mileage,Price,Color
1,2020,Nissan,Versa,SV,"113,688","$8,799",Silver
2,2017,Porsche,Cayenne,Platinum Edition,"129,926","$15,999",Mahogany Metallic
3,2013,BMW,X3,xDrive28i,"116,684","$6,999",Jet Black
4,2015,Ford,F-350 Super Duty,XL,"85,237","$13,999",Oxford White
5,2023,Dodge,Challenger,R/T,"44,073","$29,999",White Knuckle Clear Coat
6,2011,Ford,E-Series,E-450 SD,"73,667","$22,999",Brown
7,2010,Chevrolet,Avalanche,LTZ,"180,231","$6,999",Black
8,2020,Toyota,Sienna,L 7-Passenger,"243,339","$10,299",Celestial Silver Metallic
9,2015,Audi,A4,2.0T Premium,"156,348","$6,999",Black
10,2018,Nissan,Sentra,SV,"96,781","$7,999",Gun Metallic
11,2018,Nissan,Titan,PRO-4X,"145,606","$17,224",Black
12,2010,Chrysler,Town and Country,Touring,"186,269","$4,999",White
13,2022,Genesis,GV70,2.5T Standard,"163,447","$16,999",Red
14,2017,Nissan,Sentra,SV,"164,152","$6,620",Silver
15,2017,Ram,1500,Tradesman,"195,615","$10,999",White
16,2017,Nissan,Rogue Sport,SL,"197,134","$7,999",Gray
17,2019,Ford,F-150,XL,"242,346","$8,999",White
18,2019,Ford,F-150,XL,"207,215","$10,999",White
19,2008,INFINITI,G35,x,"130,682","$8,999",Black
20,2015,Mercedes-Benz,S-Class,S 550 4MATIC,"252,239","$16,999",White
21,2022,Ram,ProMaster City,Base,"94,568","$15,999",White
22,2022,Polestar,2,Long Range Dual Motor,"32,825","$19,999",Blue
23,2017,Chevrolet,Suburban,LS,"102,609","$22,999",Black
24,2021,Volkswagen,ID.4,Pro S,"65,608","$17,999",Blue
25,2021,Ford,Mustang,EcoBoost Premium,"100,609","$14,999",Gray
26,2022,Ford,F-150,XL,"182,192","$14,299",White
27,2010,Ford,F-350 Super Duty,Lariat,"143,773","$15,999",Green
28,2017,Audi,A8 L,3.0T quattro,"160,111","$12,999",Black
29,2015,Cadillac,Escalade,Luxury,"226,662","$12,999",Tan
30,2020,Chevrolet,Colorado,Work Truck,"132,240","$14,995",White
31,2025,Tesla,Model 3,Long Range,"11,701","$39,999",Red
32,2019,Ford,Mustang,EcoBoost Premium,"99,765","$18,125",Blue
33,2023,Dodge,Challenger,SRT Hellcat Jailbreak,"5,505","$69,999",Green
34,2017,Nissan,Armada,SV,"163,400","$9,999",Gray
35,2019,Mercedes-Benz,GLA,GLA 250,"133,443","$12,999",Black
36,2014,Chevrolet,Volt,Premium,"167,282","$6,275",Silver
37,2021,Tesla,Model 3,Long Range,"41,173","$28,999",Red
38,2014,Dodge,Challenger,Rallye Redline,"195,291","$9,999",Black
39,2015,MINI,Countryman,Cooper S,"127,298","$9,999",Gray
40,2018,Tesla,Model 3,Long Range,"250,019","$16,999",Black
41,2015,Chrysler,300,Limited,"155,702","$9,999",Gray
42,2017,Ford,Mustang,Shelby GT350,"21,965","$57,999",Black
43,2022,BMW,C 400,Standard,"3,092","$7,500",
44,2011,Chevrolet,Silverado 1500,LT,"287,123","$4,000",Summit White
45,2019,Nissan,NV,3500 HD SV,"145,926","$17,999",White
46,2020,Ford,Transit,350 XL,"112,372","$24,999",White
47,2025,Dodge,Charger,Daytona R/T,"2,789","$33,279",Black
48,2025,Dodge,Charger,Daytona R/T,"1,425","$33,999",Gray
49,2026,Tesla,Model 3,Premium,"37","$44,999",Gray
50,2020,Mercedes-Benz,Sprinter,2500,"114,082","$25,999",Arctic White
51,2011,BMW,5 Series,550i xDrive,"144,269","$9,999",Carbon Black Metallic
52,2015,Dodge,Charger,SXT,"238,581","$9,999",Phantom Black Tri-Coat Pearl
53,2019,Tesla,Model 3,Standard Range Plus,"146,127","$18,999",Solid Black
54,2021,Kia,K5,LXS,"52,028","$19,999",Ebony Black
55,2013,Cadillac,ATS,2.5L,"104,344","$8,225",Black Raven
56,2020,Ford,Escape,SE,"94,611","$12,785",Gray
57,2021,Kia,K5,LXS,"81,976","$18,999",Gravity Gray
58,2017,Nissan,Altima,2.5 SL,"135,618","$5,999",Silver
59,2015,Subaru,WRX,Premium,"147,989","$10,999",Gray
60,2021,Tesla,Model Y,Long Range,"117,366","$25,999",White
61,2020,Ford,F-150,XL,"126,639","$19,999",Black
62,2025,Ram,ProMaster,Tradesman 2500,"12,852","$29,999",Bright White Clear Coat
63,2025,Ram,ProMaster,Tradesman 2500,"14,779","$30,799",Bright White Clear Coat
64,2014,Toyota,Corolla,LE,"170,871","$9,999",Super White
65,2023,Nissan,Kicks,SV,"81,982","$15,999",Super Black
66,2016,Jeep,Cherokee,Latitude,"155,717","$9,999",Granite Crystal Metallic Clear Coat
67,2016,Mercedes-Benz,C-Class,C 300 Luxury,"188,268","$10,999",Dakota Brown Metallic
68,2025,Nissan,Kicks,S,"116,393","$17,999",Super Black
69,2022,Chevrolet,Bolt EUV,Premier,"61,069","$19,999",Mosaic Black Metallic
70,2013,Ford,F-150,XLT,"151,956","$8,999",Blue Flame Metallic
71,2017,GMC,Yukon,SLT,"196,857","$14,999",Onyx Black
72,2020,Chevrolet,Equinox,LS,"111,766","$11,999",Silver Ice Metallic
73,2016,Honda,Civic,EX-L w/Navi,"124,379","$14,999",Lunar Silver Metallic
74,2018,Hyundai,TUCSON,SE,"118,776","$11,999",Molten Silver
75,2019,Dodge,Grand Caravan,SE Plus,"148,730","$8,930",Billet Clear Coat
76,2017,Tesla,Model S,100D,"86,346","$24,999",Pearl White Multi-Coat
77,2012,Honda,Accord,SE,"247,123","$5,999",Black
78,2019,Ram,1500,Tradesman,"147,409","$13,999",White
79,2014,MINI,Countryman,Cooper S ALL4,"97,317","$7,999",White
80,2021,Nissan,NV,3500 HD SV,"178,786","$17,799",Glacier White
81,2016,Cadillac,Escalade ESV,Premium Collection,"118,239","$24,999",Black Raven
82,2019,Ford,Transit,250,"105,213","$18,999",Oxford White
83,2017,Nissan,Sentra,SR TURBO,"135,835","$8,999",Gun Metallic
84,2017,MINI,Countryman,Cooper S ALL4,"126,560","$11,999",Midnight Black Metallic
85,2017,Chrysler,Pacifica,Touring-L Plus,"149,103","$9,900",Granite Crystal Metallic Clear Coat
86,2000,BMW,Z3,2.3,"75,718","$9,999",Impala Brown Metallic
87,2017,GMC,Acadia,SLE-2,"140,984","$11,999",Crimson Red Tintcoat
88,2021,Lexus,IS 300,Base,"111,514","$26,999",Cloudburst Gray
89,2015,Cadillac,Escalade ESV,Base,"161,927","$17,999",White Diamond Tricoat
90,2015,Ford,F-150,XLT,"114,306","$19,999",Race Red/Magnetic Metallic
91,2022,Chevrolet,Malibu,LT,"99,059","$15,999",Mosaic Black Metallic
92,2021,Ram,ProMaster,2500 159 WB,"369,074","$14,999",Bright White Clear Coat
93,2015,Jeep,Grand Cherokee,Limited,"147,167","$11,999",Billet Silver Metallic Clear Coat
94,2022,Ford,Transit,250,"247,861","$14,999",Oxford White
95,2017,Ram,1500,SLT,"151,698","$16,999",Bright Red
96,2022,Chevrolet,Silverado 1500,RST,"126,586","$29,999",Dark Ash Metallic
97,2017,GMC,Yukon XL,SLT,"178,785","$15,999",Gray
98,2020,Toyota,Camry Hybrid,LE,"158,671","$16,999",White
99,2021,Chevrolet,Trailblazer,LT,"90,192","$16,999",Mosaic Black Metallic
100,2019,Nissan,Altima,2.5 SV,"166,112","$10,999",Gray
101,2017,Mercedes-Benz,GLE,GLE 350 4MATIC,"172,717","$18,999",Polar White
102,2018,Jeep,Wrangler JK Unlimited,Sport S,"176,326","$13,999",Chief Clear Coat
103,2020,Chevrolet,Silverado 1500,RST,"140,807","$24,999",Summit White
104,2016,Kia,Optima,LX,"57,027","$12,999",Sangria
105,2015,BMW,X5,xDrive50i,"70,679","$16,999",Black Sapphire Metallic
106,2017,Honda,Accord,EX-L,"102,768","$18,999",Burgundy
107,2016,GMC,Canyon,SLE,"177,406","$15,999",Cyber Gray Metallic
108,2019,Honda,Civic,LX,"63,232","$19,999",Blue
109,2017,Chrysler,300,S,"176,224","$11,999",Bright White Clear Coat
110,2015,Land Rover,Range Rover Evoque,Pure Plus,"141,906","$10,999",Yulong White
111,2018,Tesla,Model 3,Long Range,"116,770","$16,999",Red Multi-Coat
112,2018,Honda,Civic,Touring,"145,795","$17,999",White Orchid Pearl
113,2021,Chevrolet,Tahoe,LT,"142,101","$34,999",MSP Blue
114,2020,Mercedes-Benz,CLA,CLA 250 4MATIC,"115,187","$19,999",Blue
115,2022,Chevrolet,Colorado,LT,"139,450","$19,999",White
116,2020,Toyota,Camry,SE Nightshade,"165,837","$18,999",Black
117,2018,Volkswagen,Atlas,2.0T S,"112,779","$18,999",Gray
118,2017,Chevrolet,Malibu,Hybrid,"48,515","$10,999",White"""

# Zach's hand corrections - the Titan is white, whatever the website says.
CORRECTIONS = [
    {"year": 2018, "make": "Nissan", "model": "Titan",
     "field": "color", "value": "White"},
]

# ---------------------------------------------------------------------------
# THE WEB PAGES (also baked in - no public/ folder on a phone)
# ---------------------------------------------------------------------------
HOMEPAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sulys MotorSports</title>
<style>body{font-family:system-ui,sans-serif;margin:2rem auto;max-width:40rem;
padding:0 1rem;line-height:1.5}a{color:#b8860b}
code{background:#f0f0f0;padding:.1rem .35rem;border-radius:.25rem}</style>
</head><body>
<h1>Sulys MotorSports</h1>
<p>Lot inventory lookup, oldest-listed first. Running on Zach's phone.</p>
<p><strong><a href="/inventory.html">Search the lot &rarr;</a></strong></p>
<h2>API doors</h2>
<ul>
<li><code>/api/inventory</code> - every vehicle</li>
<li><code>/api/inventory?q=truck</code> - search</li>
<li><code>/api/inventory?max_price=10000&amp;sort=price</code> - under $10k</li>
<li><code>/api/inventory/stats</code> - count, prices, makes</li>
<li><code>/api/health</code> - heartbeat</li>
</ul></body></html>"""

SEARCH_PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sulys - Search the Lot</title>
<style>body{font-family:system-ui,sans-serif;margin:2rem auto;max-width:48rem;
padding:0 1rem;line-height:1.5}input,select,button{font-size:1rem;padding:.45rem}
table{border-collapse:collapse;width:100%;margin-top:1rem}
th,td{text-align:left;padding:.4rem;border-bottom:1px solid #ddd}
.muted{color:#666}</style>
</head><body>
<h1>Search the lot</h1>
<form id="search">
<input id="q" placeholder="truck, K5, white...">
<input id="max_price" type="number" placeholder="Max price">
<select id="sort">
<option value="oldest">Oldest listed</option>
<option value="price">Price: low to high</option>
<option value="price_desc">Price: high to low</option>
<option value="year_desc">Year: newest</option>
<option value="miles">Mileage: lowest</option>
</select>
<button>Search</button>
</form>
<p class="muted" id="status"></p>
<table><thead><tr><th>#</th><th>Vehicle</th><th>Miles</th>
<th>Price</th><th>Color</th></tr></thead>
<tbody id="rows"></tbody></table>
<script>
const fmt = n => n == null ? "-" : n.toLocaleString();
async function run() {
  const params = new URLSearchParams();
  const q = document.getElementById("q").value.trim();
  const max = document.getElementById("max_price").value;
  if (q) params.set("q", q);
  if (max) params.set("max_price", max);
  params.set("sort", document.getElementById("sort").value);
  const res = await fetch("/api/inventory?" + params);
  const data = await res.json();
  document.getElementById("status").textContent =
    data.count + " vehicle(s) - " + data.source;
  document.getElementById("rows").innerHTML = data.vehicles.map(v =>
    "<tr><td>" + v.lot_order + "</td><td>" + v.year + " " + v.make + " " +
    v.model + " " + v.trim + "</td><td>" + fmt(v.mileage) + "</td><td>$" +
    fmt(v.price) + "</td><td>" + v.color + "</td></tr>").join("");
}
document.getElementById("search").addEventListener("submit", e => {
  e.preventDefault(); run();
});
run();
</script></body></html>"""


def clean_number(text):
    """Turn '$19,999' into the number 19999."""
    digits = re.sub(r"[^0-9.]", "", text or "")
    return float(digits) if digits else None


def load_inventory():
    """Read the baked-in car list into labeled bundles, one per vehicle."""
    vehicles = []
    for row in csv.DictReader(io.StringIO(INVENTORY_CSV)):
        price = clean_number(row["Price"])
        miles = clean_number(row["Mileage"])
        vehicles.append({
            "lot_order": int(row["#"]),
            "year": int(row["Year"]),
            "make": row["Make"],
            "model": row["Model"],
            "trim": row["Trim"],
            "mileage": int(miles) if miles is not None else None,
            "price": int(price) if price is not None else None,
            "color": row["Color"],
        })
    for fix in CORRECTIONS:
        for v in vehicles:
            if (v["year"] == fix["year"] and v["make"] == fix["make"]
                    and v["model"] == fix["model"]):
                v[fix["field"]] = fix["value"]
    return vehicles


class Handler(BaseHTTPRequestHandler):
    """Answers every knock on the door."""

    def send_body(self, body, content_type, status=200):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, obj, status=200):
        self.send_body(json.dumps(obj), "application/json", status)

    def inventory(self, query):
        vehicles = load_inventory()
        q = query.get("q", [""])[0].lower()
        if q:
            vehicles = [v for v in vehicles
                        if q in f"{v['year']} {v['make']} {v['model']} "
                                f"{v['trim']} {v['color']}".lower()]
        make = query.get("make", [""])[0].lower()
        if make:
            vehicles = [v for v in vehicles if v["make"].lower() == make]
        filters = [
            ("max_price", "price",   lambda value, cap: value <= cap),
            ("max_miles", "mileage", lambda value, cap: value <= cap),
            ("min_year",  "year",    lambda value, cap: value >= cap),
        ]
        for name, field, keep in filters:
            if name in query:
                cap = float(query[name][0])
                vehicles = [v for v in vehicles
                            if v[field] is not None and keep(v[field], cap)]
        sorts = {
            "oldest":     (lambda v: v["lot_order"], False),
            "price":      (lambda v: v["price"] or 10**9, False),
            "price_desc": (lambda v: v["price"] or 0, True),
            "year":       (lambda v: v["year"], False),
            "year_desc":  (lambda v: v["year"], True),
            "miles":      (lambda v: v["mileage"] or 10**9, False),
        }
        sort_by, reverse = sorts.get(query.get("sort", ["oldest"])[0],
                                     sorts["oldest"])
        vehicles.sort(key=sort_by, reverse=reverse)
        total = len(vehicles)
        limit = int(query.get("limit", ["200"])[0])
        self.send_json({
            "count": total,
            "returned": min(total, limit),
            "source": "Sulys inventory, Dec 25 2026, oldest-listed first",
            "vehicles": vehicles[:limit],
        })

    def stats(self):
        vehicles = load_inventory()
        prices = [v["price"] for v in vehicles if v["price"]]
        makes = {}
        for v in vehicles:
            makes[v["make"]] = makes.get(v["make"], 0) + 1
        self.send_json({
            "vehicles": len(vehicles),
            "price_min": min(prices),
            "price_max": max(prices),
            "price_avg": round(sum(prices) / len(prices)),
            "makes": dict(sorted(makes.items(), key=lambda kv: -kv[1])),
            "source": "Sulys inventory, Dec 25 2026",
        })

    def do_GET(self):
        parsed = urlparse(self.path)
        path, query = parsed.path, parse_qs(parsed.query)
        if path in ("/", "/index.html"):
            return self.send_body(HOMEPAGE, "text/html; charset=utf-8")
        if path == "/inventory.html":
            return self.send_body(SEARCH_PAGE, "text/html; charset=utf-8")
        if path == "/api/health":
            return self.send_json({"ok": True, "service": "sulys-mobile"})
        if path == "/api/time":
            return self.send_json(
                {"server_time": datetime.now(timezone.utc).isoformat()})
        if path == "/api/inventory":
            return self.inventory(query)
        if path == "/api/inventory/stats":
            return self.stats()
        return self.send_json(
            {"error": "unknown endpoint", "path": path}, 404)

    def log_message(self, *args):
        pass  # keep the phone terminal clean


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"Sulys server running on port {port}")
    print("Tap 'Open server' in the app. Stop button shuts it down.")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
