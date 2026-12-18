"""Brands to scrape from HelloPeter.

slug = the part after hellopeter.com/ on the brand's review page.
Run `python verify_slugs.py` after editing to confirm every slug is valid.
industry = specific label; the consolidated bucket is derived in platform_upsert.py.
"""

# History depth (Kev, 2026-12-01). The weekly run reads the last 10 days. A brand with
# "history_from" (a date) or "history_days" is also read back that far, once, the first
# time its stored HelloPeter reviews don't reach that far (see main.py). Hard hitters go
# back to 1 July 2026, where the banks' and telcos' HelloPeter history already starts.
HARD_HITTER_FROM = "2026-07-01"

HELLOPETER_BUSINESSES = [
    # --- Banking ---
    {"brand_name": "Absa", "slug": "absa", "industry": "Banking", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Capitec", "slug": "capitec-bank", "industry": "Banking", "history_from": HARD_HITTER_FROM},
    {"brand_name": "FNB", "slug": "first-national-bank", "industry": "Banking", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Standard Bank", "slug": "standard-bank", "industry": "Banking", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Nedbank", "slug": "nedbank", "industry": "Banking", "history_from": HARD_HITTER_FROM},
    {"brand_name": "African Bank", "slug": "african-bank", "industry": "Banking", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Discovery Bank", "slug": "discovery-bank", "industry": "Banking", "history_from": HARD_HITTER_FROM},
    {"brand_name": "GoTyme", "slug": "tymebank", "industry": "Banking", "history_from": HARD_HITTER_FROM},

        # --- E-Commerce & Online Marketplaces (added 2026-12-15, Kev) ---
    {"brand_name": "Takealot", "slug": "take2takealot", "industry": "E-Commerce & Online Marketplaces"},
    {"brand_name": "Superbalist", "slug": "superbalist-com", "industry": "E-Commerce & Online Marketplaces", "history_days": 60},
    {"brand_name": "OneDayOnly", "slug": "onedayonly-offers", "industry": "E-Commerce & Online Marketplaces", "history_days": 60},
    {"brand_name": "Bash", "slug": "bash", "industry": "E-Commerce & Online Marketplaces"},
    {"brand_name": "MyRunway", "slug": "myrunwaycoza", "industry": "E-Commerce & Online Marketplaces", "history_days": 60},

    # --- Telecoms / ISP ---
    {"brand_name": "Vodacom", "slug": "vodacom", "industry": "Telecoms", "history_from": HARD_HITTER_FROM},
    {"brand_name": "MTN", "slug": "mtn", "industry": "Telecoms", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Cell C", "slug": "cell-c", "industry": "Telecoms", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Telkom", "slug": "telkom", "industry": "Telecoms", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Rain", "slug": "rain-internet-service-provider", "industry": "Telecoms", "history_from": HARD_HITTER_FROM},

    # --- Insurance ---
    {"brand_name": "Discovery Insure", "slug": "discovery-insure", "industry": "Insurance"},
    {"brand_name": "OUTsurance", "slug": "outsurance", "industry": "Insurance"},
    {"brand_name": "Santam", "slug": "santam", "industry": "Insurance"},
    {"brand_name": "MiWay", "slug": "miway", "industry": "Insurance"},

    # --- Retail ---
    {"brand_name": "Checkers Sixty60", "slug": "checkers-sixty60", "industry": "Retail"},
    {"brand_name": "Pick n Pay", "slug": "pick-n-pay", "industry": "Retail"},
    {"brand_name": "Woolworths", "slug": "woolworths", "industry": "Retail"},
    {"brand_name": "Checkers", "slug": "checkers-checkers-hypers", "industry": "Traditional Supermarkets & Grocery Retail"},
    {"brand_name": "Shoprite", "slug": "shoprite", "industry": "Traditional Supermarkets & Grocery Retail"},

    # --- Restaurants / delivery ---
    {"brand_name": "Mr D Food", "slug": "mr-delivery", "industry": "Quick-Commerce & Digital Grocery Delivery"},
    {"brand_name": "KFC", "slug": "kfc", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Nando's", "slug": "nandos", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Burger King", "slug": "burger-king-south-africa-pty-ltd", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Debonairs Pizza", "slug": "debonairs-pizza", "industry": "QSR", "history_from": HARD_HITTER_FROM},

    # --- Fashion (added 2026-11-21) ---
    {"brand_name": "Foschini", "slug": "foschini", "industry": "Fashion, Apparel & Footwear"},
    {"brand_name": "Jet", "slug": "jet", "industry": "Fashion, Apparel & Footwear"},
    {"brand_name": "Edgars", "slug": "edgars", "industry": "Retail"},
    {"brand_name": "Mr Price", "slug": "mr-price", "industry": "Retail"},

    # --- Restaurants (added 2026-11-21) ---
    {"brand_name": "McDonald's", "slug": "mcdonalds", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Pedros", "slug": "pedros-chicken", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "RocoMamas", "slug": "rocomamas", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Hungry Lion", "slug": "hungry-lion", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Steers", "slug": "steers", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Wimpy", "slug": "wimpy", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Spur", "slug": "spur-steak-ranches", "industry": "QSR", "history_from": HARD_HITTER_FROM},

    # --- QSR gaps (added 2026-12-01: no HelloPeter collection, where the complaints are) ---
    {"brand_name": "Chicken Licken", "slug": "chicken-licken", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Ocean Basket", "slug": "ocean-basket", "industry": "QSR", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Roman's Pizza", "slug": "romans-pizza", "industry": "QSR", "history_from": HARD_HITTER_FROM},

    # --- Filling stations (added 2026-12-01) ---
    {"brand_name": "Engen", "slug": "engen-petroleum", "industry": "Filling Station", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Shell", "slug": "shell-south-africa", "industry": "Filling Station", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Sasol", "slug": "sasol", "industry": "Filling Station", "history_from": HARD_HITTER_FROM},
    {"brand_name": "BP", "slug": "bp-southern-africa", "industry": "Filling Station", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Astron Energy", "slug": "astron-energy", "industry": "Filling Station", "history_from": HARD_HITTER_FROM},
    {"brand_name": "TotalEnergies", "slug": "total-energies", "industry": "Filling Station", "history_from": HARD_HITTER_FROM},

    # --- Fibre / ISP and telecoms gaps (added 2026-12-01; weekly only, no history backfill) ---
    {"brand_name": "Afrihost", "slug": "afri-host-com", "industry": "ISP"},
    {"brand_name": "Openserve", "slug": "open-serve", "industry": "ISP"},
    {"brand_name": "Vumatel", "slug": "vumatel", "industry": "ISP"},
    {"brand_name": "MetroFibre", "slug": "metrofibre-networx", "industry": "ISP"},
    {"brand_name": "Vox", "slug": "vox-telecom", "industry": "ISP"},
    {"brand_name": "Frogfoot", "slug": "frogfoot-fibre", "industry": "ISP"},
    {"brand_name": "Herotel", "slug": "herotel", "industry": "ISP"},
    {"brand_name": "Cool Ideas", "slug": "cool-ideas-service-provider", "industry": "ISP"},
    {"brand_name": "Blu Label Connect", "slug": "blu-label-connect", "industry": "Telecoms"},
    # --- Banking gaps (added 2026-12-01; weekly only) ---
    {"brand_name": "Investec", "slug": "investec", "industry": "Banking"},
    {"brand_name": "Bank Zero", "slug": "bank-zero-mutual-bank", "industry": "Banking"},
    # --- QSR gaps, second pass (added 2026-12-01; weekly only) ---
    {"brand_name": "Fishaways", "slug": "fishaways", "industry": "QSR"},
    {"brand_name": "Pizza Hut", "slug": "pizza-hut-sa", "industry": "QSR"},
    {"brand_name": "Galito's", "slug": "galitos", "industry": "QSR"},
    # --- Added 2026-12-01 (Kev): big fibre ISPs with 60 days of history; MultiChoice is a target client ---
    {"brand_name": "Webafrica", "slug": "webafrica", "industry": "ISP", "history_days": 60},
    {"brand_name": "Mweb", "slug": "mweb", "industry": "ISP", "history_days": 60},
    {"brand_name": "MultiChoice", "slug": "dstv-multichoice", "industry": "Pay TV & Streaming", "history_from": HARD_HITTER_FROM},
    # --- Pay TV & Streaming (added 2026-12-18, Kev: "We only have MultiChoice"). Slugs checked on hellopeter.com that day.
    # Prime Video and Viu get few reviews (8 and 3 in 2026), so they read back a year to reach 10 reviews.
    # Left out: Showmax (no review since 26 Jun 2026), Apple TV+ (4 reviews ever), eVOD (16, none recent), and SABC+:
    # HelloPeter's "sabc" page is about the broadcaster's programming, not the SABC+ app.
    {"brand_name": "Netflix", "slug": "netflix", "industry": "Pay TV & Streaming", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Disney+", "slug": "disney-plus", "industry": "Pay TV & Streaming", "history_from": HARD_HITTER_FROM},
    {"brand_name": "OpenView", "slug": "openview-hd", "industry": "Pay TV & Streaming", "history_from": HARD_HITTER_FROM},
    {"brand_name": "Prime Video", "slug": "prime-video", "industry": "Pay TV & Streaming", "history_days": 365},
    {"brand_name": "Viu", "slug": "viu-south-africa", "industry": "Pay TV & Streaming", "history_days": 365},
    # --- Insurance (added 2026-11-21) ---
    {"brand_name": "Naked Insurance", "slug": "naked-insurance", "industry": "Insurance"},
    {"brand_name": "Pineapple", "slug": "pineapple-insurance", "industry": "Insurance"},
    {"brand_name": "Budget Insurance", "slug": "budget-insurance", "industry": "Insurance"},
    {"brand_name": "Hollard", "slug": "hollard-insurance", "industry": "Insurance"},
    {"brand_name": "1st for Women", "slug": "first-for-women-insurance", "industry": "Insurance"},

    # --- Every brand showing in every sector (Kev, 2026-12-17): brands that had no HelloPeter collection.
    # Slugs checked on hellopeter.com the same day. 60 days of history once, then weekly. ---
    # Supermarkets and mass retail
    {"brand_name": "SPAR", "slug": "spar", "industry": "Traditional Supermarkets & Grocery Retail", "history_days": 60},
    {"brand_name": "Food Lover's", "slug": "food-lovers-market", "industry": "Traditional Supermarkets & Grocery Retail", "history_days": 60},
    {"brand_name": "Boxer", "slug": "boxer-superstores", "industry": "Discount, General & Mass Retail", "history_days": 60},
    {"brand_name": "Game", "slug": "game", "industry": "Discount, General & Mass Retail", "history_days": 60},
    {"brand_name": "Makro", "slug": "makro", "industry": "Discount, General & Mass Retail", "history_days": 60},
    # Fashion
    {"brand_name": "PEP", "slug": "pep", "industry": "Fashion, Apparel & Footwear", "history_days": 60},
    {"brand_name": "Ackermans", "slug": "ackermans", "industry": "Fashion, Apparel & Footwear", "history_days": 60},
    {"brand_name": "Truworths", "slug": "truworths", "industry": "Fashion, Apparel & Footwear", "history_days": 60},
    {"brand_name": "Totalsports", "slug": "totalsports", "industry": "Fashion, Apparel & Footwear", "history_days": 60},
    {"brand_name": "Sportscene", "slug": "sportscene", "industry": "Fashion, Apparel & Footwear", "history_days": 60},
    {"brand_name": "Markham", "slug": "markham", "industry": "Fashion, Apparel & Footwear", "history_days": 60},
    # Pharmacy and healthcare
    {"brand_name": "Clicks", "slug": "clicks", "industry": "Pharmacy", "history_days": 60},
    {"brand_name": "Dis-Chem", "slug": "dis-chem", "industry": "Pharmacy", "history_days": 60},
    {"brand_name": "Netcare", "slug": "netcare", "industry": "Healthcare", "history_days": 60},
    {"brand_name": "Mediclinic", "slug": "medi-clinic", "industry": "Healthcare", "history_days": 60},
    {"brand_name": "Life Healthcare", "slug": "life-healthcare", "industry": "Healthcare", "history_days": 60},
    {"brand_name": "Discovery", "slug": "discovery-health", "industry": "Health Cover", "history_days": 60},
    # Hardware
    {"brand_name": "Builders Warehouse", "slug": "builders-warehouse", "industry": "Hardware, DIY & Home Improvement", "history_days": 60},
    {"brand_name": "Cashbuild", "slug": "cashbuild", "industry": "Hardware, DIY & Home Improvement", "history_days": 60},
    {"brand_name": "CTM", "slug": "ctm-south-africa", "industry": "Hardware, DIY & Home Improvement", "history_days": 60},
    # Logistics
    {"brand_name": "The Courier Guy", "slug": "the-courier-guy", "industry": "Logistics", "history_days": 60},
    {"brand_name": "Aramex", "slug": "aramex-south-africa", "industry": "Logistics", "history_days": 60},
    {"brand_name": "DHL", "slug": "dhl-international", "industry": "Logistics", "history_days": 60},
    {"brand_name": "FedEx", "slug": "fedex-express", "industry": "Logistics", "history_days": 60},
    {"brand_name": "Fastway Couriers", "slug": "fastway-couriers-south-africa", "industry": "Logistics", "history_days": 60},
    {"brand_name": "PostNet", "slug": "postnet-sa", "industry": "Logistics", "history_days": 60},
    # Motoring
    {"brand_name": "Midas", "slug": "midas", "industry": "Automotive", "history_days": 60},
    {"brand_name": "AutoZone", "slug": "autozone", "industry": "Automotive", "history_days": 60},
    {"brand_name": "Supa Quick", "slug": "supa-quick", "industry": "Automotive Repair", "history_days": 60},
    {"brand_name": "Tiger Wheel & Tyre", "slug": "tiger-wheel-and-tyre", "industry": "Automotive Repair", "history_days": 60},
    {"brand_name": "Hi-Q", "slug": "hi-q", "industry": "Automotive Repair", "history_days": 60},
    {"brand_name": "Car Service City", "slug": "car-service-city", "industry": "Automotive Repair", "history_days": 60},
    {"brand_name": "Bosch Car Service", "slug": "bosch-service", "industry": "Automotive Repair", "history_days": 60},
    # Financial services and insurance
    {"brand_name": "Sanlam", "slug": "sanlam", "industry": "Financial Services", "history_days": 60},
    {"brand_name": "Old Mutual", "slug": "old-mutual", "industry": "Insurance", "history_days": 60},
    {"brand_name": "Momentum", "slug": "momentum", "industry": "Insurance", "history_days": 60},
    # Fitness and leisure (Netflix moved to the Pay TV & Streaming block, 2026-12-18)
    {"brand_name": "Virgin Active", "slug": "virgin-active-south-africa", "industry": "Fitness", "history_days": 60},
    {"brand_name": "Planet Fitness", "slug": "planet-fitness", "industry": "Fitness", "history_days": 60},
    {"brand_name": "Sun International", "slug": "sun-international", "industry": "Hospitality", "history_days": 60},
]
