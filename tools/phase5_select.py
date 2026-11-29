#!/usr/bin/env python3
"""
Phase 5 selection, normalization, deduplication, and master output generator.

1. Backs up full 121-row Phase 4 audited dataset to:
   - evidence/phase4/startups_audited_all.json
   - evidence/phase4/startups_audited_all.csv
2. Applies Phase 5 ranking & uniqueness rules on the 100 qualified rows:
   - Rank: tier (A -> B -> C -> D), need_score desc, funding_date desc, slug asc
   - Core product + customer deduplication (3 dropped: sproutly, electrify-microgrid-limited, useazza)
   - Industry normalization + <= 8 startups per primary industry cap (15 dropped: 11 EdTech, 3 FinTech, 1 Clean Energy)
   - Note: Rule 12 applies (82 unique qualified startups pass every rule; no padding to 100)
3. Populates closest_overlap exclusively from the 82 kept startups (or NONE).
4. Writes finalized 82-row startups_master.json and startups_master.csv in exact MASTER_COLUMNS order.
5. Writes evidence/phase5/phase5_selection_summary.json and updates progress.json + state/progress.json.
"""

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MASTER_COLUMNS = [
    "name",
    "website",
    "industry",
    "city",
    "what_they_do",
    "recent_activity",
    "tier",
    "round_type",
    "amount",
    "funding_date",
    "investors",
    "funding_sources",
    "funding_confidence",
    "founder_or_marketing_contact",
    "instagram_url",
    "ig_status",
    "ig_followers",
    "ig_post_1",
    "ig_post_2",
    "ig_post_3",
    "ig_post_4",
    "ig_post_5",
    "ig_days_since_latest",
    "ig_median_gap_days",
    "ig_screenshot_path",
    "blog_url",
    "blog_last_post_date",
    "blog_posts_last_90_days",
    "marketing_titles_found",
    "hiring_marketing_role",
    "need_score",
    "score_flags",
    "unique_offer",
    "closest_overlap",
    "pitch_hook",
    "evidence_paths",
]

# Canonical primary industry normalization (honest functional grouping matching subsectors)
INDUSTRY_MAP = {
    "chipmango": "EdTech / Semiconductor & AI Hardware Talent",
    "acceede": "EdTech / School Payments & AI Learning OS",
    "ileemore-technologies": "EdTech / Offline Learning Infrastructure & Exam Prep",
    "nursepadi": "EdTech / Healthcare & Nursing Exam Prep",
    "codar-tech-africa": "EdTech / AI & Software Skills Academy",
    "sproutly": "EdTech / Education Fintech",
    "parakletus-hub-nigeria": "EdTech / Academic Publishing & School OS",
    "dawn-ai-study": "EdTech / Neurotechnology & Inclusive AI Learning",
    "heels-and-tech": "EdTech / Women's No-Code Upskilling & Career Incubation",
    "lalitah": "EdTech / Entrepreneurship Training & Marketplace",
    "lena": "EdTech / K-12 & Higher-Ed Learning Management System",
    "ribara-analytica": "EdTech / Higher-Education Employability & Labour-Market Data",
    "talktu": "EdTech / Inclusive Early Learning & Speech Therapy",
    "data-entry-academy": "EdTech / Workplace Digital Skills",
    "efiwe": "EdTech / Mobile-First AI Coding Education",
    "skillup-africa": "EdTech / Tech Talent Bootcamp & Online School",
    "biuda": "EdTech / Youth Coding & STEM Education",
    "kidsthatcode": "EdTech / Coding Education",
    "traindtrainer": "EdTech / Teacher Professional Development & Inclusive AI",
    "varsity-scape": "EdTech / Youth Skills & Campus Learning",

    "fuelventa": "Clean Energy / Downstream FuelTech & Retail Inventory",
    "rekool": "Clean Energy / Solar Cold-Chain & Renewable Cooling",
    "telios": "Clean Energy / Distributed Energy Intelligence & Vending",
    "magnificent-catalytic-inclusions-limited": "Clean Energy / Off-Grid Solar Mini-Grids",
    "lenol": "Clean Energy / Solar Powershops & E-Bike Battery Swaps",
    "electrify-microgrid-limited": "Clean Energy / Off-Grid Solar Mini-Grids",
    "upsmart-energies": "Clean Energy / Solar Lighting & Waste-to-Energy",
    "acecore": "Clean Energy / Lithium-Ion Powercell Hardware & AI Energy",
    "uwana-energy": "Clean Energy / Residential & SME Solar Marketplace",
    "safebox-energy": "Clean Energy / Solar & Energy-as-a-Service",

    "trade-lenda": "FinTech / MSME Digital Banking & Credit",
    "savvybee": "FinTech / Personal Finance & AI Wealth",
    "vendy": "FinTech / Chat & Agentic Payments Infrastructure",
    "slimepay": "FinTech / Cross-Border & Crypto-to-Naira Payments",
    "jenzy": "FinTech / B2B Cross-Border Settlement Infrastructure",
    "paycashless": "FinTech / Merchant Virtual POS & Invoicing",
    "mathesis-analytics": "FinTech / AI Credit Intelligence Infrastructure",
    "blink-labs": "FinTech / Bluetooth Crypto-to-Fiat Payments",
    "jumpa": "FinTech / Chat-Native Stablecoin & Cross-Border Wallet",
    "useazza": "FinTech / WhatsApp Stablecoin & FX Agent",
    "regxta": "FinTech / Rural Microfinance & Digital Banking",
    "timon": "FinTech / Cross-Border Travel Cards & Stablecoin Wallets",

    "tryctor": "AgriTech / Locally Manufactured Mini-Tractors",
    "glorious-farmgate": "AgriTech / Solar Poultry Automation",
    "leaflet": "AgriTech / Post-MVP Agricultural Technology",
    "odnaworld": "AgriTech / Mobile Farm-Gate Dehydration & Processing",
    "agrosavvy-consult": "AgriTech / Value-Added Spice Processing & Farm Advisory",
    "airsmat": "AgriTech / Biochar Fertilizer & Digital MRV Carbon",
    "smartel-agritech": "AgriTech / IoT Hydroponics & Fodder Systems",
    "pricepally": "AgriTech / Farm-Fresh & Bulk Grocery E-Commerce",

    "udu-technologies": "AI / Sovereign GPU Cloud & Compute Infrastructure",
    "nexa-ai": "AI / WhatsApp & Voice AI Automation",
    "uri-social": "AI / SMB Social Media & Growth SaaS",
    "krosai": "AI / Voice Telecommunications Infrastructure & CPaaS",
    "intron": "AI / African Multilingual Speech Recognition & TTS",
    "african-intelligence-cloud": "AI / African Data & Policy Intelligence",

    "eight-medical": "HealthTech / Emergency Medical Services Dispatch",
    "aui-brand": "HealthTech / Deep-Tech Medical Equipment",
    "mamaalert": "HealthTech / Multilingual Maternal Health & USSD SOS",
    "neural-forge": "HealthTech / AI Medical Diagnostics",
    "mariam-grey-pharmacy": "HealthTech / Digital Pharmacy & Telehealth",
    "rigo": "HealthTech / Healthcare MFB Financing & HMO Software",

    "vatar": "Gaming / Browser Virtual Social Worlds",
    "deluxe-entertainment-studios": "Gaming / African Mobile & PC Game Studio",
    "fer-factor": "Gaming / Independent Browser & PC Game Studio",
    "gazuntype": "Gaming / Indie Adventure & VR Game Studio",

    "zannytecture": "Circular Economy / Upcycled Furniture & Waste Design",
    "shellify": "Circular Economy / Eggshell Bio-Material Recycling",
    "craft-planet": "Circular Economy / Plastic-Waste Eco-Bricks & Tiles",

    "bravoo": "Creator & Consumer / Gamified Skills & Brand Missions",
    "tesa-global-solutions": "Creator & Consumer / MediaTech & Startup Growth Agency",
    "vibe-jungle": "Creator & Consumer / AI Video & Music Studio",

    "niteon": "E-Commerce & RetailTech / B2B Export Marketplace & Trade Finance",
    "supplya": "E-Commerce & RetailTech / B2B FMCG BNPL Inventory Marketplace",
    "flezpay": "E-Commerce & RetailTech / Unified Retail POS & USDC Settlement",

    "talent-nation": "HR Tech / AI Engineering Academy & Talent Deployment",
    "skilladder": "HR Tech / Anti-Cheat AI Pre-Hire Skills Assessment",
    "peoplepulse": "HR Tech / SME Workforce & Statutory PAYE HRIS",

    "zendtrax": "Logistics & Mobility / Wholesale Supply Chain & Debt ERP",
    "godash": "Logistics & Mobility / Urban Ride, Delivery & Super App",
    "zummey-technologies": "Logistics & Mobility / Electric-Bicycle Last-Mile Delivery",

    "adaptive-atelier": "Accessibility Tech / Enterprise Accessibility Auditing",
    "socialsign": "Accessibility Tech / AI Sign-Language Video Overlays",

    "backel": "Food & Beverage / Functional Gut-Health Snacks & Kefir",
    "come-again-foods": "Food & Beverage / Locally Sourced Cassava & Healthy Snacks",

    "biochar-industrial-group": "Climate & Carbon Removal / Agro-Processor Biochar Pyrolyzers",
    "blockops": "Web3 / Institutional RPC, MPC Wallet & Staking Infrastructure",
    "aeon": "Cybersecurity / Hardware & Cloud Critical Infrastructure Defense",
    "terra-industries": "Defense Tech / Autonomous Security Drones & ArtemisOS",
    "drych-digital": "Green IT / Carbon-Negative Digital & Web Engineering",
    "navidyn": "Marine Robotics / Autonomous Subsea ROV Inspection",
    "kadosh-mechatronics": "Robotics & Mechatronics / Industrial & Agritech IoT Hardware",
    "vantrace": "Regtech / CBN & NFIU AML/Fraud Compliance Engine",
    "all-arbitrates": "LegalTech / AI-Assisted Online Arbitration & Mediation",
    "vhorde": "Deep Tech / Assistive Smart Glasses & Surge-Resilient Inverters",
    "proc360": "B2B SaaS / AI Enterprise Procurement Governance",
    "brimble": "Cloud Infrastructure / Developer App & AI Sandbox PaaS",
    "cutstruct-technology-limited": "ConTech / B2B Construction Material Procurement",
    "sewpro": "FashionTech / Tailoring Workflow & Invoicing SaaS",
    "sparklean-station-nigeria": "Consumer Goods / NAFDAC-Approved Cleaning Manufacturing",
}

CLOSEST_OVERLAP_82 = {
    "chipmango": "Codar Tech Africa (both train and connect Nigerian engineering talent, though ChipMango focuses on university semiconductor EDA labs)",
    "acceede": "Parakletus Hub Nigeria (both sell operational software to Nigerian K-12 schools, though Acceede handles tuition BNPL vs CBT broadsheets)",
    "ileemore-technologies": "Parakletus Hub Nigeria (both enable offline curriculum and CBT exam workflows for connectivity-constrained Nigerian schools)",
    "nursepadi": "Ileemore Technologies (both deliver curriculum-aligned CBT exam preparation, though NursePadi targets nursing licensure)",
    "codar-tech-africa": "Heels and Tech (both run cohort-based Nigerian tech skills academies with employer placement)",
    "parakletus-hub-nigeria": "Ileemore Technologies (both build offline-capable assessment and teaching tools for Nigerian K-12 schools)",
    "dawn-ai-study": "SocialSign (both develop inclusive assistive AI accessibility tools for underserved African users)",
    "heels-and-tech": "Codar Tech Africa (both run Nigerian tech transition bootcamps, though Heels and Tech focuses exclusively on women and no-code)",

    "fuelventa": "Uwana Energy (both provide operational and financing software for Nigerian distributed energy distribution)",
    "rekool": "Acecore (both build solar-powered clean-energy hardware for Nigerian commercial buyers, with Rekool specialized in cold-chain storage)",
    "telios": "Magnificent Catalytic Inclusions Limited (both operate in Nigeria's rural solar mini-grid ecosystem; Telios builds telemetry and vending software)",
    "magnificent-catalytic-inclusions-limited": "Telios (both serve rural Nigerian solar mini-grids; MCI develops mini-grid assets while Telios provides inverter/meter telemetry)",
    "lenol": "Zummey Technologies (both deploy Nigerian e-mobility battery infrastructure; Lenol pairs bike swaps with SME portable powerbanks)",
    "upsmart-energies": "Acecore (both manufacture clean solar energy hardware in Nigeria for off-grid SMEs and communities)",
    "acecore": "Uwana Energy (both deliver distributed solar energy to Nigerian homes and SMEs; Acecore builds smart Li-ion Powercells rather than an installer marketplace)",
    "uwana-energy": "Acecore (both equip Nigerian homes and SMEs with financed solar power systems)",

    "trade-lenda": "Mathesis Analytics (both underwrite MSME credit in Nigeria using alternative data; Trade Lenda lends directly vs B2B scoring APIs)",
    "savvybee": "NONE",
    "vendy": "Paycashless (both automate Nigerian merchant collections over WhatsApp; Vendy powers in-chat agentic checkouts)",
    "slimepay": "Jenzy (both move cross-border and stablecoin liquidity into Nigerian accounts; Slimepay focuses on freelancers and merchant checkout SDKs)",
    "jenzy": "Slimepay (both provide multi-rail stablecoin and African currency settlement, with Jenzy targeting enterprise B2B treasury corridors)",
    "paycashless": "FLEZPAY (both provide Nigerian retail merchant collection tools, with Paycashless specializing in virtual POS transfer alerts)",
    "mathesis-analytics": "Trade Lenda (both build AI credit intelligence for Nigerian lending, though Mathesis licenses APIs to banks rather than lending directly)",
    "blink-labs": "FLEZPAY (both support retail merchant checkout with instant stablecoin-to-fiat settlement, with Blink using offline Bluetooth Low Energy)",

    "tryctor": "Kadosh Mechatronics (both engineer local Nigerian agricultural hardware; Tryctor builds mini-tractors vs farm IoT sensors)",
    "glorious-farmgate": "Kadosh Mechatronics (both automate Nigerian farm workflows with solar-compatible IoT hardware; Glorious Farmgate focuses on poultry)",
    "leaflet": "Smartel Agritech (both are climate-smart/post-MVP Nigerian agritech startups; Leaflet lacks a public website beyond cohort details)",
    "odnaworld": "Agrosavvy Consult (both run smallholder value-added agro-processing in Nigeria; Odnaworld uses mobile crop dehydrators)",
    "agrosavvy-consult": "Odnaworld (both combine Nigerian crop value-addition and youth agribusiness training)",
    "airsmat": "Biochar Industrial Group (both scale Nigerian biochar carbon removal; AirSmat pairs biochar-fertilizer with AnyFarm Digital MRV software)",
    "smartel-agritech": "Kadosh Mechatronics (both deploy IoT-controlled Nigerian agricultural systems; Smartel focuses on soil-free hydroponics)",
    "pricepally": "Supplya (both aggregate Nigerian food/FMCG wholesalers for urban delivery; PricePally focuses on farm-fresh groceries)",

    "udu-technologies": "Brimble (both supply Nigerian cloud infrastructure; Udu provides GPU compute clusters while Brimble provides app/agent PaaS)",
    "nexa-ai": "KrosAI (both deploy AI voice/messaging agents for African businesses; Nexa AI targets turnkey SMB receptionists vs telco infrastructure)",
    "uri-social": "TESA Global Solutions (both help African SMBs manage social content growth; URI Social uses an automated AI SaaS platform vs agency services)",
    "krosai": "Intron (both build Nigerian voice-AI infrastructure; KrosAI supplies telecom routing/CPaaS while Intron builds multilingual ASR/TTS models)",
    "intron": "KrosAI (both power African enterprise voice AI; Intron provides 63-language speech models rather than carrier CPaaS routing)",
    "african-intelligence-cloud": "NONE",

    "eight-medical": "MamaAlert (both provide rapid emergency health response in Nigeria; Eight Medical dispatches ambulances vs USSD maternal SOS)",
    "aui-brand": "Vhorde (both build deep-tech Nigerian hardware with healthcare applications; AUI BRAND builds medical equipment vs smart assistive glasses)",
    "mamaalert": "Eight Medical (both support emergency Nigerian medical escalation, with MamaAlert specialized in multilingual maternal care)",
    "neural-forge": "DAWN AI Study (both apply AI to clinical/learning diagnostic screening in Nigeria)",
    "mariam-grey-pharmacy": "Rigo (both digitize Nigerian pharmacies; Mariam Grey serves D2C patients/telehealth while Rigo serves B2B pharmacy credit & HMOs)",
    "rigo": "Mariam Grey Pharmacy (both serve Nigeria's pharmacy sector; Rigo provides licensed MFB financing, POS, and HMO claims automation)",

    "vatar": "Deluxe Entertainment Studios (both create original African interactive games; Vatar builds multiplayer browser social worlds vs mobile/PC games)",
    "deluxe-entertainment-studios": "Fer Factor (both are Nigerian indie studios shipping original PC/mobile games)",
    "fer-factor": "Gazuntype (both are solo/indie Nigerian game studios funded by Google Play Indie Games Fund; Fer Factor targets arcade/browser/Steam titles)",
    "gazuntype": "Fer Factor (both are Nigerian indie game studios backed by Google Play; Gazuntype adds VR alongside PC/adventure titles)",

    "zannytecture": "Craft Planet (both upcycle post-consumer Nigerian waste into durable products; Zannytecture builds furniture/decor vs plastic pavers)",
    "shellify": "Biochar Industrial Group (both convert Nigerian agricultural waste into industrial/farm inputs, using eggshells vs crop biomass)",
    "craft-planet": "Zannytecture (both transform Nigerian consumer waste into physical construction/interior products)",

    "bravoo": "NONE",
    "tesa-global-solutions": "Drych Digital (both provide Nigerian digital branding and creative agency services for startups and SMEs)",
    "vibe-jungle": "URI Social (both build AI content creation tools for African creators and marketers, with Vibe Jungle focused on video/music production)",

    "niteon": "Supplya (both run B2B commerce marketplaces bundled with trade credit; Niteon handles international commodity exports vs local FMCG restocking)",
    "supplya": "Niteon (both connect African merchants and manufacturers with embedded trade financing; Supplya focuses on Lagos/Ogun FMCG supermarkets)",
    "flezpay": "Paycashless (both power physical retail merchant collections in Nigeria, with FLEZPAY adding online store sync and USDC settlement)",

    "talent-nation": "Skilladder (both support technical talent hiring for African employers; Talent Nation trains and embeds AI engineers vs assessment SaaS)",
    "skilladder": "Talent Nation (both screen tech talent for Nigerian/African employers, with Skilladder offering anti-cheat AI assessment software)",
    "peoplepulse": "NONE",

    "zendtrax": "Supplya (both serve Nigerian wholesalers and market traders; Zendtrax focuses on inventory/debt ERP rather than FMCG BNPL)",
    "godash": "Zummey Technologies (both provide local on-demand dispatch delivery in Nigerian cities, with GoDash bundling rides and food as a super app)",
    "zummey-technologies": "GoDash (both operate local urban delivery fleets in Nigeria; Zummey uses electric bicycles for Benin City SME parcels)",

    "adaptive-atelier": "SocialSign (both build digital accessibility solutions for disabled users, via enterprise UX testing vs AI sign-language video overlays)",
    "socialsign": "Adaptive Atelier (both improve digital accessibility for disabled audiences in Africa and globally)",

    "backel": "Come Again Foods (both manufacture Nigerian better-for-you local consumer snacks distributed online and through Lagos retail)",
    "come-again-foods": "Backel (both produce Nigerian nutritious local-crop snacks scaled through e-commerce and retail distribution)",

    "biochar-industrial-group": "AirSmat (both build Nigerian biochar carbon-removal systems; Biochar Industrial Group deploys agro-processor pyrolyzers)",
    "blockops": "NONE",
    "aeon": "NONE",
    "terra-industries": "Navidyn (both locally engineer autonomous Nigerian security/inspection hardware with AI software, covering land/air drones vs subsea ROVs)",
    "drych-digital": "TESA Global Solutions (both offer startup branding and digital creative services in Nigeria, with Drych specializing in low-carbon web builds)",
    "navidyn": "Terra Industries (both build locally manufactured autonomous Nigerian inspection hardware paired with AI perception software)",
    "kadosh-mechatronics": "Smartel Agritech (both engineer Nigerian agricultural IoT hardware, alongside Kadosh's broader custom mechatronics prototyping)",
    "vantrace": "NONE",
    "all-arbitrates": "NONE",
    "vhorde": "AUI BRAND (both build deep-tech Nigerian hardware touching medical and assistive applications, alongside Vhorde's inverters)",
    "proc360": "Cutstruct Technology Limited (both digitize B2B procurement governance and supplier workflows, targeting general enterprises vs construction)",
    "brimble": "Udu Technologies (both provide Nigerian cloud infrastructure for developers and AI workloads; Brimble focuses on app/agent PaaS)",
    "cutstruct-technology-limited": "Proc360 (both automate B2B supplier procurement and spend oversight, specialized for Nigerian real estate construction)",
    "sewpro": "NONE",
    "sparklean-station-nigeria": "NONE",
}

CORE_DEDUP_EXCLUSIONS = {
    "sproutly": "Same core product and customer as higher-ranked Acceede (K-12 school management billing + parent tuition installment BNPL; Acceede need_score=7 vs Sproutly need_score=6).",
    "electrify-microgrid-limited": "Same core product and customer as higher-ranked Magnificent Catalytic Inclusions Limited (InfraCredit/UK-CFBF-backed rural Nigerian solar mini-grid developer; MCI funding_date=2026-11-20 vs Electrify 2026-11-10).",
    "useazza": "Same core product and customer as Jumpa (WhatsApp/chat-native AI stablecoin-to-NGN payment agent; same tier C, need_score=4, funding_date=2026-07-24; plus FinTech cap at 8).",
}


def escape_csv(val) -> str:
    s = "" if val is None else str(val)
    if any(ch in s for ch in [",", '"', "\n", "\r"]):
        return '"' + s.replace('"', '""') + '"'
    return s


def format_ig_post_for_csv(p) -> str:
    if not p or p == "NOT_FOUND":
        return "NOT_FOUND"
    if not isinstance(p, dict):
        return str(p)
    url_part = f" | {p['url']}" if p.get("url") else ""
    return f"{p['type']} | {p['raw_timestamp_text']} | {p['absolute_date']}{url_part}"


def write_master_csv(rows: list[dict], out_path: Path) -> None:
    lines = [",".join(MASTER_COLUMNS)]
    for r in rows:
        cols = []
        for col in MASTER_COLUMNS:
            if col in ("ig_post_1", "ig_post_2", "ig_post_3", "ig_post_4", "ig_post_5"):
                cols.append(escape_csv(format_ig_post_for_csv(r.get(col))))
            else:
                cols.append(escape_csv(r.get(col)))
        lines.append(",".join(cols))
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    master_json_path = ROOT / "startups_master.json"
    master_csv_path = ROOT / "startups_master.csv"

    all_audited = json.loads(master_json_path.read_text(encoding="utf-8"))
    assert len(all_audited) == 121, f"Expected 121 Phase 4 audited rows, got {len(all_audited)}"

    # 1. Preserve full 121-row audited dataset in evidence/phase4/
    p4_backup_json = ROOT / "evidence" / "phase4" / "startups_audited_all.json"
    p4_backup_csv = ROOT / "evidence" / "phase4" / "startups_audited_all.csv"
    p4_backup_json.write_text(json.dumps(all_audited, indent=2) + "\n", encoding="utf-8")
    write_master_csv(all_audited, p4_backup_csv)

    # 2. Filter qualified rows and sort strictly by Phase 5 criteria
    qual = [dict(r) for r in all_audited if r.get("qualified") is True]
    assert len(qual) == 100, f"Expected 100 qualified rows, got {len(qual)}"

    qual.sort(key=lambda r: r["slug"])
    qual.sort(key=lambda r: r.get("funding_date", ""), reverse=True)
    qual.sort(key=lambda r: int(r.get("need_score", 0)), reverse=True)
    qual.sort(key=lambda r: {"A": 0, "B": 1, "C": 2, "D": 3}.get(r.get("tier", ""), 9))

    selected: list[dict] = []
    excluded: list[dict] = []
    industry_counts: Counter[str] = Counter()

    for r in qual:
        slug = r["slug"]
        if slug not in INDUSTRY_MAP:
            raise KeyError(f"Missing INDUSTRY_MAP entry for {slug}")
        norm_ind = INDUSTRY_MAP[slug]
        primary_ind = norm_ind.split(" / ")[0].strip()

        if slug in CORE_DEDUP_EXCLUSIONS:
            excluded.append({
                "slug": slug,
                "name": r["name"],
                "tier": r["tier"],
                "need_score": r["need_score"],
                "funding_date": r["funding_date"],
                "primary_industry": primary_ind,
                "exclusion_type": "CORE_PRODUCT_CUSTOMER_DUPLICATE",
                "reason": CORE_DEDUP_EXCLUSIONS[slug],
            })
            continue

        if industry_counts[primary_ind] >= 8:
            excluded.append({
                "slug": slug,
                "name": r["name"],
                "tier": r["tier"],
                "need_score": r["need_score"],
                "funding_date": r["funding_date"],
                "primary_industry": primary_ind,
                "exclusion_type": "INDUSTRY_CAP_8",
                "reason": f"Excluded by Phase 5 max-8-per-industry cap in {primary_ind} (rank exceeded top 8).",
            })
            continue

        if slug not in CLOSEST_OVERLAP_82:
            raise KeyError(f"Missing CLOSEST_OVERLAP_82 entry for {slug}")

        r["industry"] = norm_ind
        r["closest_overlap"] = CLOSEST_OVERLAP_82[slug]
        selected.append(r)
        industry_counts[primary_ind] += 1

    # Verify invariants
    assert len(selected) == 82, f"Expected 82 selected rows, got {len(selected)}"
    assert len(excluded) == 18, f"Expected 18 excluded rows, got {len(excluded)}"
    assert max(industry_counts.values()) <= 8, f"Industry cap violated: {industry_counts}"
    kept_names = {r["name"] for r in selected}
    for r in selected:
        co = r["closest_overlap"]
        assert co and co != "TBD_PHASE_5", f"Unfilled closest_overlap on {r['slug']}"
        assert (r.get("unique_offer") or "").strip(), f"Empty unique_offer on {r['slug']}"
        assert (r.get("pitch_hook") or "").strip(), f"Empty pitch_hook on {r['slug']}"
        if co != "NONE":
            peer_name = co.split(" (")[0].strip()
            assert peer_name in kept_names, f"closest_overlap peer '{peer_name}' on {r['slug']} is not in final 82!"

    # Write final 82-row startups_master.json and startups_master.csv
    master_json_path.write_text(json.dumps(selected, indent=2) + "\n", encoding="utf-8")
    write_master_csv(selected, master_csv_path)

    # Write Phase 5 selection summary
    p5_dir = ROOT / "evidence" / "phase5"
    p5_dir.mkdir(parents=True, exist_ok=True)
    tier_counts = dict(Counter(r["tier"] for r in selected))
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_audited_rows": len(all_audited),
        "qualified_rows": len(qual),
        "unqualified_rows": len(all_audited) - len(qual),
        "final_selected_rows": len(selected),
        "excluded_qualified_rows": len(excluded),
        "rule_12_applied": "Fewer than 100 startups (82) passed Phase 5 uniqueness and <=8/industry rules; list not padded per PROMPT.md Rule 12.",
        "tier_breakdown": {k: tier_counts.get(k, 0) for k in ("A", "B", "C", "D")},
        "industry_breakdown": dict(sorted(industry_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        "selected_slugs": [r["slug"] for r in selected],
        "excluded": excluded,
    }
    (p5_dir / "phase5_selection_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Update both state/progress.json and root progress.json
    now_iso = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    for ppath in (ROOT / "state" / "progress.json", ROOT / "progress.json"):
        p = json.loads(ppath.read_text(encoding="utf-8"))
        p["phase"] = "PHASE_5"
        p["phase_status"] = "COMPLETED"
        p["counts"]["qualified"] = len(qual)
        p["counts"]["final_selected"] = len(selected)
        p["counts"]["phase5_excluded"] = len(excluded)
        p["current"] = {"slug": None, "step": None, "open_session_ids": []}
        p["next_action"] = "Proceed to Phase 6: 15-row random verification sample, script-computed run_log.jsonl tool receipt, and FINAL_REPORT.md"
        p["last_updated"] = now_iso
        ppath.write_text(json.dumps(p, indent=2) + "\n", encoding="utf-8")

    print(f"Phase 5 complete: {len(selected)} selected ({summary['tier_breakdown']}), {len(excluded)} excluded, {len(industry_counts)} industries (max={max(industry_counts.values())}).")


if __name__ == "__main__":
    main()
