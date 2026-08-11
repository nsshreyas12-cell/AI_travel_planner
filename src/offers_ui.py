"""
offers_ui.py
------------
Renders a clean, modern UI for the "Offers" section of a travel booking website.
White and light gray color palette with a focus on readability and clear CTAs.
"""

import base64
from pathlib import Path

def get_image_base64(file_path: str) -> str:
    path = Path(file_path)
    if path.exists():
        with open(path, "rb") as f:
            data = f.read()
            encoded = base64.b64encode(data).decode()
            return f"data:image/png;base64,{encoded}"
    return ""

def render_offers_html() -> str:
    # Asset paths
    base_dir = Path(__file__).parent.parent / "assets" / "images"
    flight_img = get_image_base64(str(base_dir / "offer_flight.png"))
    hotel_img = get_image_base64(str(base_dir / "offer_hotel.png"))
    holiday_img = get_image_base64(str(base_dir / "offer_holiday.png"))
    train_img = get_image_base64(str(base_dir / "offer_train.png"))

    # Fallback to high quality unsplash travel photos if local images aren't present
    if not flight_img:
        flight_img = "https://images.unsplash.com/photo-1436491865332-7a61a109cc05?auto=format&fit=crop&w=400&q=80"
    if not hotel_img:
        hotel_img = "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=400&q=80"
    if not holiday_img:
        holiday_img = "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=400&q=80"
    if not train_img:
        train_img = "https://images.unsplash.com/photo-1474487548417-781cb71495f3?auto=format&fit=crop&w=400&q=80"

    html_code = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Travel Offers</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-page: #f8fafc;
            --bg-card: #ffffff;
            --text-main: #0f172a;
            --text-muted: #64748b;
            --text-light: #94a3b8;
            --primary-blue: #0066cc;
            --primary-blue-hover: #004e9e;
            --primary-blue-light: #eff6ff;
            --border-color: #e2e8f0;
            --card-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
            --card-shadow-hover: 0 10px 25px rgba(0, 0, 0, 0.08);
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }}

        body {{
            background-color: var(--bg-page);
            color: var(--text-main);
            padding: 0;
            margin: 0;
            -webkit-font-smoothing: antialiased;
        }}

        .offers-container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 24px 20px 40px 20px;
        }}

        /* 1. Header Navigation */
        .nav-wrapper {{
            background-color: #ffffff;
            border-radius: 16px;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
            border: 1px solid var(--border-color);
            margin-bottom: 28px;
            padding: 12px 16px;
            overflow-x: auto;
        }}

        .nav-wrapper::-webkit-scrollbar {{
            height: 4px;
        }}

        .nav-wrapper::-webkit-scrollbar-thumb {{
            background: #cbd5e1;
            border-radius: 4px;
        }}

        .nav-grid {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            min-width: 900px;
            gap: 12px;
        }}

        .nav-item {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 10px 14px;
            border-radius: 12px;
            cursor: pointer;
            text-decoration: none;
            color: var(--text-muted);
            transition: all 0.2s ease;
            position: relative;
            flex: 1;
        }}

        .nav-item:hover {{
            color: var(--primary-blue);
            background-color: var(--primary-blue-light);
        }}

        .nav-item.active {{
            color: var(--primary-blue);
            font-weight: 700;
            background-color: #edf5ff;
        }}

        .nav-item.active::after {{
            content: '';
            position: absolute;
            bottom: -6px;
            width: 24px;
            height: 3px;
            background-color: var(--primary-blue);
            border-radius: 2px;
        }}

        .nav-icon {{
            width: 26px;
            height: 26px;
            margin-bottom: 6px;
            stroke-width: 1.8;
            stroke: currentColor;
            fill: none;
            transition: stroke 0.2s ease;
        }}

        .nav-label {{
            font-size: 12px;
            font-weight: 600;
            white-space: nowrap;
            text-align: center;
        }}

        /* 2. Offers Section Header & Scrollable Tabs */
        .offers-header-wrapper {{
            background: #ffffff;
            border-radius: 16px;
            padding: 20px 24px;
            border: 1px solid var(--border-color);
            margin-bottom: 24px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.03);
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}

        @media (min-width: 768px) {{
            .offers-header-wrapper {{
                flex-direction: row;
                align-items: center;
                justify-content: space-between;
            }}
        }}

        .offers-title {{
            font-size: 26px;
            font-weight: 800;
            color: var(--text-main);
            letter-spacing: -0.02em;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .tabs-container {{
            display: flex;
            gap: 20px;
            overflow-x: auto;
            padding-bottom: 4px;
            border-bottom: 1px solid #f1f5f9;
            scrollbar-width: none;
        }}

        .tabs-container::-webkit-scrollbar {{
            display: none;
        }}

        .tab-btn {{
            font-size: 14px;
            font-weight: 600;
            color: var(--text-muted);
            background: none;
            border: none;
            padding: 8px 4px 12px 4px;
            cursor: pointer;
            white-space: nowrap;
            border-bottom: 3px solid transparent;
            transition: all 0.2s ease;
        }}

        .tab-btn:hover {{
            color: var(--primary-blue);
        }}

        .tab-btn.active {{
            color: var(--primary-blue);
            font-weight: 700;
            border-bottom: 3px solid var(--primary-blue);
        }}

        /* 3. Offer Cards Grid */
        .cards-grid {{
            display: grid;
            grid-template-columns: 1fr;
            gap: 20px;
        }}

        @media (min-width: 768px) {{
            .cards-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}
        }}

        /* 4. Card Design */
        .offer-card {{
            background: var(--bg-card);
            border-radius: 16px;
            border: 1px solid var(--border-color);
            box-shadow: var(--card-shadow);
            padding: 18px;
            display: flex;
            gap: 16px;
            transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
            position: relative;
        }}

        .offer-card:hover {{
            transform: translateY(-4px);
            box-shadow: var(--card-shadow-hover);
            border-color: #cbd5e1;
        }}

        .card-thumbnail-wrapper {{
            position: relative;
            flex-shrink: 0;
        }}

        .card-thumbnail {{
            width: 120px;
            height: 120px;
            border-radius: 12px;
            object-fit: cover;
            display: block;
            background-color: #f1f5f9;
        }}

        .card-content {{
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            flex-grow: 1;
            min-width: 0; /* Prevents overflow */
        }}

        .card-top-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
        }}

        .category-label {{
            font-size: 11px;
            font-weight: 700;
            color: var(--text-muted);
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }}

        .tnc-label {{
            font-size: 10px;
            font-weight: 600;
            color: var(--text-light);
            text-transform: uppercase;
            letter-spacing: 0.02em;
        }}

        .card-title {{
            font-size: 15px;
            font-weight: 700;
            color: var(--text-main);
            line-height: 1.35;
            margin-bottom: 6px;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }}

        .card-description {{
            font-size: 12.5px;
            font-weight: 400;
            color: var(--text-muted);
            line-height: 1.4;
            margin-bottom: 12px;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }}

        .card-action-row {{
            display: flex;
            justify-content: flex-end;
            margin-top: auto;
        }}

        .book-now-btn {{
            font-size: 13px;
            font-weight: 800;
            color: var(--primary-blue);
            text-decoration: none;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            padding: 4px 0;
            transition: color 0.2s ease, transform 0.2s ease;
            display: inline-flex;
            align-items: center;
            gap: 4px;
        }}

        .book-now-btn:hover {{
            color: var(--primary-blue-hover);
            transform: translateX(2px);
        }}
    </style>
</head>
<body>

<div class="offers-container">
    <!-- 1. Header Navigation -->
    <div class="nav-wrapper">
        <div class="nav-grid">
            <div class="nav-item active" onclick="setActiveNav(this, 'flights')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg>
                <span class="nav-label">Flights</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'hotels')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M19 7h-8v8H3V5H1v15h2v-3h18v3h2v-9c0-2.21-1.79-4-4-4zm-9 6H5V9h5v4z"/></svg>
                <span class="nav-label">Hotels</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'villas')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/></svg>
                <span class="nav-label">Villas & Homestays</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'holidays')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M17 6h-2V3c0-.55-.45-1-1-1h-4c-.55 0-1 .45-1 1v3H7c-1.1 0-2 .9-2 2v11c0 1.1.9 2 2 2h10c1.1 0 2-.9 2-2V8c0-1.1-.9-2-2-2zm-6-3h2v3h-2V3zM9 18H7v-2h2v2zm0-4H7v-2h2v2zm4 4h-2v-2h2v2zm0-4h-2v-2h2v2zm4 4h-2v-2h2v2zm0-4h-2v-2h2v2z"/></svg>
                <span class="nav-label">Holiday Packages</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'trains')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M12 2c-4.42 0-8 .5-8 4v10.5C4 17.88 5.12 19 6.5 19L5 20.5v.5h14v-.5L17.5 19c1.38 0 2.5-1.12 2.5-2.5V6c0-3.5-3.58-4-8-4zm0 2c3.71 0 5.83.42 6 2H6c.17-1.58 2.29-2 6-2zm6 7H6V8h12v3zm-9.5 5c-.83 0-1.5-.67-1.5-1.5S7.67 14 8.5 14s1.5.67 1.5 1.5S9.33 17 8.5 17zm7 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5z"/></svg>
                <span class="nav-label">Trains</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'bus')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M4 16c0 .88.39 1.67 1 2.22V20c0 .55.45 1 1 1h1c.55 0 1-.45 1-1v-1h8v1c0 .55.45 1 1 1h1c.55 0 1-.45 1-1v-1.78c.61-.55 1-1.34 1-2.22V6c0-3.5-3.58-4-8-4s-8 .5-8 4v10zm3.5 1c-.83 0-1.5-.67-1.5-1.5S6.67 14 7.5 14s1.5.67 1.5 1.5S8.33 17 7.5 17zm9 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zm1.5-6H6V6h12v5z"/></svg>
                <span class="nav-label">Buses</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'cabs')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M18.92 6.01C18.72 5.42 18.16 5 17.5 5h-11c-.66 0-1.21.42-1.42 1.01L3 12v8c0 .55.45 1 1 1h1c.55 0 1-.45 1-1v-1h12v1c0 .55.45 1 1 1h1c.55 0 1-.45 1-1v-8l-2.08-5.99zM6.85 7h10.29l1.04 3H5.81l1.04-3zM19 17H5v-4h14v4z"/><circle cx="7.5" cy="15" r="1.5"/><circle cx="16.5" cy="15" r="1.5"/></svg>
                <span class="nav-label">Cabs</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'visa')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M20 4H4c-1.11 0-1.99.89-1.99 2L2 18c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V6c0-1.11-.89-2-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z"/></svg>
                <span class="nav-label">Visa</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'forex')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M21 18v1c0 1.1-.9 2-2 2H5c-1.11 0-2-.9-2-2V5c0-1.1.89-2 2-2h14c1.1 0 2 .9 2 2v1h-9c-1.11 0-2 .9-2 2v8c0 1.1.89 2 2 2h9zm-9-2h10V8H12v8zm4-2.5c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5z"/></svg>
                <span class="nav-label">Forex Card</span>
            </div>
            <div class="nav-item" onclick="setActiveNav(this, 'insurance')">
                <svg class="nav-icon" viewBox="0 0 24 24"><path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4zm-2 16l-4-4 1.41-1.41L10 14.17l6.59-6.59L18 9l-8 8z"/></svg>
                <span class="nav-label">Travel Insurance</span>
            </div>
        </div>
    </div>

    <!-- 2. Offers Section Header & Tabs -->
    <div class="offers-header-wrapper">
        <h2 class="offers-title">Offers</h2>
        <div class="tabs-container">
            <button class="tab-btn active" onclick="filterOffers('all', this)">All Offers</button>
            <button class="tab-btn" onclick="filterOffers('bank', this)">Bank Offers</button>
            <button class="tab-btn" onclick="filterOffers('flights', this)">Flights</button>
            <button class="tab-btn" onclick="filterOffers('hotels', this)">Hotels</button>
            <button class="tab-btn" onclick="filterOffers('holidays', this)">Holidays</button>
            <button class="tab-btn" onclick="filterOffers('trains', this)">Trains</button>
            <button class="tab-btn" onclick="filterOffers('cabs', this)">Cabs</button>
            <button class="tab-btn" onclick="filterOffers('bus', this)">Bus</button>
            <button class="tab-btn" onclick="filterOffers('forex', this)">Forex</button>
        </div>
    </div>

    <!-- 3. Offer Cards Grid -->
    <div class="cards-grid" id="offersGrid">
        <!-- Card 1 -->
        <div class="offer-card" data-category="flights bank">
            <div class="card-thumbnail-wrapper">
                <img src="{flight_img}" alt="Domestic Flights Offer" class="card-thumbnail">
            </div>
            <div class="card-content">
                <div class="card-top-row">
                    <span class="category-label">DOM FLIGHTS</span>
                    <span class="tnc-label">T&C'S APPLY</span>
                </div>
                <h3 class="card-title">For India's Bucket List: Up to 40% OFF*</h3>
                <p class="card-description">Grab mega savings on domestic flight tickets across top Indian destinations with ICICI & HDFC Bank cards.</p>
                <div class="card-action-row">
                    <a href="#" class="book-now-btn">BOOK NOW &rarr;</a>
                </div>
            </div>
        </div>

        <!-- Card 2 -->
        <div class="offer-card" data-category="hotels bank">
            <div class="card-thumbnail-wrapper">
                <img src="{hotel_img}" alt="Hotels Offer" class="card-thumbnail">
            </div>
            <div class="card-content">
                <div class="card-top-row">
                    <span class="category-label">DOM HOTELS</span>
                    <span class="tnc-label">T&C'S APPLY</span>
                </div>
                <h3 class="card-title">Luxury Staycation Deals: Flat 35% OFF*</h3>
                <p class="card-description">Unlock special room rates, complimentary breakfast & spa vouchers at premium 5-star hotel resorts.</p>
                <div class="card-action-row">
                    <a href="#" class="book-now-btn">BOOK NOW &rarr;</a>
                </div>
            </div>
        </div>

        <!-- Card 3 -->
        <div class="offer-card" data-category="holidays">
            <div class="card-thumbnail-wrapper">
                <img src="{holiday_img}" alt="Holidays Offer" class="card-thumbnail">
            </div>
            <div class="card-content">
                <div class="card-top-row">
                    <span class="category-label">HOLIDAY PACKAGES</span>
                    <span class="tnc-label">T&C'S APPLY</span>
                </div>
                <h3 class="card-title">Beach Paradise Getaways from ₹14,999*</h3>
                <p class="card-description">All-inclusive holiday tour packages to Goa, Maldives & Andaman featuring return flight & hotel stays.</p>
                <div class="card-action-row">
                    <a href="#" class="book-now-btn">BOOK NOW &rarr;</a>
                </div>
            </div>
        </div>

        <!-- Card 4 -->
        <div class="offer-card" data-category="trains">
            <div class="card-thumbnail-wrapper">
                <img src="{train_img}" alt="Trains Offer" class="card-thumbnail">
            </div>
            <div class="card-content">
                <div class="card-top-row">
                    <span class="category-label">TRAIN BOOKINGS</span>
                    <span class="tnc-label">T&C'S APPLY</span>
                </div>
                <h3 class="card-title">Zero Gateway Fee on Vande Bharat Trains*</h3>
                <p class="card-description">Enjoy 100% instant refund on train ticket cancellations and zero payment gateway charges on all routes.</p>
                <div class="card-action-row">
                    <a href="#" class="book-now-btn">BOOK NOW &rarr;</a>
                </div>
            </div>
        </div>

        <!-- Card 5 -->
        <div class="offer-card" data-category="flights bank">
            <div class="card-thumbnail-wrapper">
                <img src="{flight_img}" alt="International Flights Offer" class="card-thumbnail">
            </div>
            <div class="card-content">
                <div class="card-top-row">
                    <span class="category-label">INT FLIGHTS</span>
                    <span class="tnc-label">T&C'S APPLY</span>
                </div>
                <h3 class="card-title">Fly Overseas: Up to ₹10,000 Instant Discount*</h3>
                <p class="card-description">Book international flights to Bali, Dubai, Singapore & Europe with SBI credit cards.</p>
                <div class="card-action-row">
                    <a href="#" class="book-now-btn">BOOK NOW &rarr;</a>
                </div>
            </div>
        </div>

        <!-- Card 6 -->
        <div class="offer-card" data-category="cabs bus">
            <div class="card-thumbnail-wrapper">
                <img src="{holiday_img}" alt="Cabs & Bus Offer" class="card-thumbnail">
            </div>
            <div class="card-content">
                <div class="card-top-row">
                    <span class="category-label">CABS & BUSES</span>
                    <span class="tnc-label">T&C'S APPLY</span>
                </div>
                <h3 class="card-title">Outstation Cabs: Flat ₹500 Cashback*</h3>
                <p class="card-description">Book sanitized, comfortable intercity sedan & SUV cabs or AC sleeper buses with top-rated drivers.</p>
                <div class="card-action-row">
                    <a href="#" class="book-now-btn">BOOK NOW &rarr;</a>
                </div>
            </div>
        </div>

        <!-- Card 7 -->
        <div class="offer-card" data-category="forex bank">
            <div class="card-thumbnail-wrapper">
                <img src="{hotel_img}" alt="Forex Offer" class="card-thumbnail">
            </div>
            <div class="card-content">
                <div class="card-top-row">
                    <span class="category-label">FOREX CARD</span>
                    <span class="tnc-label">T&C'S APPLY</span>
                </div>
                <h3 class="card-title">Zero Forex Markup: Free $20 Bonus*</h3>
                <p class="card-description">Load 14+ foreign currencies with true zero markups and instant doorstep global card delivery.</p>
                <div class="card-action-row">
                    <a href="#" class="book-now-btn">BOOK NOW &rarr;</a>
                </div>
            </div>
        </div>

        <!-- Card 8 -->
        <div class="offer-card" data-category="hotels">
            <div class="card-thumbnail-wrapper">
                <img src="{holiday_img}" alt="Homestays Offer" class="card-thumbnail">
            </div>
            <div class="card-content">
                <div class="card-top-row">
                    <span class="category-label">VILLAS & HOMESTAYS</span>
                    <span class="tnc-label">T&C'S APPLY</span>
                </div>
                <h3 class="card-title">Cozy Homestays & Private Villas: Up to 30% OFF*</h3>
                <p class="card-description">Discover scenic hillside cottages, beach houses & private pool villas for family getaways.</p>
                <div class="card-action-row">
                    <a href="#" class="book-now-btn">BOOK NOW &rarr;</a>
                </div>
            </div>
        </div>
    </div>
</div>

<script>
    function filterOffers(category, element) {{
        // Update active tab styling
        const tabs = document.querySelectorAll('.tab-btn');
        tabs.forEach(tab => tab.classList.remove('active'));
        if (element) {{
            element.classList.add('active');
        }}

        // Filter cards
        const cards = document.querySelectorAll('.offer-card');
        cards.forEach(card => {{
            const cardCat = card.getAttribute('data-category');
            if (category === 'all' || cardCat.includes(category)) {{
                card.style.display = 'flex';
            }} else {{
                card.style.display = 'none';
            }}
        }});
    }}

    function setActiveNav(element, category) {{
        const navItems = document.querySelectorAll('.nav-item');
        navItems.forEach(item => item.classList.remove('active'));
        element.classList.add('active');

        // Also map navigation selection to tab filter if applicable
        const tabMap = {{
            'flights': 'flights',
            'hotels': 'hotels',
            'holidays': 'holidays',
            'trains': 'trains',
            'bus': 'bus',
            'cabs': 'cabs',
            'forex': 'forex'
        }};

        if (tabMap[category]) {{
            const targetTab = Array.from(document.querySelectorAll('.tab-btn')).find(b => b.getAttribute('onclick').includes(tabMap[category]));
            if (targetTab) {{
                filterOffers(tabMap[category], targetTab);
            }}
        }} else {{
            const allTab = document.querySelector('.tab-btn');
            if (allTab) filterOffers('all', allTab);
        }}
    }}
</script>
</body>
</html>
"""
    return html_code
