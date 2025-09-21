# app.py - Deterministic demo profiles for dropdown companies + flexible input
# Phase 1 (no LLM). Dropdown (20 companies) + free text + optional website URL.

import streamlit as st
from datetime import datetime
import random
import uuid
import html

st.set_page_config(page_title="Credit Risk — Executive Dossier", layout="wide")

# --- styles ---
st.markdown("""
<style>
body { background:#f6f9fc; }
.header { font-size:28px; font-weight:700; margin-bottom:6px; color:#0f172a; }
.sub { color:#ef4444; font-weight:600; margin-bottom:8px; }
.ribbon { height:14px; border-radius:8px; background: linear-gradient(90deg,#22c55e 0%, #f59e0b 45%, #f97316 70%, #ef4444 90%); margin-bottom:12px; }
.card { background:white; border-radius:8px; padding:18px; box-shadow: 0 4px 14px rgba(2,6,23,0.06); }
.left-input { padding:10px; }
.company-badge { width:72px; height:72px; border-radius:50%; background:#2563eb; color:white; display:inline-flex; align-items:center; justify-content:center; font-weight:700; font-size:24px; margin-right:12px; }
.summary-table, .evidence-table { width:100%; border-collapse:collapse; }
.summary-table td { padding:8px 10px; border-bottom:1px solid #f1f5f9; vertical-align:top; }
.summary-label { color:#475569; width:30%; font-weight:600; }
.summary-value { color:#0f172a; font-weight:600; }
.evidence-table th, .evidence-table td { padding:8px 10px; border-bottom:1px solid #f1f5f9; text-align:left; font-size:14px; }
.evidence-table th { color:#475569; font-weight:700; }
.small-muted { color:#64748b; font-size:12px; }
.table-scroll { max-height:420px; overflow:auto; }
.driver-chip { display:inline-block; padding:6px 10px; margin:6px 6px 6px 0; border-radius:999px; background:#fff7ed; color:#92400e; font-weight:700; border:1px solid #ffd8a8; font-size:13px; }
.decision { margin-top:12px; display:flex; gap:8px; }
.audit-log { font-size:13px; color:#334155; margin-top:8px; }
.footer { color:#475569; font-size:13px; margin-top:14px; }
</style>
""", unsafe_allow_html=True)

# --- session state ---
if "last_run" not in st.session_state:
    st.session_state.last_run = None
if "audit" not in st.session_state:
    st.session_state.audit = []

CURRENT_USER = "demo_user"

# --- deterministic demo profiles for dropdown companies ---
# (Replace or tune these numbers/descriptions as you prefer; used only for dropdown entries)
DEMO_PROFILES = {
    "Persistent Systems Ltd": {
        "description": ("Persistent Systems is an IT services company focusing on digital engineering, cloud and data solutions. "
                        "It serves enterprise clients across financial services, healthcare, and technology sectors with a strong delivery center presence."),
        "sector": "IT Services",
        "employees": 6000,
        "turnover_cr": 2500,
        "profit_margin_pct": 15,
        "hq": "Pune",
        "registry": {"CIN": "U12345PN1990PLC012345", "incorporation_year": 1990, "hq_city": "Pune", "confidence": 98}
    },
    "Sonata Software Ltd": {
        "description": ("Sonata Software provides IT services and product engineering, with a focus on retail, manufacturing and travel industries. "
                        "It operates globally with several delivery hubs and partner ecosystems."),
        "sector": "IT Services",
        "employees": 3500,
        "turnover_cr": 1200,
        "profit_margin_pct": 10,
        "hq": "Bengaluru",
        "registry": {"CIN": "U22334KA1990PLC056789", "incorporation_year": 1990, "hq_city": "Bengaluru", "confidence": 96}
    },
    "Coforge Ltd": {
        "description": ("Coforge (IT solutions) delivers digital services and SaaS offerings to travel, insurance, and banking clients. "
                        "It emphasizes industry-specific platforms and managed services."),
        "sector": "IT Services",
        "employees": 8000,
        "turnover_cr": 2200,
        "profit_margin_pct": 12,
        "hq": "Noida",
        "registry": {"CIN": "U98765UP1990PLC098765", "incorporation_year": 1990, "hq_city": "Noida", "confidence": 97}
    },
    "Happiest Minds Technologies Ltd": {
        "description": ("Happiest Minds is a digital transformation and IT services firm working across cloud, analytics and cybersecurity. "
                        "Known for mid-market enterprise projects and partnerships with cloud providers."),
        "sector": "IT Services",
        "employees": 4200,
        "turnover_cr": 800,
        "profit_margin_pct": 8,
        "hq": "Bengaluru",
        "registry": {"CIN": "U11122KA2011PLC001234", "incorporation_year": 2011, "hq_city": "Bengaluru", "confidence": 96}
    },
    "Birlasoft Ltd": {
        "description": ("Birlasoft provides enterprise IT services focused on ERP, digital consulting and industry solutions. "
                        "It has a mix of domestic and global customers with long-term engagements."),
        "sector": "IT Services",
        "employees": 5200,
        "turnover_cr": 900,
        "profit_margin_pct": 7,
        "hq": "Pune",
        "registry": {"CIN": "U55544PN1999PLC004321", "incorporation_year": 1999, "hq_city": "Pune", "confidence": 95}
    },
    "Affle (India) Ltd": {
        "description": ("Affle operates mobile-first advertising and marketing technology platforms that enable consumer acquisitions and analytics. "
                        "It focuses on performance-based marketing and ad tech solutions."),
        "sector": "AdTech",
        "employees": 700,
        "turnover_cr": 180,
        "profit_margin_pct": 18,
        "hq": "Mumbai",
        "registry": {"CIN": "U67890MH2010PLC009876", "incorporation_year": 2010, "hq_city": "Mumbai", "confidence": 95}
    },
    "Intellect Design Arena Ltd": {
        "description": ("Intellect provides SaaS platforms for banking and insurance, specializing in core banking, payments and treasury solutions."),
        "sector": "FinTech",
        "employees": 3200,
        "turnover_cr": 650,
        "profit_margin_pct": 9,
        "hq": "Chennai",
        "registry": {"CIN": "U33322TN1998PLC003333", "incorporation_year": 1998, "hq_city": "Chennai", "confidence": 96}
    },
    "Tanla Platforms Ltd": {
        "description": ("Tanla is a cloud communications company specializing in messaging platforms and communication APIs for enterprises."),
        "sector": "Communications",
        "employees": 2100,
        "turnover_cr": 420,
        "profit_margin_pct": 6,
        "hq": "Hyderabad",
        "registry": {"CIN": "U44455TG1995PLC005555", "incorporation_year": 1995, "hq_city": "Hyderabad", "confidence": 95}
    },
    "Mastek Ltd": {
        "description": ("Mastek is a digital engineering and cloud services firm focusing on government and enterprise digital transformation projects."),
        "sector": "IT Services",
        "employees": 1800,
        "turnover_cr": 360,
        "profit_margin_pct": 8,
        "hq": "Mumbai",
        "registry": {"CIN": "U22211MH1990PLC002211", "incorporation_year": 1990, "hq_city": "Mumbai", "confidence": 95}
    },
    "Subex Ltd": {
        "description": ("Subex delivers analytics and SaaS products to telecom operators for fraud, revenue assurance and network analytics."),
        "sector": "Telecom Software",
        "employees": 450,
        "turnover_cr": 90,
        "profit_margin_pct": 2,
        "hq": "Bengaluru",
        "registry": {"CIN": "U11133KA1995PLC001111", "incorporation_year": 1995, "hq_city": "Bengaluru", "confidence": 94}
    },
    # Private / startups (demo)
    "InMobi Pvt Ltd": {
        "description": ("InMobi is a mobile advertising and discovery platform serving app developers and advertisers worldwide, "
                        "with programmatic ad solutions and analytics."),
        "sector": "AdTech",
        "employees": 1200,
        "turnover_cr": 210,
        "profit_margin_pct": 10,
        "hq": "Bengaluru",
        "registry": {"CIN": "U99988KA2007PTC009999", "incorporation_year": 2007, "hq_city": "Bengaluru", "confidence": 94}
    },
    "Freshworks Pvt Ltd": {
        "description": ("Freshworks provides customer engagement and CRM software for SMBs and enterprises, focusing on easy-to-use SaaS products."),
        "sector": "SaaS",
        "employees": 3000,
        "turnover_cr": 520,
        "profit_margin_pct": 5,
        "hq": "Chennai",
        "registry": {"CIN": "U88877TN2010PTC008888", "incorporation_year": 2010, "hq_city": "Chennai", "confidence": 92}
    },
    "BrowserStack Pvt Ltd": {
        "description": ("BrowserStack offers cloud-based cross-browser testing infrastructure for developers and QA teams to test web and mobile apps."),
        "sector": "DevTools",
        "employees": 1500,
        "turnover_cr": 260,
        "profit_margin_pct": 12,
        "hq": "Mumbai",
        "registry": {"CIN": "U77766MH2011PTC007777", "incorporation_year": 2011, "hq_city": "Mumbai", "confidence": 93}
    },
    "Razorpay Pvt Ltd": {
        "description": ("Razorpay is a payments and financial services platform offering payment gateway, payouts and lending services to merchants."),
        "sector": "FinTech",
        "employees": 2000,
        "turnover_cr": 350,
        "profit_margin_pct": -2,
        "hq": "Bengaluru",
        "registry": {"CIN": "U66655KA2014PTC006666", "incorporation_year": 2014, "hq_city": "Bengaluru", "confidence": 92}
    },
    "Zerodha Broking Pvt Ltd": {
        "description": ("Zerodha is a discount brokerage platform providing online trading and investment services to retail customers at scale."),
        "sector": "FinTech",
        "employees": 1200,
        "turnover_cr": 480,
        "profit_margin_pct": 20,
        "hq": "Bengaluru",
        "registry": {"CIN": "U55544KA2010PTC005555", "incorporation_year": 2010, "hq_city": "Bengaluru", "confidence": 94}
    },
    "Delhivery Pvt Ltd": {
        "description": ("Delhivery is a logistics and supply chain services provider offering parcel, freight and express services across India."),
        "sector": "Logistics",
        "employees": 7000,
        "turnover_cr": 1500,
        "profit_margin_pct": -1,
        "hq": "Gurgaon",
        "registry": {"CIN": "U44433HR2011PTC004444", "incorporation_year": 2011, "hq_city": "Gurgaon", "confidence": 93}
    },
    "Lenskart Pvt Ltd": {
        "description": ("Lenskart is an omnichannel eyewear retailer combining e-commerce with offline stores and private label manufacturing."),
        "sector": "Retail",
        "employees": 3500,
        "turnover_cr": 420,
        "profit_margin_pct": -3,
        "hq": "Noida",
        "registry": {"CIN": "U33322UP2009PTC003333", "incorporation_year": 2009, "hq_city": "Noida", "confidence": 92}
    },
    "Ola Electric Pvt Ltd": {
        "description": ("Ola Electric develops electric mobility solutions, battery systems and e-scooters targeting mass adoption in urban markets."),
        "sector": "EV",
        "employees": 1300,
        "turnover_cr": 180,
        "profit_margin_pct": -5,
        "hq": "Bengaluru",
        "registry": {"CIN": "U22211KA2017PTC002211", "incorporation_year": 2017, "hq_city": "Bengaluru", "confidence": 90}
    },
    "Pine Labs Pvt Ltd": {
        "description": ("Pine Labs provides merchant commerce platforms, POS terminals and payment acceptance solutions across retail and e-commerce."),
        "sector": "FinTech",
        "employees": 2200,
        "turnover_cr": 720,
        "profit_margin_pct": 6,
        "hq": "Noida",
        "registry": {"CIN": "U11100UK2010PTC001110", "incorporation_year": 2010, "hq_city": "Noida", "confidence": 93}
    },
    "Dailyhunt Pvt Ltd": {
        "description": ("Dailyhunt is a news and content aggregator focusing on vernacular languages and personalized content discovery."),
        "sector": "Media",
        "employees": 800,
        "turnover_cr": 120,
        "profit_margin_pct": 4,
        "hq": "Bengaluru",
        "registry": {"CIN": "U00099KA2012PTC000999", "incorporation_year": 2012, "hq_city": "Bengaluru", "confidence": 92}
    }
}

# --- fallback mocks for free text / unknown companies ---
def now_ts():
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

def mock_registry_lookup(name):
    # lightweight fallback for free-text companies (keeps phase1 behavior)
    if any(t in name for t in ("Pvt", "Ltd", "Solutions", "Corp")):
        return {"CIN": "U" + str(random.randint(10**6, 10**9)),
                "status": "Active", "incorporation_year": random.choice([2012, 2016, 2019]),
                "hq_city": random.choice(["Bangalore","Mumbai","Chennai"]), "confidence": 85, "ts": now_ts()}
    return None

def mock_public_profile(name):
    sectors = ["IT Services", "Manufacturing", "Retail", "Finance", "Logistics"]
    sector = random.choice(sectors)
    if "Global" in name:
        size = "Large"
        employees = random.randint(1000, 8000)
        turnover = random.randint(500, 4000)
    elif "Solutions" in name or "Tech" in name:
        size = "Mid-sized"
        employees = random.randint(80, 450)
        turnover = random.randint(20, 500)
    else:
        size = "Small"
        employees = random.randint(10, 80)
        turnover = random.randint(1, 20)
    profit = random.choice([-4, 0, 3, 7, 12])
    desc = (f"{name} is a {size.lower()} {sector.lower()} company with a focus on domain-specific services and products. "
            "This is a simulated profile for demo purposes.")
    return {"description": desc, "sector": sector, "employees": employees, "turnover_cr": turnover,
            "profit_margin_pct": profit, "confidence": 75, "ts": now_ts()}

# --- evidence builder & scoring (same as before, but uses deterministic demo profiles when available) ---
def build_evidence(profile, registry, pub, sources):
    evid = []
    t = now_ts()
    i = 1
    if registry:
        evid.append({"id": f"E{i}", "type":"Registry record", "value": f"CIN: {registry['CIN']} — Status: {registry.get('status','Active')}", "source":"Government registry", "conf": registry.get("confidence",90), "ts": registry.get("ts", t)}); i+=1
        evid.append({"id": f"E{i}", "type":"Incorporation", "value": f"{registry.get('incorporation_year','N/A')} — {registry.get('hq_city','N/A')}", "source":"Government registry", "conf": registry.get("confidence",90), "ts": registry.get("ts", t)}); i+=1
    if pub:
        evid.append({"id": f"E{i}", "type":"Company brief", "value": pub.get("description",""), "source":"Public web", "conf": pub.get("confidence",80), "ts": pub.get("ts", t)}); i+=1
        evid.append({"id": f"E{i}", "type":"Turnover", "value": f"₹{pub.get('turnover_cr','N/A')} Cr", "source":"Public web", "conf": pub.get("confidence",80), "ts": pub.get("ts", t)}); i+=1
        evid.append({"id": f"E{i}", "type":"Employees", "value": f"~{pub.get('employees','N/A')}", "source":"Public web", "conf": pub.get("confidence",80), "ts": pub.get("ts", t)}); i+=1
        evid.append({"id": f"E{i}", "type":"Profit margin", "value": f"{pub.get('profit_margin_pct','N/A')}%", "source":"Public web", "conf": pub.get("confidence",80), "ts": pub.get("ts", t)}); i+=1
    if random.random() < 0.18:
        evid.append({"id": f"E{i}", "type":"News - negative", "value":"Court notice: supplier dispute (headline)", "source":"News", "conf":78, "ts":t}); i+=1
    if not sources.get("public_web") and not sources.get("gov"):
        evid.append({"id": f"E{i}", "type":"Source", "value":"No sources selected", "source":"UI", "conf":50, "ts":t})
    return evid

def compute_risk(profile, evid):
    base = 50
    drivers = []
    map_drv = {}
    pm = profile.get("profit_margin_pct")
    if pm is not None and pm < 0:
        base -= 20
        drivers.append("Negative profit margin")
        map_drv["Negative profit margin"] = [e["id"] for e in evid if e["type"]=="Profit margin"]
    turnover = profile.get("turnover_cr")
    if turnover and turnover > 200:
        base += 15
        drivers.append("High turnover")
        map_drv["High turnover"] = [e["id"] for e in evid if e["type"]=="Turnover"]
    emp = profile.get("employees")
    if emp and emp > 300:
        base += 10
        drivers.append("Large employee count")
        map_drv["Large employee count"] = [e["id"] for e in evid if e["type"]=="Employees"]
    reg_conf = profile.get("registry_confidence", 100)
    if reg_conf < 85:
        base -= 15
        drivers.append("Low registry match confidence")
        map_drv["Low registry match confidence"] = [e["id"] for e in evid if e["type"]=="Registry record"]
    news = [e for e in evid if e["type"]=="News - negative"]
    if news:
        base -= 10
        drivers.append("Recent negative news")
        map_drv["Recent negative news"] = [e["id"] for e in news]
    score = max(0, min(100, base))
    tier = "Low Risk" if score>=75 else ("Medium Risk" if score>=60 else "High Risk")
    if not drivers:
        drivers = ["Stable financial profile"]
        map_drv["Stable financial profile"] = []
    return {"score":score, "tier":tier, "drivers":drivers, "map":map_drv}

# --- layout ---
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<div class="header">Credit risk assessment</div>', unsafe_allow_html=True)
st.markdown('<div class="sub">Risk health colour code</div>', unsafe_allow_html=True)
st.markdown('<div class="ribbon"></div>', unsafe_allow_html=True)

col1, col2 = st.columns([1,3])

# input panel: dropdown + free text + optional url
with col1:
    st.markdown('<div class="card left-input">', unsafe_allow_html=True)
    st.write("**Input**")
    company_list = list(DEMO_PROFILES.keys())
    st.markdown("Pick from demo list (optional)")
    company_dropdown = st.selectbox("", [""] + company_list)
    st.markdown("Or type company name")
    company_text = st.text_input("", placeholder="e.g., BrightTech Solutions Pvt Ltd")
    st.markdown("Company website (optional)")
    company_url = st.text_input("", placeholder="https://example.com")
    st.markdown("**Sources**")
    public_web = st.checkbox("Public web", value=True)
    gov = st.checkbox("Government registries", value=True)

    # selection priority: dropdown > typed
    if company_dropdown:
        selected_company = company_dropdown
    elif company_text and company_text.strip():
        selected_company = company_text.strip()
    else:
        selected_company = ""

    run = st.button("Run Check")
    st.markdown('</div>', unsafe_allow_html=True)

# main panel: run and display
with col2:
    st.markdown('<div class="card">', unsafe_allow_html=True)

    if run:
        if not selected_company:
            st.error("Please pick a company from the list or type a company name.")
        else:
            # if selected company is in DEMO_PROFILES, use deterministic data
            if selected_company in DEMO_PROFILES:
                demo = DEMO_PROFILES[selected_company]
                registry = demo.get("registry")
                pub = {
                    "description": demo.get("description"),
                    "sector": demo.get("sector"),
                    "employees": demo.get("employees"),
                    "turnover_cr": demo.get("turnover_cr"),
                    "profit_margin_pct": demo.get("profit_margin_pct"),
                    "confidence": 95,
                    "ts": now_ts()
                }
            else:
                # fallback mocks for user-typed companies
                registry = mock_registry_lookup(selected_company) if gov else None
                pub = mock_public_profile(selected_company) if public_web else None

            profile = {
                "company_name": selected_company,
                "company_url": company_url or None,
                "registry_confidence": registry.get("confidence") if registry else (pub.get("confidence") if pub else 0),
                "sector": pub.get("sector") if pub else None,
                "employees": pub.get("employees") if pub else None,
                "turnover_cr": pub.get("turnover_cr") if pub else None,
                "profit_margin_pct": pub.get("profit_margin_pct") if pub else None,
                "hq": registry.get("hq_city") if registry else (pub.get("hq") if pub else None),
                "run_ts": now_ts()
            }

            evidence = build_evidence(profile, registry, pub, {"public_web": public_web, "gov": gov})
            risk = compute_risk(profile, evidence)
            payload = {"id":str(uuid.uuid4()), "ts": now_ts(), "profile":profile, "evidence":evidence, "risk":risk}
            st.session_state.last_run = payload
            st.success(f"Check complete — Risk {risk['score']}/100 ({risk['tier']})")

    # render summary & evidence side-by-side
    if st.session_state.last_run:
        payload = st.session_state.last_run
        prof = payload["profile"]
        evid = payload["evidence"]
        risk = payload["risk"]

        brief = next((e["value"] for e in evid if e["type"]=="Company brief"), "")
        about_html = html.escape(brief).replace("\n", "<br>") if brief else "No detailed brief available."

        summary_rows = [
            ("Company", prof.get("company_name", "—")),
            ("Sector", prof.get("sector","—")),
            ("Headquarters", prof.get("hq","—")),
            ("Founded", next((e["value"] for e in evid if e["type"]=="Incorporation"), "—")),
            ("Public / Private", "Private" if "Pvt" in prof.get("company_name","") or "Ltd" in prof.get("company_name","") else "Unknown"),
            ("Employees", prof.get("employees","—")),
            ("Turnover (₹ Cr)", prof.get("turnover_cr","—")),
            ("Profit margin", f"{prof.get('profit_margin_pct')}%" if prof.get("profit_margin_pct") is not None else "—"),
            ("Registry match confidence", f"{prof.get('registry_confidence',0)}%"),
            ("Risk score", f"{risk['score']}/100 — {risk['tier']}"),
            ("Recommended action", "Approve 60d" if risk['tier']=='Low Risk' else ("Approve 30d with conditions" if risk['tier']=='Medium Risk' else "Escalate to Risk/Finance")),
            ("Top drivers", ", ".join(risk['drivers']))
        ]

        # Build HTML
        summary_html = "<table class='summary-table'>"
        summary_html += f"<tr><td class='summary-label'>About</td><td class='summary-value'>{about_html}</td></tr>"
        for label, val in summary_rows:
            summary_html += f"<tr><td class='summary-label'>{html.escape(label)}</td><td class='summary-value'>{html.escape(str(val))}</td></tr>"
        summary_html += "</table>"

        evidence_html = "<div class='table-scroll'><table class='evidence-table'><thead><tr><th>#</th><th>Evidence</th><th>Short value</th><th>Source</th><th>Conf</th></tr></thead><tbody>"
        for e in evid:
            short_val = (e['value'][:160] + '...') if len(e['value'])>160 else e['value']
            evidence_html += f"<tr><td>{html.escape(e['id'])}</td><td><b>{html.escape(e['type'])}</b></td><td title='{html.escape(e['value'])}'>{html.escape(short_val)}</td><td class='small-muted'>{html.escape(e['source'])}</td><td>{e['conf']}%</td></tr>"
        evidence_html += "</tbody></table></div>"

        st.markdown(f"""
        <div style="display:flex; gap:18px;">
            <div style="flex:1;">
                <div class="card">
                    {summary_html}
                </div>
            </div>
            <div style="flex:1;">
                <div class="card">
                    <div style="font-weight:700; margin-bottom:8px;">Evidence</div>
                    {evidence_html}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # drivers & decisions
        for d in risk['drivers']:
            st.markdown(f"<span class='driver-chip'>{html.escape(d)}</span>", unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        if c1.button("Approve (60d)"):
            st.session_state.audit.append({"id":payload["id"], "company":prof["company_name"], "decision":"Approve 60d", "user":CURRENT_USER, "ts":now_ts(), "note":""})
            st.success("Decision saved")
        if c2.button("Approve (30d)"):
            st.session_state.audit.append({"id":payload["id"], "company":prof["company_name"], "decision":"Approve 30d", "user":CURRENT_USER, "ts":now_ts(), "note":""})
            st.success("Decision saved")
        if c3.button("Require Conditions"):
            st.session_state.audit.append({"id":payload["id"], "company":prof["company_name"], "decision":"Require Conditions", "user":CURRENT_USER, "ts":now_ts(), "note":""})
            st.success("Decision saved")
        if c4.button("Reject"):
            st.session_state.audit.append({"id":payload["id"], "company":prof["company_name"], "decision":"Reject", "user":CURRENT_USER, "ts":now_ts(), "note":""})
            st.success("Decision saved")

        note = st.text_area("Add note (optional)")
        if st.button("Attach note to last decision"):
            if st.session_state.audit:
                st.session_state.audit[-1]["note"] = note
                st.success("Note saved")
            else:
                st.info("No decision recorded yet")

        st.markdown("<div class='audit-log'><b>Audit log:</b></div>", unsafe_allow_html=True)
        for a in reversed(st.session_state.audit[-6:]):
            st.markdown(f"- [{a['ts']}] {a['user']} → **{a['decision']}** for **{a['company']}** " + (f"• Note: {html.escape(a['note'])}" if a.get("note") else ""), unsafe_allow_html=True)

    st.markdown('<div class="footer">Phase 1: deterministic demo data for dropdown; fallback mocks for typed input. Phase 2: add real registries/news connectors & PDF export.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
