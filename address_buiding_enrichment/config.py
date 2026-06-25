from .invalid_keywords import INVALID_KEYWORDS
 
# FIX-3: output_dir is a directory path (not a .xlsx filename)
PATHS = {
    "input":          "/content/input.xlsx",
    "pincode_geo":    "/content/pincode_boundary.geojson",
    "pincode_master": "/content/pincode_master.xlsx",
    "area_master":    "/content/area_master.xlsx",
    "output_dir":     "/content/outputs/",
}
 
MAX_DISTANCE_KM = 5.0
 
ABBREVIATION_MAP = {
     # Building / General
    "biulding": "Building",
    "bldg": "Building",
    "blg": "Building",
    "twr": "Tower",
    "bhwn": "Bhawan",
    "bvn": "Bhavan",

    # Apartments / Rooms
    "apt": "Apartment",
    "apts": "Apartments",
    "appt": "Apartment",
    "appts": "Apartments",
    "bwing": "B Wing",
    "nu": "No",
    "nob": "No B",

    # Societies / Housing
    "socity": "Society",
    "soc": "Society",
    "chs": "Co-Operative Housing Society",
    "c.h.s": "Co-Operative Housing Society",
    "co.op.hsg.soc": "Co-Operative Housing Society",
    "co. housing society": "Co-Operative Housing Society",
    "cghs": "Co-Operative Housing Society",
    "co.op": "Co-Operative",
    "coop": "Co-Operative",
    "co.-op.": "Co-Operative",
    "co.op.": "Co-Operative",
    "co. op. society": "Co-Operative Society",
    "cooprarativ": "Cooperative",
    "hsg": "Housing",
    "residence": "Residency",
    "nivas": "Niwas",
    "op.": "Operative",
    "hsg": "Housing",
    "coop.": "Co-Operative",

    # Complexes / Estates / Colonies
    "cplx": "Complex",
    "cmplx": "Complex",
    "clny": "Colony",
    "coloney": "Colony",
    "twnship": "Township",
    "indl estate": "Industrial Estate",
    "indl est": "Industrial Estate",
    "ind est": "Industrial Estate",
    "indl premises": "Industrial Premises",

    # Commercial / Landmarks
    "buss ctr": "Business Centre",
    "business ctr": "Business Centre",
    "ctr": "Centre",
    "center": "Centre",
    "cheak": "Chowk",
    "harber": "Harbor",
    "hsptl": "Hospital",
    "govt": "Government",
    "govt.": "Government"
}
 
BUILDING_KEYWORDS = [
    'hospital','Business Park','Business Centre','Business Center','Business Estate','Business Estates',
    'Corporate Park','Corporate Centre','Trade Park','Trade Centre','Trade Center','Industrial Park','Industrial Centre',
    'Industrial Center','Industrial Estate','Industrial Estates','Industrial Zone','Commerce Park','Commerce Centre','Market','Bazaar',
    'Commerce Center','Technology Park','Technology Centre','Technology Center','Technology Estate','Technology Estates','Auditorium',
    'Technology Zone','Information Technology Park','IT Park','Tech Zone' ,'Tech Park','Centre Plaza','Center Plaza','Theater',
    'Industrial Premises','Indl Premises','Building', 'Buildings','bilding', 'Appartment', 'Appartments','Apartments','society',
    'Enclave','Apartment','Hight', 'Hights', 'Complex', 'Residency','Residenc', 'society','Hills','township','Bungalow','Villa','temple',
    'Tower','Towers','Avenue','Arcade','Biulding','Green','Orchid','Valley','Enclave','Park','Heritage','Masjid','church','mandir',
    'Terraces','Paradise','MALL','Plaza','ajmera','Ashram','sadan','kunj','orchid','International school','Market'
]
BUILDING_KEYWORDS_SORTED = sorted(BUILDING_KEYWORDS, key=len, reverse=True)
 
BUILDING_KEYWORDS_EXACT = [
    'Business Park','Business Centre','Business Center','Business Estate','Business Estates','hospitals','hospital',
    'Corporate Park','Corporate Centre','Trade Park','Trade Centre','Trade Center','Industrial Park','Industrial Centre',
    'Industrial Center','Industrial Estate','Industrial Estates','Industrial Zone','Commerce Park','Commerce Centre',
    'Commerce Center','Technology Park','Technology Centre','Technology Center','Technology Estate','Technology Estates',
    'Technology Zone','Information Technology Park','IT Park','Tech Zone' ,'Tech Park','Centre Plaza','Center Plaza',
    'Hsptl','Ctr','Indl Estate','Industrial Estate','Indl Est','Ind Est','Indl Premises','Buss Ctr','Business Ctr',
    'Building', 'Buildings', 'Apt', 'Apts', 'Appt', 'Appts', 'Appartment', 'Appartments','Apartments','bilding','Palace',
    'Apartment','Hight', 'Hights', 'Complex', 'Residency', 'society', 'Bldg', 'CHS', 'cplx', 'bhawan','bhavan','Green',
    'Panchs','Co-Operative Society','Tower','Towers','Pan chs','Co-Op Society','Co-Operative Housing Society','Orchid',
    'Housing Society','Cooperative Housing Society','Housing Complex','Operative Housing Society','Hsg Society','Nivas',
    'Co.op Society','Shopping Complex','Housing Society','Commercial Complex','Co-operative Housing Society','Arcade','Bazaar',
    'Heritage','Terraces','Paradise','park','MALL','Plaza','ENCLAVE','Avenue','Masjid','church','mandir','township','bungalow',
    'Villa','temple','Bungalow','ajmera','Ashram','sadan','kunj','orchid','International school','Market'
]
 
LOCATION_PREFIX_PATTERNS =[
    r'near\s+buss\s*stand',
    r'near\s+bus\s*stand',
    r'behind\s+buss\s*stand',
    r'behind\s+bus\s*stand',
    r'oppo(?:site)?\s+\w+\s+site',
    r'oppo(?:site)?\s+site',
    r'oppo\s*site',
    r'oppo\s*sit',
    r'oppo\s*ste',
    r'oppo\s*ottil',
    r'oppo',
    r'opposite\s*site',
    r'opposite',
    r'Bus\s*Stop|BusStop|Buss\s*Stop|Bus\s*Stp',
    r'Bustop\s*',
    r'buss\s*stand',
    r'bus\s*stand',
    r'bus[-\s]*stand',
    r'busstand',
    r'private\s*busstand',
    r'old\s*bus\s*stand',
    r'new\s*bus\s*stand',
    r'rtc\s*busstand',
    # r'op+[^a-zA-Z]*s*i*t*e*',
    # r'op+o*s*i*t*e*',
    r'bustand',
    r'near',
    r'behind',
    r'front of',
    r'beside',
    r'at',
    r'next to',
    r'in front of',
    r'close to',
    r'nr',
    r'Near',
    r'Near\s*',
    r'near\s*',
    r'Near\s*by',
    r'Near\s*to',
    r'Near\s+to',
    r'Near\s+by',
    r'\s*(\w+\s+)*near(\s+\w+)*',
    r'on',
    r'over',
    r'above',
    r'below',
    r'below',
    r'infront of',
    r'after',
    r'in\s*front\s*of',
    r'in\s*fornt\s*of',
    r'behind of',
    r'back\s*side',
    r'backside',
    r'front\s+part\s+of',
    r'front\s+block',
    r'front\s+side',
    r'in\s+front',
    r'site',
    r'Shop\s+At\s+Below',
    r'Shop\s*',
    r'Shop\s*No\.?|ShopNo\.?|Shop\s*N[o0]o?',
    r'Sh?op+in?g?',
    r'Shopping\s*',
    r'st\s+floor',
    r'(?:st|nd|rd|th)\.?\s*(?:flr|floor)', #  floor
    r'\s*Fl?o?r?\s*Floor?\s*(?:Groun?d|Firs?t|Secon?d|Thir?d|Four?th|Fif?th|Six?th|Seven?th|Eighth?|Ninth?|Tenth?|1st|2nd|3rd|4th|5th|6th|7th|8th|9th|10th)',
    r'(?:\d{1,2}(?:st|nd|rd|th))\s+(?:building|bldg)',
    r'(?:east|west|north|south)',
    r'[A-Z]\s*Wing',   # wing
    r'(?:Block|Wing)\s*[A-Z]',  # Matches "Wing C", "Block A"
    r'([A-Z]\s*?:Block|Wing)',
    r'([A-Z]\s*?Block|Wing)',
    r'([A-Z]\s*?-Block|Wing)',
    r'[A-Z]\s*-\s*Wing',
    r'wing',
    r'Floor',
    r'[A-Z]\s*-',
    r'-\s*[A-Z]',
    r'[A-Z]-\w+',
    r'\w+\s+floor',
    r'[A-Z]{1,}\s+wing',
    r"^(the|th)\s*", # new
    r'by\s*',
    r'by',
    ]
 
STREET_PRIORITY = {
    "chowk": 1, "circle": 1, "square": 1, "junction": 1,
    "road": 2, "street": 2, "marg": 2, "rd": 2,
    "cross": 2, "main": 2, "link": 2, "bypass": 2,
    "lane": 3, "extension": 3, "ext": 3,
    "gali": 4, "colony": 4, "naka": 4, "path": 4,
    "nagar": 4, "vihar": 4, "peth": 4, "bazaar": 4, "market": 4,
    "rasta": 5, "char rasta": 5, "salai": 5,
}
 
LANDMARK_STOP_KEYWORDS = [
    'complex', 'bank', 'hall', 'wedding hall', 'marriage hall',"Green","orchid","appartment","House","Chowki","Palace",
    'market', 'bazaar', 'bazar', 'mall', 'plaza', 'tower',"Company",
    'building', 'apartment', 'society', 'office', 'hospital',
    'school', 'college', 'temple', 'mosque', 'church', 'bridge',
    "society","complex","tower","heights","plaza","arcade",
        "residency","apartment","enclave","villa","building","temple","mandir","masjid","mosque","church","gurudwara", "petrol pump","gas station","bus stop","railway station",
        "metro station","water tank","electric substation","depot","bank","atm","store","mart","shop","showroom","Center","Service","Bar","Choki","Station","care",
        "restaurant","hotel","medical store","pharmacy", "park","garden","lake","river","ground","playground","cafe","Cinema","Show Room","Bhavan","collage","University",
]
LANDMARK_T1_TRIGGERS = [
    r'opposite', r'behind', r'beside',
    r'next to', r'next', r'above',
    r'below', r'facing'r'adjacent to'
]
LANDMARK_T2_ENTITIES = [
    r'bus stand', r'bus stop', r'railway station',
    r'metro station', r'airport', r'bridge', r'flyover'
]
LANDMARK_T3_ENTITIES = [
    r'temple', r'mandir', r'mosque', r'church', r'gurudwara'
]
LANDMARK_T4_ENTITIES = ['hospital', 'school', 'college', 'bank', 'market', 'mall', 'cinema']
LANDMARK_T5_TRIGGERS = ['\bnear\b', '\bclose to\b', '\bin front of\b']
 
INVALID_FIRST_WORDS = {"new", "old", "the", "my", "and","of", "into", "for","in"}
 
TYPE_FLAG_2_CATEGORIES = {
    "Market", "Cinema Halls", "Schools", "Educational Institutes",
    "Sports", "Religious Places", "Malls", "Parks","hotels",
}
TYPE_FLAG_1_CATEGORIES = {
    "Residential Buildings", "Hospitals", "Business Centres",
    "Shopping Centres", "Hostels", "Halls", "Auditorium", "Ashrams",
}
 
BUILDING_CONTAINER_KEYWORDS = [
    "building","buildings","tower","towers","complex","apartment","apartments",
    "appartment","flat","flats","apt","apts","residency","residence","society",
    "chs","chsl","heights","height","enclave","niwas","nivas","sadan","bhavan",
    "bhawan","mahal","dham","kutir","arcade","avenue","paradise","icon","court",
    "sky","horizon","woods","valley","summit","crest","prime","plaza","phase",
    "layout","extension","township","row house","bungalow","penthouse","villa",
    "villas","hills","meadows","greens","kunj","vihar","puram","housing",
    "nagar","colony","wing","co-operative housing society","co-operative society",
]
 
RESIDENTIAL_KEYWORDS = [
    "Niwas","Residenc","Nivas","Building","Buildings","Complex","Residency",
    "Apartment","Appartment","Tower","Towers","Home","Homes","House","Houses",
    "Society","Housing","Height","Heights","Arcade","Avenue","Paradise","CHS",
    "Enclave","Nagar","Colony","Extension","Layout","Block","Phase","Sector",
    "Lane","Puram","Vihar","Kunj","Vistar","Meadows","Greens","Apartments",
    "Villa","Villas","Row House","Bungalow","Penthouse","Icon","Court","Sadan",
    "Nilayam","Mahal","Township","Co-operative Housing Society","CHSL",
    "Sky","Horizon","Woods","Valley","Summit","Crest","Prime","plaza","apt",
    "Bhavan","Bhawan","Residence","Hills","Flats","flat","Apts","Heritage","Orchid",
]
 
CATEGORY_CHECKS = [
    ("Business Centres",       ["Business Centre","Business Center","Corporate Park","IT Park","Tech Park","Commercial Complex","Commercial Tower","Office Tower","Business Hub","Trade Center","Trade Tower","Business Plaza","Corporate House","Corporate","Business","Office","Commercial","Industrial Estate","Trade Centre","Technology Park","Industrial Park", "Technology","Industrial"]),
    ("Parks",                  ["Park","Public Park","Eco Park","Theme Park","Playground","Kids Park","Nature Park","Garden","Gardens"]),
    ("Malls",                  ["Mall","Shopping Mall","City Centre","Centre Mall","Mega Mall","Commercial Mall","Lifestyle Mall","Malls"]),
    ("Market",                 ["Market","Bazar","Bazaar","Wholesale Market","Retail Market","Market Yard","Supermarket","Supermarkets"]),
    ("Shopping Centres",       ["Shopping Center","Shopping Centre","Shopping Complex","Retail Center","Commercial Center","Market Complex","Shopping Arcade","shop","shopping","shops"]),
    ("Hotels",                 ["Hotel","Resort","Inn","Lodge","Guest House","Motel","Suites","Retreat","Hotels","Fabhotel","Resorts"]),
    ("Hospitals",              ["Hospital","Clinical","Nursing Home","Health Center","Super Speciality Hospital","Multispeciality Hospital","Dispensary","Diagnostic Center","Healthcare Institute","Clinic","Medical Center"]),
    ("Religious Places",       ["temple","tample","masjid","mosque","church","gurudwara","mandir"]),
    ("Schools",                ["School","High School","Primary School","Secondary School","Public School","International School","Academy","Convent School","Scool","Scools","Schol","Highschool","Secondry School","Primery School"]),
    ("Educational Institutes", ["College","University","Institute","Polytechnic","Training Center","Coaching Center","Coaching Institute","Campus","Educational Trust","Medical College","Engineering College","Management Institute","Degree College"]),
    ("Cinema Halls",           ["Cinema","Cinema Hall","Multiplex","Theatre","Theater","Movie Theatre","Cineplex","PVR","INOX"]),
    ("Halls",                  ["Community Hall","Banquet Hall","Marriage Hall","Function Hall","Sabhagrah","Town Hall","Kalyana Mandapam"]),
    ("Sports",                 ["Stadium","Sports Complex","Sports Ground","Arena","Cricket Ground","Indoor Stadium","Sports Club","Gymnasium","Sports"]),
    ("Hostels",                ["Hostels","Hostel"]),
    ("Auditorium",             ["Auditorium"]),
    ("Ashrams",                ["Ashram"]),
]
 
INVALID_EXCEPTIONS_PATTERN = (
    'medical\s+college|engineering\s+college|world\s+trade\s+centre'
    '|business\s+centre|city\s+centre|civic\s+centre|trade\s+centre'
    '|science\s+centre|health\s+centre|community\s+centre'
    '|convention\s+centre|cultural\s+centre|shopping\s+centre'
)
