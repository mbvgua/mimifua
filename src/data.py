"""
Structured content for the MimiFua site.

Keeping copy and image references in one module makes the pages easy to edit
without digging through templates. Images are live Unsplash URLs so they can be
swapped for brand photography later.
"""

from __future__ import annotations


def image(photo_id: str, width: int = 1200) -> str:
    return (
        f"https://images.unsplash.com/photo-{photo_id}"
        f"?auto=format&fit=crop&w={width}&q=80"
    )


NAV_LINKS = [
    {"label": "Home", "path": "/"},
    {"label": "About us", "path": "/about-us"},
    {"label": "Services", "path": "/our-services"},
    {"label": "FAQs", "path": "/faqs"},
    {"label": "Contact", "path": "/contact-us"},
]

CONTACT = {
    "phone": "+254 700 123 456",
    "phone_href": "tel:+254700123456",
    "whatsapp": "https://wa.me/254700123456",
    "email": "hello@mimifua.co.ke",
    "address": "14 Riverside Drive, Westlands, Nairobi",
    "hours_week": "Mon – Sat · 7:00am – 8:00pm",
    "hours_sunday": "Sunday · 9:00am – 5:00pm",
    "map_url": (
        "https://www.openstreetmap.org/export/embed.html"
        "?bbox=36.780,-1.290,36.830,-1.250&layer=mapnik&marker=-1.270,36.805"
    ),
}

SOCIALS = [
    {
        "label": "Instagram",
        "href": "https://instagram.com/mimifua",
        "icon": "instagram",
    },
    {
        "label": "Facebook",
        "href": "https://facebook.com/mimifua",
        "icon": "facebook",
    },
    {
        "label": "X",
        "href": "https://x.com/mimifua",
        "icon": "x",
    },
    {
        "label": "LinkedIn",
        "href": "https://linkedin.com/company/mimifua",
        "icon": "linkedin",
    },
]

HERO = {
    "eyebrow": "Laundry, reimagined in Nairobi",
    "heading_top": "World-class laundry,",
    "heading_highlight": "without the laundry day.",
    "body": (
        "MimiFua collects, washes, folds and returns your clothes in 24 hours. "
        "Free pickup within our Nairobi zones. Zero fuss, all freshness."
    ),
    "image": image("1567113463300-102a7eb3cb26", 1100),
    "image_alt": "Hands folding a neat pile of clean laundry",
    "detail_image": image("1517677208171-0bc6725a3e60", 640),
    "detail_alt": "A neat stack of freshly folded towels",
}

TICKER = [
    "Wash & fold",
    "Dry cleaning",
    "Duvets & bedding",
    "Ironing",
    "Sneaker care",
    "Free pickup",
    "24-hour turnaround",
]

SERVICES = [
    {
        "slug": "wash-and-fold",
        "name": "Wash & Fold",
        "icon": "basket",
        "tagline": "Everyday laundry, handled",
        "description": (
            "Your daily essentials sorted by colour, washed in planet-friendly "
            "detergent, dried and folded into a tidy stack."
        ),
        "price": "From KSh 200 / kg",
        "turnaround": "24 hours",
        "includes": [
            "Colour + fabric sorting",
            "Eco-friendly detergent",
            "Folded and bagged",
            "Free pickup over 5kg",
        ],
        "gallery": [
            image("1582735689369-4fe89db7114c", 900),
            image("1610557892470-55d9e80c0bce", 900),
            image("1616627451515-cbc80e5ece35", 900),
        ],
        "gallery_alt": [
            "A laundry basket filled with clean clothes",
            "A washing machine drum in motion",
            "A cosy laundry room with folded clothes",
        ],
    },
    {
        "slug": "dry-cleaning",
        "name": "Dry Cleaning",
        "icon": "hanger",
        "tagline": "Care for the good stuff",
        "description": (
            "Suits, dresses, coats and delicate fabrics cleaned by hand and "
            "finished with a gentle steam press."
        ),
        "price": "From KSh 500",
        "turnaround": "48 hours",
        "includes": [
            "Fabric-safe solvents",
            "Hand-finished pressing",
            "Stain consultation",
            "Protective garment covers",
        ],
        "gallery": [
            image("1445205170230-053b83016050", 900),
            image("1523381210434-271e8be1f52b", 900),
            image("1602293589930-45aad59ba3ab", 900),
        ],
        "gallery_alt": [
            "Clothes hanging on a rail in a boutique",
            "Green shirts on wooden hangers",
            "A pair of jeans on a wooden hanger",
        ],
    },
    {
        "slug": "home-and-bulky",
        "name": "Home & Bulky",
        "icon": "home",
        "tagline": "Big loads, big refresh",
        "description": (
            "Duvets, curtains, blankets and carpets given a deep clean in our "
            "commercial machines, then returned fresh and fluffy."
        ),
        "price": "From KSh 800",
        "turnaround": "48 – 72 hours",
        "includes": [
            "Commercial-size machines",
            "Deep stain treatment",
            "Dust-mite refresh",
            "Pickup for bulky items",
        ],
        "gallery": [
            image("1527515637462-cff94eecc1ac", 900),
            image("1604335399105-a0c585fd81a1", 900),
            image("1527986654082-0b5b3fef2632", 900),
        ],
        "gallery_alt": [
            "A carpet being deep cleaned",
            "A row of commercial laundry machines",
            "A stack of clean white towels on a wooden stool",
        ],
    },
    {
        "slug": "ironing",
        "name": "Ironing & Pressing",
        "icon": "iron",
        "tagline": "Sharper than your Monday",
        "description": (
            "Shirts, trousers, dresses and uniforms pressed to a crisp finish. "
            "A neat wardrobe, without the board."
        ),
        "price": "From KSh 100",
        "turnaround": "24 hours",
        "includes": [
            "Steam pressing",
            "Crease control",
            "Hanger or fold finish",
            "Same-day express available",
        ],
        "gallery": [
            image("1489274495757-95c7c837b101", 900),
            image("1714321960831-c8753b534400", 900),
            image("1518168334734-591c8bfc5445", 900),
        ],
        "gallery_alt": [
            "An iron resting on an ironing board",
            "A person pressing a white shirt with a steam iron",
            "A woman steaming a garment in a laundry studio",
        ],
    },
    {
        "slug": "sneaker-care",
        "name": "Sneaker Care",
        "icon": "shoe",
        "tagline": "Give your kicks a reset",
        "description": (
            "A gentle deep clean for trainers and everyday sneakers, finished "
            "with a deodorising refresh and lace wash."
        ),
        "price": "From KSh 400",
        "turnaround": "48 hours",
        "includes": [
            "Upper and sole cleaning",
            "Lace wash",
            "Deodorising finish",
            "Colour-safe products",
        ],
        "gallery": [
            image("1600185365483-26d7a4cc7519", 900),
            image("1525966222134-fcfa99b8ae77", 900),
            image("1549298916-b41d501d3772", 900),
        ],
        "gallery_alt": [
            "A white and orange sneaker on a neutral background",
            "A burgundy sneaker on a yellow background",
            "A brown sneaker on a golden fabric background",
        ],
    },
]

SERVICE_OPTIONS = [service["name"] for service in SERVICES] + ["Not sure yet"]

STEPS = [
    {
        "number": "01",
        "title": "Book a pickup",
        "body": (
            "Choose a slot on WhatsApp or through your MimiFua account. "
            "We will confirm within minutes."
        ),
        "icon": "calendar",
    },
    {
        "number": "02",
        "title": "We work the magic",
        "body": (
            "Your clothes are sorted, cleaned, pressed and quality-checked by "
            "our team. Sensitive items get extra love."
        ),
        "icon": "sparkles",
    },
    {
        "number": "03",
        "title": "Fresh, at your door",
        "body": (
            "We deliver in 24 hours (or when you choose) in reusable, "
            "weather-proof packaging. Unpack, exhale, repeat."
        ),
        "icon": "truck",
    },
]

STATS = [
    {"value": 2500, "suffix": "+", "label": "loads cared for"},
    {"value": 4.9, "suffix": "/5", "label": "average rating", "decimals": 1},
    {"value": 24, "suffix": "h", "label": "standard turnaround"},
    {"value": 9, "suffix": "", "label": "Nairobi neighbourhoods"},
]

VALUES = [
    {
        "title": "Care in every cycle",
        "body": (
            "We treat every garment like it belongs to a friend. Pockets are "
            "checked, delicates are separated, and nothing leaves without a "
            "final quality check."
        ),
        "icon": "heart",
    },
    {
        "title": "Radical reliability",
        "body": (
            "A pickup slot is a promise. Our riders are tracked, our updates are "
            "real, and if plans change we tell you before you have to ask."
        ),
        "icon": "clock",
    },
    {
        "title": "Kind to the planet",
        "body": (
            "Low-water machines, biodegradable detergent and reusable delivery "
            "bags. Clean clothes should not cost the earth."
        ),
        "icon": "leaf",
    },
]

TEAM = [
    {
        "name": "Amina Wanjiru",
        "role": "Founder & CEO",
        "bio": "Started MimiFua after one too many Sunday laundry marathons.",
        "photo": image("1573496359142-b8d87734a5a2", 480),
    },
    {
        "name": "Brian Otieno",
        "role": "Head of Operations",
        "bio": "Keeps every machine, route and rider moving like clockwork.",
        "photo": image("1589386417686-0d34b5903d23", 480),
    },
    {
        "name": "Grace Muthoni",
        "role": "Customer Care Lead",
        "bio": "The voice behind our WhatsApp. Expect a quick reply and a smile.",
        "photo": image("1580489944761-15a19d654956", 480),
    },
    {
        "name": "Kevin Mwangi",
        "role": "Pickup & Delivery Lead",
        "bio": "Knows Nairobi's shortcuts and protects your whites with his life.",
        "photo": image("1506794778202-cad84cf45f1d", 480),
    },
]

TIMELINE = [
    {
        "year": "2019",
        "title": "A very full laundry basket",
        "body": (
            "Amina sketches an idea for on-demand laundry while balancing a "
            "full-time job and a family wash pile."
        ),
    },
    {
        "year": "2021",
        "title": "The first MimiFua hub",
        "body": (
            "A small shop in Westlands opens with two machines, one rider and "
            "a very optimistic WhatsApp number."
        ),
    },
    {
        "year": "2023",
        "title": "Pickup goes citywide",
        "body": (
            "Nine neighbourhoods, a proper delivery fleet and 1,000 loads a "
            "month. Still the same promise: fresh, on time."
        ),
    },
    {
        "year": "2026",
        "title": "A little more joy",
        "body": (
            "2,500 regulars, a bigger team and a new home for the business — "
            "with plans for eco hubs across Nairobi."
        ),
    },
]

TESTIMONIALS = [
    {
        "quote": (
            "I booked a pickup at 9am and by the next afternoon my whole "
            "wardrobe was back, folded better than I ever manage. MimiFua has "
            "quietly bought me my Sundays back."
        ),
        "name": "Wanjiku M.",
        "role": "Kilimani · Wash & Fold regular",
        "photo": image("1494790108377-be9c29b29330", 200),
        "rating": 5,
    },
    {
        "quote": (
            "Our Airbnb turns over fast. The team handles all the linen, "
            "communicates clearly and has never missed a delivery window. "
            "They are part of the business now."
        ),
        "name": "Peter K.",
        "role": "Westlands · Business account",
        "photo": image("1500648767791-00dcc994a43e", 200),
        "rating": 5,
    },
    {
        "quote": (
            "I sent a dress I thought was ruined. They were honest about what "
            "was possible, cleaned it beautifully and returned it with a little "
            "handwritten note. That is service."
        ),
        "name": "Achieng' O.",
        "role": "Karen · Dry cleaning",
        "photo": image("1517841905240-472988babdf9", 200),
        "rating": 5,
    },
    {
        "quote": (
            "The pickup rider is always on time, the app updates are clear, "
            "and the clothes smell genuinely fresh — not like a perfume counter. "
            "Small things, done consistently."
        ),
        "name": "Daniel N.",
        "role": "Lavington · Club member",
        "photo": image("1507003211169-0a1dd7228f2d", 200),
        "rating": 5,
    },
]

FAQ_CATEGORIES = ["All", "Pickup & delivery", "Pricing", "Fabric care", "Account"]

FAQS = [
    {
        "category": "Pickup & delivery",
        "question": "How do pickup and delivery work?",
        "answer": (
            "Book a slot before 10:00am and a rider will collect your laundry "
            "from your door. Standard service returns the next day. You will "
            "get a WhatsApp update when your order is collected, in the wash "
            "and on the way back."
        ),
    },
    {
        "category": "Pickup & delivery",
        "question": "Which areas do you cover?",
        "answer": (
            "We currently pick up and deliver in Westlands, Kilimani, "
            "Kileleshwa, Lavington, Riverside, Parklands, Karen, Runda, Gigiri "
            "and the Nairobi CBD. If you are just outside a zone, message us — "
            "we can often arrange a nearby pickup point."
        ),
    },
    {
        "category": "Pricing",
        "question": "How much does a wash cost?",
        "answer": (
            "Wash & Fold is KSh 200 per kilogram with a 2kg minimum. Dry "
            "cleaning starts at KSh 500 per item, ironing at KSh 100 per item "
            "and duvets from KSh 800. You will always see a clear quote before "
            "we start."
        ),
    },
    {
        "category": "Pickup & delivery",
        "question": "How fast can you turn an order around?",
        "answer": (
            "Our standard turnaround is 24 hours for wash & fold and 48 hours "
            "for dry cleaning. Need it sooner? Same-day express is available "
            "for orders booked before 10:00am, with a 40% express fee."
        ),
    },
    {
        "category": "Account",
        "question": "What payment methods do you accept?",
        "answer": (
            "M-Pesa, debit and credit cards, and cash on delivery. Business "
            "accounts can also be invoiced monthly. Your receipt is sent by "
            "email or WhatsApp as soon as your order is confirmed."
        ),
    },
    {
        "category": "Fabric care",
        "question": "Do I need to bring my own detergent?",
        "answer": (
            "No. We use a gentle, biodegradable detergent that works well for "
            "most fabrics. We also stock a fragrance-free, hypoallergenic "
            "option for sensitive skin — just leave a note when you book."
        ),
    },
    {
        "category": "Fabric care",
        "question": "Can you handle delicate or embellished items?",
        "answer": (
            "Yes. Beading, sequins, silk, wool and structured garments are "
            "cleaned separately and hand-finished. Add a note with the item so "
            "our team can choose the right process."
        ),
    },
    {
        "category": "Fabric care",
        "question": "Do you clean duvets, curtains and carpets?",
        "answer": (
            "We do. Duvets and blankets start at KSh 800, curtains are priced by "
            "size and carpets are assessed before cleaning. Bulky items can be "
            "collected from your home by arrangement."
        ),
    },
    {
        "category": "Account",
        "question": "Is there a subscription or loyalty programme?",
        "answer": (
            "Yes. MimiFua Club is KSh 5,500 a month for up to 40kg, with "
            "priority slots and a 25% saving. Pay-as-you-go customers also get "
            "every 10th wash at half price."
        ),
    },
    {
        "category": "Account",
        "question": "Can I reschedule or cancel a pickup?",
        "answer": (
            "Of course. Message us on WhatsApp by 4:00pm the day before and we "
            "will move your slot at no charge. If a rider is already on the way, "
            "we will try to catch them before they reach you."
        ),
    },
    {
        "category": "Fabric care",
        "question": "What happens if an item is damaged or lost?",
        "answer": (
            "Tell us within 48 hours of delivery. Our care promise covers "
            "professional assessment and, where we are responsible, repair or "
            "replacement in line with our terms. We keep a photo record of every "
            "order to make this straightforward."
        ),
    },
    {
        "category": "Pickup & delivery",
        "question": "Can I leave my laundry unattended?",
        "answer": (
            "Yes, simply leave it at your agreed pickup point (reception, "
            "security desk or doorstep) and share a note. We photograph the bag "
            "on collection so both sides know exactly what was handed over."
        ),
    },
]

PLANS = [
    {
        "name": "Basic",
        "eyebrow": "For the occasional pile",
        "price": "KSh 200",
        "unit": "/ kg",
        "description": "Pay as you go. Perfect for a weekly wash or a one-off refresh.",
        "features": [
            "2kg minimum order",
            "Free pickup over 5kg",
            "24-hour turnaround",
            "Eco detergent included",
        ],
        "cta": "Start with a wash",
        "cta_href": "/contact-us",
        "featured": False,
    },
    {
        "name": "MimiFua Club",
        "eyebrow": "Most loved",
        "price": "KSh 150",
        "unit": "/ kg",
        "description": "A monthly laundry rhythm for busy homes, with priority everything.",
        "features": [
            "Up to 40kg each month",
            "25% off pay-as-you-go",
            "Priority pickup slots",
            "Free stain rescue once a month",
            "Dedicated WhatsApp line",
        ],
        "cta": "Join the club",
        "cta_href": "/contact-us?plan=club",
        "featured": True,
    },
    {
        "name": "Business",
        "eyebrow": "For teams & stays",
        "price": "Let’s talk",
        "unit": "",
        "description": "Reliable volume laundry for hotels, Airbnbs, salons, gyms and offices.",
        "features": [
            "Custom volume pricing",
            "Scheduled collections",
            "Monthly invoicing",
            "Dedicated account manager",
            "Replacement linen programme",
        ],
        "cta": "Talk to our team",
        "cta_href": "/contact-us?plan=business",
        "featured": False,
    },
]

ADDONS = [
    {
        "name": "Express same-day",
        "price": "+40%",
        "body": "Book before 10am and get your order back before 8pm.",
        "icon": "bolt",
    },
    {
        "name": "Stain rescue",
        "price": "KSh 150",
        "body": "A targeted pre-treatment for the spill you thought was permanent.",
        "icon": "sparkles",
    },
    {
        "name": "Fragrance finish",
        "price": "From KSh 100",
        "body": "A subtle, fabric-safe scent added to your final fold.",
        "icon": "flower",
    },
    {
        "name": "Duvet refresh",
        "price": "From KSh 800",
        "body": "Deep clean and fluff for duvets, blankets and pillows.",
        "icon": "bed",
    },
]

DASHBOARD_ORDERS = [
    {
        "reference": "MF-2041",
        "service": "Wash & Fold",
        "status": "Out for delivery",
        "status_key": "out",
        "detail": "8.4 kg · arriving today, 4 – 6pm",
    },
    {
        "reference": "MF-2038",
        "service": "Dry Cleaning",
        "status": "Ready",
        "status_key": "ready",
        "detail": "3 items · pick a delivery slot",
    },
    {
        "reference": "MF-2012",
        "service": "Home & Bulky",
        "status": "Delivered",
        "status_key": "done",
        "detail": "Duvet refresh · delivered 2 Nov",
    },
]

DASHBOARD_STATS = [
    {"label": "Active orders", "value": "2", "icon": "basket"},
    {"label": "Club balance", "value": "18 kg", "icon": "sparkles"},
    {"label": "Saved this year", "value": "KSh 4,200", "icon": "heart"},
]
