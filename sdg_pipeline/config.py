"""
SDG Definitions, Keywords, Descriptions, and CSR Mappings.

Contains comprehensive data for all 17 UN Sustainable Development Goals including:
- Official names and descriptions
- Keyword lists for keyword-based matching
- Detailed anchor texts for embedding similarity
- CSR company type mappings and recommended actions
"""

# ── All 17 SDG Definitions ──────────────────────────────────────────────────

SDG_DEFINITIONS = {
    1: {
        "name": "No Poverty",
        "description": "End poverty in all its forms everywhere",
        "anchor_texts": [
            "People living in extreme poverty without basic income or livelihood",
            "Lack of access to government welfare schemes and social protection",
            "Economic hardship and inability to afford basic needs",
            "BPL families not receiving benefits or financial assistance",
            "Unemployment and lack of livelihood opportunities in rural areas",
            "People unable to afford food, shelter, or basic necessities",
        ],
        "keywords": [
            "poverty", "poor", "bpl", "below poverty", "income", "livelihood",
            "welfare", "financial", "economic", "destitute", "unemploy",
            "jobless", "wage", "subsidy", "pension", "ration card",
            "government scheme", "social protection", "benefit",
        ],
    },
    2: {
        "name": "Zero Hunger",
        "description": "End hunger, achieve food security and improved nutrition",
        "anchor_texts": [
            "Food scarcity and hunger in the community",
            "Malnutrition and lack of nutritious food for children and women",
            "Agricultural problems leading to food insecurity",
            "Lack of ration distribution or public distribution system",
            "Crop failure and farming issues causing food shortage",
        ],
        "keywords": [
            "hunger", "food", "nutrition", "malnutrition", "starving",
            "ration", "crop", "farming", "agriculture", "harvest",
            "grain", "meal", "anganwadi food", "midday meal", "pds",
            "food security", "famine", "drought", "fertilizer", "urea",
            "krishi", "kisan", "shetkari", "seed", "pesticide",
            "crop loss", "manure", "irrigation",
        ],
    },
    3: {
        "name": "Good Health and Well-being",
        "description": "Ensure healthy lives and promote well-being for all at all ages",
        "anchor_texts": [
            "No hospital, health center, or medical facility available in the area",
            "Lack of ambulance service for medical emergencies",
            "Shortage of doctors, nurses, or medical staff",
            "No medical equipment like CT scan, MRI, nebulizer, or BP machines",
            "People have to travel long distances for medical treatment",
            "Drug addiction and substance abuse problems in the community",
            "Maternal health issues and lack of childbirth facilities",
            "No medicines or medical supplies available locally",
            "Mental health issues and lack of awareness",
            "Vacant medical officer or nurse positions in village hospitals",
        ],
        "keywords": [
            "health", "hospital", "medical", "doctor", "nurse", "ambulance",
            "medicine", "disease", "treatment", "clinic", "phc",
            "primary health", "ct scan", "mri", "nebuliser", "nebulizer",
            "bp", "sugar", "blood", "diagnosis", "patient", "emergency",
            "childbirth", "delivery", "maternal", "vaccination", "drug",
            "addiction", "substance", "sonography", "checking machine",
            "health center", "health centre", "well-being", "wellbeing",
        ],
    },
    4: {
        "name": "Quality Education",
        "description": "Ensure inclusive and equitable quality education and promote lifelong learning",
        "anchor_texts": [
            "No school available or school only up to certain grade",
            "Lack of teachers or school staff for proper education",
            "No library or educational resources in the village",
            "Children unable to access higher education",
            "Poor quality of education and lack of educational infrastructure",
            "Need for skill training and vocational education",
            "No computer or digital education facilities",
        ],
        "keywords": [
            "school", "education", "teacher", "student", "library",
            "learning", "class", "grade", "college", "training",
            "skill", "vocational", "literacy", "tuition", "scholarship",
            "digital education", "computer", "classroom", "staff",
            "redevelopment of school", "school building", "books",
            "no library", "library facility",
        ],
    },
    5: {
        "name": "Gender Equality",
        "description": "Achieve gender equality and empower all women and girls",
        "anchor_texts": [
            "Women lacking economic opportunities and skill training",
            "Gender discrimination and inequality in the community",
            "Women and girls not having access to education or healthcare",
            "Need for women empowerment programs like tailoring and beauty training",
            "Safety concerns for women and girls",
            "Lack of facilities specifically for women's needs",
        ],
        "keywords": [
            "women", "woman", "girl", "female", "gender", "empowerment",
            "tailoring", "beauty parlour", "beauty parlor", "self-help",
            "shg", "mahila", "domestic violence", "dowry", "maternal",
            "pregnancy", "menstrual", "sanitary",
        ],
    },
    6: {
        "name": "Clean Water and Sanitation",
        "description": "Ensure availability and sustainable management of water and sanitation for all",
        "anchor_texts": [
            "No clean drinking water available in the village",
            "Water tanker comes infrequently or water supply is irregular",
            "No proper drainage or sewage system causing water stagnation",
            "Lack of toilets and washrooms in the community",
            "Water contamination and waterborne disease issues",
            "Need for borewell, hand pump, or water tank",
            "Jal Jeevan Mission and water supply scheme issues",
            "No proper garbage disposal causing sanitation problems",
        ],
        "keywords": [
            "water", "drinking water", "sanitation", "toilet", "washroom",
            "drainage", "sewage", "borewell", "handpump", "hand pump",
            "water tank", "tanker", "jal", "nal", "pipeline",
            "water supply", "stagnation", "mosquito", "garbage",
            "waste", "disposal", "hygiene", "latrine", "clean water",
            "jal jeevan", "water project", "water scheme", "public toilet",
        ],
    },
    7: {
        "name": "Affordable and Clean Energy",
        "description": "Ensure access to affordable, reliable, sustainable and modern energy for all",
        "anchor_texts": [
            "No electricity or frequent power cuts in the village",
            "Lack of reliable energy supply especially during monsoon",
            "Need for solar energy or alternative power sources",
            "No street lights or public lighting infrastructure",
        ],
        "keywords": [
            "electricity", "power", "energy", "solar", "light",
            "street light", "electric", "voltage", "transformer",
            "power cut", "blackout", "inverter", "generator",
            "inductors", "digital board",
        ],
    },
    8: {
        "name": "Decent Work and Economic Growth",
        "description": "Promote sustained, inclusive and sustainable economic growth, full and productive employment",
        "anchor_texts": [
            "No employment opportunities in the village causing youth migration",
            "Need for small industries and local business development",
            "Unemployment and lack of skill-based work opportunities",
            "Need for entrepreneurship and self-employment programs",
            "Agricultural work declining due to lack of opportunities",
        ],
        "keywords": [
            "employment", "unemployment", "job", "work", "industry",
            "business", "entrepreneurship", "livelihood", "migration",
            "income", "labour", "labor", "wage", "factory",
            "self-employment", "startup", "economic growth", "skill training",
            "small industries", "work units",
        ],
    },
    9: {
        "name": "Industry, Innovation and Infrastructure",
        "description": "Build resilient infrastructure, promote inclusive and sustainable industrialization",
        "anchor_texts": [
            "Poor road conditions and lack of transportation infrastructure",
            "No public transport or bus service to connect villages",
            "Need for better infrastructure like bridges, roads, buildings",
            "Lack of modern farming equipment and agricultural machinery",
            "No internet or communication infrastructure",
            "Need for construction of public facilities",
        ],
        "keywords": [
            "road", "transport", "bus", "infrastructure", "bridge",
            "construction", "building", "machine", "technology",
            "internet", "connectivity", "telecommunication",
            "farming machine", "equipment", "industrial",
            "public transport", "unpaved", "path",
            "bus stop", "bus stand", "bus service", "bus route",
            "st bus", "msrtc", "bus connectivity",
        ],
    },
    10: {
        "name": "Reduced Inequalities",
        "description": "Reduce inequality within and among countries",
        "anchor_texts": [
            "Marginalized communities not receiving equal benefits",
            "Discrimination based on caste, class, or economic status",
            "BPL people not aware of or benefiting from government schemes",
            "Unequal access to services and resources",
            "Tribal and rural populations left behind in development",
        ],
        "keywords": [
            "inequality", "discrimination", "marginalized", "tribal",
            "caste", "backward", "minority", "unequal", "disparity",
            "exclusion", "disadvantaged", "awareness", "scheme benefit",
            "government scheme",
        ],
    },
    11: {
        "name": "Sustainable Cities and Communities",
        "description": "Make cities and human settlements inclusive, safe, resilient and sustainable",
        "anchor_texts": [
            "Poor village infrastructure and settlement conditions",
            "No cremation ground or community spaces",
            "Lack of public amenities like gardens and parks",
            "Unsafe living conditions and encroachment issues",
            "Need for better urban and rural planning",
            "Need for compound walls, boundary fences for safety",
        ],
        "keywords": [
            "cremation", "community", "settlement", "village",
            "garden", "park", "public space", "boundary", "fence",
            "wall", "compound", "encroachment", "safe", "resilient",
            "housing", "shelter", "urban", "municipal", "ward",
            "gram panchayat", "anganwadi", "gym", "gymnasium",
            "yoga", "exercise", "temple", "shed", "community hall",
            "recreation", "playground", "sports",
        ],
    },
    12: {
        "name": "Responsible Consumption and Production",
        "description": "Ensure sustainable consumption and production patterns",
        "anchor_texts": [
            "Improper waste management and garbage disposal",
            "No recycling or waste collection facilities",
            "Environmental pollution from improper disposal",
            "Need for sustainable agricultural practices",
        ],
        "keywords": [
            "waste", "garbage", "recycling", "pollution", "disposal",
            "sustainable", "consumption", "production", "plastic",
            "environment", "recycle", "compost",
            "forced sale", "bundled", "black market", "hoarding",
            "shortage", "supply chain",
        ],
    },
    13: {
        "name": "Climate Action",
        "description": "Take urgent action to combat climate change and its impacts",
        "anchor_texts": [
            "Climate change impacts on agriculture and livelihoods",
            "Extreme weather events causing damage to communities",
            "Drought and flooding affecting villages",
            "Need for climate-resilient infrastructure",
        ],
        "keywords": [
            "climate", "weather", "flood", "drought", "monsoon",
            "disaster", "cyclone", "deforestation", "carbon",
            "greenhouse", "warming", "resilient",
        ],
    },
    14: {
        "name": "Life Below Water",
        "description": "Conserve and sustainably use the oceans, seas and marine resources",
        "anchor_texts": [
            "Marine and coastal resource management issues",
            "Water body pollution affecting aquatic life",
            "Fisheries and fishing community challenges",
        ],
        "keywords": [
            "ocean", "sea", "marine", "fish", "aquatic", "coastal",
            "river pollution", "water body", "fishery",
        ],
    },
    15: {
        "name": "Life on Land",
        "description": "Protect, restore and promote sustainable use of terrestrial ecosystems",
        "anchor_texts": [
            "Pest and animal attacks destroying crops",
            "Deforestation and loss of natural habitats",
            "Need for crop and animal protection measures",
            "Wildlife and biodiversity conservation issues",
        ],
        "keywords": [
            "pest", "animal", "forest", "deforestation", "wildlife",
            "biodiversity", "ecosystem", "crop protection", "crop waste",
            "animal protection", "land degradation", "soil",
        ],
    },
    16: {
        "name": "Peace, Justice and Strong Institutions",
        "description": "Promote peaceful and inclusive societies for sustainable development",
        "anchor_texts": [
            "Local authorities and police not taking action on issues",
            "Gram Panchayat not providing information or services",
            "Corruption and lack of transparency in governance",
            "Need for better law enforcement and community safety",
            "Government schemes not reaching beneficiaries due to institutional gaps",
        ],
        "keywords": [
            "police", "law", "justice", "corruption", "governance",
            "authority", "government", "panchayat", "administration",
            "transparency", "accountability", "crime", "safety",
            "institution", "regulation", "information",
            "cctv", "surveillance", "security", "theft", "protection",
        ],
    },
    17: {
        "name": "Partnerships for the Goals",
        "description": "Strengthen the means of implementation and revitalize global partnerships",
        "anchor_texts": [
            "Need for collaboration between communities, government, and organizations",
            "Partnerships required to address complex development challenges",
            "Multi-stakeholder engagement for sustainable development",
        ],
        "keywords": [
            "partnership", "collaboration", "cooperation", "stakeholder",
            "ngo", "organization", "development", "international",
            "funding", "capacity building",
        ],
    },
}


# ── CSR Mapping ──────────────────────────────────────────────────────────────
# Maps each SDG to types of companies/orgs that can address it via CSR

CSR_MAPPING = {
    1: {
        "company_types": [
            "Microfinance Institutions",
            "Banking & Financial Services (SBI, HDFC)",
            "FMCG Companies (HUL, ITC)",
            "Government Welfare Departments",
            "Poverty Alleviation NGOs",
        ],
        "recommended_actions": [
            "Microfinance and credit access programs",
            "Livelihood training and income generation",
            "Social security and insurance schemes",
            "Community-based poverty reduction programs",
        ],
    },
    2: {
        "company_types": [
            "FMCG & Food Companies (Nestle, Amul, ITC)",
            "Agricultural Companies (UPL, PI Industries)",
            "Food Distribution NGOs (Akshaya Patra)",
            "Fertilizer Companies (Coromandel, IFFCO)",
        ],
        "recommended_actions": [
            "Community nutrition programs",
            "Agricultural productivity improvement",
            "Mid-day meal and food distribution",
            "Farm-to-fork supply chain development",
        ],
    },
    3: {
        "company_types": [
            "Pharmaceutical Companies (Sun Pharma, Cipla, Dr. Reddy's)",
            "Hospital Chains (Apollo, Fortis, Narayana Health)",
            "Health-tech Startups (Practo, PharmEasy)",
            "Medical Equipment Companies (Siemens Healthineers)",
            "Health NGOs (WHO partners, Public Health Foundation)",
        ],
        "recommended_actions": [
            "Mobile health clinics and telemedicine",
            "Medical equipment donation to rural hospitals",
            "Ambulance service sponsorship",
            "Health camps and awareness programs",
            "Training of community health workers",
        ],
    },
    4: {
        "company_types": [
            "EdTech Companies (BYJU'S, Unacademy, Vedantu)",
            "IT Companies (TCS, Infosys, Wipro)",
            "Publishing Houses (Pearson, McGraw Hill)",
            "Education NGOs (Pratham, Teach For India)",
            "Corporate Foundations (Azim Premji, Infosys Foundation)",
        ],
        "recommended_actions": [
            "Digital classrooms and computer labs",
            "Teacher training programs",
            "Scholarship and mentorship programs",
            "Library setup and learning resource centers",
            "Skill development and vocational training",
        ],
    },
    5: {
        "company_types": [
            "Women-focused NGOs (Self Employed Women's Association)",
            "Microfinance for Women (Grameen Bank model)",
            "Beauty & Personal Care Companies (L'Oreal, Dabur)",
            "Textile Companies (Raymond, Arvind)",
            "Self-Help Group Federations",
        ],
        "recommended_actions": [
            "Women entrepreneurship and skill training",
            "Self-help group formation and support",
            "Tailoring and beauty training programs",
            "Women safety and awareness initiatives",
            "Financial literacy for women",
        ],
    },
    6: {
        "company_types": [
            "Water Infrastructure Companies (VA Tech Wabag, Ion Exchange)",
            "Water NGOs (WaterAid, Sulabh International)",
            "Sanitation Companies (Harpic-Reckitt, Tata Trusts)",
            "FMCG Companies with Water CSR (HUL, Coca-Cola Foundation)",
            "Construction Companies (L&T, Shapoorji Pallonji)",
        ],
        "recommended_actions": [
            "Borewell and handpump installation",
            "Water purification and filtration systems",
            "Toilet and sanitation facility construction",
            "Drainage system development",
            "Community water management programs",
        ],
    },
    7: {
        "company_types": [
            "Renewable Energy Companies (Tata Power Solar, Adani Green)",
            "Power Distribution Companies (State DISCOMs)",
            "Solar Equipment Manufacturers",
            "Energy NGOs (SELCO Foundation)",
        ],
        "recommended_actions": [
            "Solar street lighting installation",
            "Rural electrification programs",
            "Solar home lighting systems",
            "Community micro-grid development",
        ],
    },
    8: {
        "company_types": [
            "IT & Tech Companies (TCS, Infosys, Wipro)",
            "Manufacturing Companies (Mahindra, Tata Motors)",
            "MSME Development Organizations (SIDBI)",
            "Skill Development NGOs (NASSCOM Foundation)",
            "Rural Livelihood Missions (NRLM partners)",
        ],
        "recommended_actions": [
            "Skill training and placement programs",
            "Small and medium enterprise support",
            "Rural entrepreneurship incubation",
            "Digital skills and employment programs",
            "Artisan and craftsperson support",
        ],
    },
    9: {
        "company_types": [
            "Construction & Infrastructure Companies (L&T, Shapoorji Pallonji)",
            "Transport Companies (Ashok Leyland, Tata Motors)",
            "Telecom Companies (Jio, Airtel, Vi)",
            "Agricultural Equipment Companies (Mahindra Tractors, TAFE)",
        ],
        "recommended_actions": [
            "Rural road construction and repair",
            "Public transport connectivity improvement",
            "Digital and telecom infrastructure in villages",
            "Farm mechanization support",
            "Community infrastructure development",
        ],
    },
    10: {
        "company_types": [
            "Diversity & Inclusion Focused Companies",
            "Social Enterprises (Grameen, BASIX)",
            "Government Welfare Program Partners",
            "Tribal Development Organizations",
        ],
        "recommended_actions": [
            "Awareness campaigns for government schemes",
            "Inclusive development programs",
            "Tribal and marginalized community support",
            "Equal access to services initiatives",
        ],
    },
    11: {
        "company_types": [
            "Real Estate & Construction Companies (Godrej Properties, L&T)",
            "Urban Planning Firms",
            "Municipal Services Companies",
            "Community Development NGOs",
        ],
        "recommended_actions": [
            "Community space and facility construction",
            "Cremation ground and public amenity development",
            "Village infrastructure improvement",
            "Safety and boundary wall construction",
            "Public garden and recreation development",
        ],
    },
    12: {
        "company_types": [
            "Waste Management Companies (Saahas, Nepra)",
            "FMCG Companies (sustainable packaging)",
            "Recycling Companies",
            "Environmental NGOs",
        ],
        "recommended_actions": [
            "Waste collection and management systems",
            "Recycling infrastructure development",
            "Awareness on sustainable practices",
            "Community composting programs",
        ],
    },
    13: {
        "company_types": [
            "Climate-focused NGOs (TERI, CSE)",
            "Insurance Companies (climate risk)",
            "Renewable Energy Companies",
            "Agricultural Research Organizations",
        ],
        "recommended_actions": [
            "Climate resilience training for communities",
            "Disaster preparedness programs",
            "Climate-smart agriculture practices",
            "Afforestation and green cover programs",
        ],
    },
    14: {
        "company_types": [
            "Fishing Industry Companies",
            "Marine Conservation NGOs",
            "Coastal Development Authorities",
        ],
        "recommended_actions": [
            "Marine conservation programs",
            "Sustainable fishing practices",
            "Coastal community development",
        ],
    },
    15: {
        "company_types": [
            "Agricultural Companies (crop protection)",
            "Pesticide Companies (UPL, Bayer)",
            "Forest Conservation NGOs (WWF India)",
            "Wildlife Protection Organizations",
        ],
        "recommended_actions": [
            "Integrated pest management programs",
            "Crop protection and biodiversity conservation",
            "Afforestation and habitat restoration",
            "Community-based natural resource management",
        ],
    },
    16: {
        "company_types": [
            "Legal Aid Organizations",
            "Governance & Transparency NGOs (Janaagraha)",
            "E-Governance Companies",
            "Community Policing Initiatives",
        ],
        "recommended_actions": [
            "Legal awareness and aid programs",
            "Good governance and transparency initiatives",
            "Community policing and safety programs",
            "Digital governance and citizen services",
            "Scheme awareness and benefit distribution",
        ],
    },
    17: {
        "company_types": [
            "Multi-stakeholder CSR Platforms",
            "Development Finance Institutions",
            "International Development Agencies (UNDP, UNICEF)",
            "Corporate CSR Foundations",
        ],
        "recommended_actions": [
            "Public-private partnership programs",
            "Multi-stakeholder development initiatives",
            "Cross-sector collaboration platforms",
            "Development funding and grant programs",
        ],
    },
}


# ── Severity Keywords ────────────────────────────────────────────────────────

SEVERITY_KEYWORDS = {
    "critical": [
        "emergency", "no ambulance", "life threatening", "death", "fatal",
        "no hospital", "no doctor", "vacant since", "no medicine",
    ],
    "high": [
        "no", "not available", "unavailable", "lack", "absence",
        "vacant", "travel", "kilometre", "kilometer", "km",
        "long distance", "not present", "does not have",
    ],
    "medium": [
        "poor", "insufficient", "limited", "inadequate", "sometimes",
        "irregular", "infrequent", "delay", "pending",
    ],
    "low": [
        "need", "want", "require", "should", "could",
        "improve", "upgrade", "enhance",
    ],
}

# Severity weights for scoring
SEVERITY_WEIGHTS = {
    "critical": 1.0,
    "high": 0.75,
    "medium": 0.5,
    "low": 0.25,
}

# ── Classification Config ────────────────────────────────────────────────────

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
KEYWORD_WEIGHT = 0.3
EMBEDDING_WEIGHT = 0.7
CONFIDENCE_THRESHOLD = 0.30
MAX_SDGS_PER_PROBLEM = 3
