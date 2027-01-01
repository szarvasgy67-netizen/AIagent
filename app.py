import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="AI Agent Valóság-kalkulátor (TCO & ROI)",
    page_icon="🤖",
    layout="wide"
)

COUNTRIES = {
    "🇭🇺 Magyarország": {
        "currency_note": "Magyar szuperbruttó (~13% szochó) 2026-27-es adatok alapján (344 Ft/USD)",
        "salaries": {
            "Junior / Medior Szoftverfejlesztő": 4400,
            "Szenior AI Mérnök / Rendszertervező": 7200,
            "1. Szintű Ügyfélszolgálat (Support)": 2100,
            "Adminisztráció / Adatelemzés": 2600
        },
        "layoff_factor": 0.65,
        "freeze_factor": 1.10,
        "culture_title": "Közép-európai árérzékeny modell (Magyarország)",
        "culture_desc": "Mivel a magyar bérek alacsonyabbak a nyugat-európainál, a dráguló AI-költségek hamar elérik a megtérülési határt. A cégek ritkán rúgnak ki tömegesen emiatt; inkább nem vesznek fel új juniorokat, és a meglévő csapattal végeztetnek több munkát.",
        "context_note": "Magyarországon a nyugatihoz képest alacsonyabb bérek miatt a 2027-2028-as AI-áremelések drasztikusan összeszűkítik a vállalati megtakarítást."
    },
    "🇩🇪 Németország": {
        "currency_note": "Német teljes munkáltatói költség (~21% munkáltatói járulék)",
        "salaries": {
            "Junior / Medior Szoftverfejlesztő": 6500,
            "Szenior AI Mérnök / Rendszertervező": 10500,
            "1. Szintű Ügyfélszolgálat (Support)": 3400,
            "Adminisztráció / Adatelemzés": 4200
        },
        "layoff_factor": 0.45,
        "freeze_factor": 1.30,
        "culture_title": "Erős munkajogi védelem és Üzemi Tanács (Németország)",
        "culture_desc": "A német munkajog (Kündigungsschutz) és az üzemi tanácsok (Betriebsrat) miatt az AI miatti közvetlen kirúgás rendkívül drága és lassú. A cégek szinte kizárólag létszámstoppal, nyugdíjazással és belső átképzéssel alkalmazkodnak.",
        "context_note": "Németországban az erős munkajogi védelem és a magas szuperbruttó miatt az AI-t elsősorban létszámstopra és a szakemberhiány pótlására használják."
    },
    "🇸🇪 Svédország": {
        "currency_note": "Svéd teljes munkáltatói költség (~31.4% arbetsgivaravgifter járulék)",
        "salaries": {
            "Junior / Medior Szoftverfejlesztő": 6300,
            "Szenior AI Mérnök / Rendszertervező": 9800,
            "1. Szintű Ügyfélszolgálat (Support)": 3600,
            "Adminisztráció / Adatelemzés": 4300
        },
        "layoff_factor": 0.40,
        "freeze_factor": 1.25,
        "culture_title": "Skandináv konszenzus és állami átképzés (Svédország)",
        "culture_desc": "Svédországban a 90% feletti szakszervezeti lefedettség és a 'Trygghetsråden' (állami-vállalati átképzési alapok) miatt a cégek nem utcára teszik az embereket, hanem magasabb hozzáadott értékű munkakörökbe képzik át őket, miközben az AI átveszi a rutint.",
        "context_note": "Svédországban a magas munkáltatói járulékok miatt vonzó az automatizáció, de a skandináv munkakultúra az átképzést (reskilling) preferálja a leépítéssel szemben."
    },
    "🇳🇱 Hollandia": {
        "currency_note": "Holland teljes munkáltatói költség (vakációpénzzel és járulékokkal)",
        "salaries": {
            "Junior / Medior Szoftverfejlesztő": 6800,
            "Szenior AI Mérnök / Rendszertervező": 11200,
            "1. Szintű Ügyfélszolgálat (Support)": 3500,
            "Adminisztráció / Adatelemzés": 4400
        },
        "layoff_factor": 0.60,
        "freeze_factor": 1.15,
        "culture_title": "Rugalmas nyugat-európai hibrid modell (Hollandia)",
        "culture_desc": "Hollandiában a határozott idejű szerződések és a külsős tanácsadók (ZZP) leépítésével rugalmasan csökkentik a létszámot, míg a belső állományt megtartják és AI-eszközökkel turbózzák fel.",
        "context_note": "Hollandiában a magas bérköltség és az angol nyelvű munkakörnyezet miatt gyors az AI-adaptáció, de a komplex rendszereknél itt is a szenior mérnökök a szűk keresztmetszet."
    },
    "🇺🇸 USA (Tech / Átlag)": {
        "currency_note": "Amerikai teljes bérköltség (juttatásokkal, egészségbiztosítással)",
        "salaries": {
            "Junior / Medior Szoftverfejlesztő": 10500,
            "Szenior AI Mérnök / Rendszertervező": 18500,
            "1. Szintű Ügyfélszolgálat (Support)": 4500,
            "Adminisztráció / Adatelemzés": 5800
        },
        "layoff_factor": 1.45,
        "freeze_factor": 0.90,
        "culture_title": "'At-Will' azonnali elbocsátás és tőzsdei nyomás (USA)",
        "culture_desc": "Az USA-ban nincs felmondási védelem ('at-will employment'), a bérköltségek pedig extrém magasak. A tőzsdei cégek a negyedéves profitcélok miatt azonnal leépítenek, ha az AI papíron megtakarítást ígér - majd 1-2 év múlva csendben visszavesznek mérnököket a hibák javítására.",
        "context_note": "Az USA-ban olyan magasak a fejlesztői bérek, hogy még egy havi $800-$1200-os AI agent is töredéke a munkabérnek - ezért indul innen a globális pánik."
    }
}

ROLES = {
    "Junior / Medior Szoftverfejlesztő": {
        "net_sub_low": 0.15,
        "net_sub_med": 0.30,
        "net_sub_high": 0.45,
        "sub_uncertainty": 0.12,
        "supervision_ratio": 0.20,
        "daily_api_tokens_m": 16.0,
        "panic_claim": "90% (Teljes kiváltás 6 hónapon belül)"
    },
    "Szenior AI Mérnök / Rendszertervező": {
        "net_sub_low": 0.10,
        "net_sub_med": 0.20,
        "net_sub_high": 0.30,
        "sub_uncertainty": 0.10,
        "supervision_ratio": 0.15,
        "daily_api_tokens_m": 22.0,
        "panic_claim": "70% (Önmagát fejlesztő AI)"
    },
    "1. Szintű Ügyfélszolgálat (Support)": {
        "net_sub_low": 0.30,
        "net_sub_med": 0.50,
        "net_sub_high": 0.65,
        "sub_uncertainty": 0.15,
        "supervision_ratio": 0.15,
        "daily_api_tokens_m": 8.0,
        "panic_claim": "100% (Azonnali leépítés)"
    },
    "Adminisztráció / Adatelemzés": {
        "net_sub_low": 0.25,
        "net_sub_med": 0.40,
        "net_sub_high": 0.55,
        "sub_uncertainty": 0.15,
        "supervision_ratio": 0.18,
        "daily_api_tokens_m": 10.0,
        "panic_claim": "85% (Teljes automatizáció)"
    }
}

st.sidebar.header("🌍 Ország és Munkakör")
selected_country = st.sidebar.selectbox("Válassz országot:", list(COUNTRIES.keys()))
country_data = COUNTRIES[selected_country]

selected_role = st.sidebar.selectbox("Válassz munkakört:", list(ROLES.keys()))
role_data = ROLES[selected_role]

default_salary = country_data["salaries"][selected_role]
monthly_salary = st.sidebar.number_input(
    f"Teljes havi munkáltatói bérköltség ({selected_country}, USD):",
    min_value=800, max_value=35000, value=default_salary, step=200,
    help=country_data["currency_note"]
)

workdays = st.sidebar.slider("Munkanapok száma havonta:", 15, 25, 21)

intensity = st.sidebar.select_slider(
    "Agent használati intenzitás:",
    options=["Alacsony (Napi 1-2 óra)", "Átlagos (Napi 4 óra)", "Csúcsra járatott (Napi 8+ óra)"],
    value="Csúcsra járatott (Napi 8+ óra)"
)

st.sidebar.markdown("---")
st.sidebar.subheader("📈 Piaci Fázis & Időhorizont")
market_phase = st.sidebar.radio(
    "Válassz piaci időszakot:",
    [
        "1. Jelenlegi beetetési periódus (2025-2027)",
        "2. Uber/Netflix fordulat (2027 vége - 2028: Áremelés)",
        "3. AWS érett fázis (2029+: Vállalati skála)"
    ],
    index=0
)

show_confidence = st.sidebar.checkbox("Hibahatárok (Konfidencia-sáv) megjelenítése", value=True)

intensity_map = {
    "Alacsony (Napi 1-2 óra)": {"mult": 0.4, "sub_price": 20, "net_sub": role_data["net_sub_low"], "train_share": 40},
    "Átlagos (Napi 4 óra)": {"mult": 1.0, "sub_price": 100, "net_sub": role_data["net_sub_med"], "train_share": 80},
    "Csúcsra járatott (Napi 8+ óra)": {"mult": 2.6, "sub_price": 200, "net_sub": role_data["net_sub_high"], "train_share": 140}
}
params = intensity_map[intensity]

monthly_tokens_m = role_data["daily_api_tokens_m"] * workdays * params["mult"]
effective_api_value = monthly_tokens_m * 2.60

chip_efficiency = 0.65 if "3. AWS" in market_phase else 1.0
energy_cost = monthly_tokens_m * 0.09 * chip_efficiency
hardware_inference_cost = ((effective_api_value * 0.22) - energy_cost) * chip_efficiency
training_amortization = params["train_share"] * chip_efficiency

true_anthropic_cost = energy_cost + hardware_inference_cost + training_amortization
cost_error_margin = (energy_cost + hardware_inference_cost) * 0.15 + (training_amortization * 0.35)

if "1. Jelenlegi" in market_phase:
    customer_price = params["sub_price"]
    price_label = "Tényadat: Jelenlegi dotált díj"
    price_uncertainty = 0.0
elif "2. Uber/Netflix" in market_phase:
    customer_price = true_anthropic_cost * 1.35
    price_label = "Piaci becslés (±25% árrés-szórás)"
    price_uncertainty = customer_price * 0.25
else:
    customer_price = (true_anthropic_cost * 1.9) * 1.30
    price_label = "Piaci becslés (±30% fogyasztás-szórás)"
    price_uncertainty = customer_price * 0.30

provider_margin = customer_price - true_anthropic_cost

net_substitution = params["net_sub"]
sub_err = role_data["sub_uncertainty"]
net_sub_min = max(0.05, net_substitution - sub_err)
net_sub_max = min(0.85, net_substitution + sub_err)

supervision_overhead = role_data["supervision_ratio"]
pure_human_work = max(0.05, 1.0 - net_substitution - supervision_overhead)

saved_human_value = monthly_salary * net_substitution
net_company_gain = saved_human_value - customer_price
roi_min = (monthly_salary * net_sub_min) - (customer_price + price_uncertainty)
roi_max = (monthly_salary * net_sub_max) - max(0, customer_price - price_uncertainty)
st.title("🤖 AI Agent Valóság-kalkulátor: Pánik vs. Közgazdaságtan")
st.markdown(f"**Ország:** `{selected_country}` | **Munkakör:** `{selected_role}` | **Pánikkeltő ígéret:** *{role_data['panic_claim']}*")

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 1. Költség- és Kiváltási Kalkulátor",
    "🌍 2. Nemzetközi Összehasonlítás",
    "🎯 3. Adatmegbízhatóság & Források",
    "⚖️ 4. Hóhér vagy Áldozat? (Leépítési Szimulátor)"
])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    
    price_subtext = f"Sáv: ${max(0, customer_price-price_uncertainty):,.0f}-${customer_price+price_uncertainty:,.0f}" if (show_confidence and price_uncertainty > 0) else price_label
    col1.metric("Ügyfél által fizetett ár", f"${customer_price:,.0f}/hó", price_subtext)
    
    margin_text = f"+${provider_margin:,.0f} profit/hó" if provider_margin >= 0 else f"-${abs(provider_margin):,.0f} veszteség/hó"
    cost_display = f"${true_anthropic_cost:,.0f} (±${cost_error_margin:,.0f})" if show_confidence else f"${true_anthropic_cost:,.0f}/hó"
    col2.metric(
        "Anthropic valós önköltsége",
        cost_display,
        margin_text,
        delta_color="normal" if provider_margin >= 0 else "inverse"
    )
    
    sub_display = f"{net_substitution*100:.0f}% ({net_sub_min*100:.0f}-{net_sub_max*100:.0f}%)" if show_confidence else f"{net_substitution*100:.0f}%"
    col3.metric("Nettó munkakiváltás (8 órából)", sub_display, f"Napi {net_substitution*8:.1f} óra átlagos nyereség")
    
    roi_subtext = f"Sáv: ${roi_min:,.0f} .. ${roi_max:,.0f}/hó" if show_confidence else f"Kiváltott bér: ${saved_human_value:,.0f}"
    col4.metric(
        f"Vállalati nettó ROI ({selected_country})",
        f"${net_company_gain:,.0f}/hó",
        roi_subtext
    )

    st.markdown("---")
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("💸 Az Anthropic valós költségszerkezete vs. Ár")
        fig_cost = go.Figure(data=[
            go.Bar(name='Áram és hűtés (±20%)', x=['Havi önköltség'], y=[energy_cost], marker_color='#2ecc71'),
            go.Bar(name='Szerver és GPU kopás (±15%)', x=['Havi önköltség'], y=[hardware_inference_cost], marker_color='#3498db'),
            go.Bar(
                name='Modelltanítás amortizáció (±35%)',
                x=['Havi önköltség'],
                y=[training_amortization],
                marker_color='#e74c3c',
                error_y=dict(type='data', array=[cost_error_margin], visible=show_confidence, color='#2c3e50', thickness=2)
            ),
        ])
        fig_cost.add_hline(
            y=customer_price,
            line_dash="dash",
            line_color="black",
            annotation_text=f"Ügyfél által fizetett ár (${customer_price:,.0f})"
        )
        fig_cost.update_layout(barmode='stack', height=400, yaxis_title="USD / hó")
        st.plotly_chart(fig_cost, use_container_width=True)

    with c2:
        st.subheader("⏱️ Egy 8 órás munkanap valós felosztása")
        fig_work = go.Figure(data=[
            go.Pie(
                labels=['Nettó kiváltott munka (AI nyereség)', 'AI felügyelet, promptolás, code review', 'Továbbra is tisztán emberi munka'],
                values=[net_substitution, supervision_overhead, pure_human_work],
                hole=.4,
                marker_colors=['#27ae60', '#f39c12', '#2c3e50']
            )
        ])
        fig_work.update_layout(height=400)
        st.plotly_chart(fig_work, use_container_width=True)

    st.info(f"**Ország-specifikus helyzetkép ({selected_country}):** {country_data['context_note']}")

with tab2:
    st.subheader(f"🌍 Ugyanaz az AI Agent 5 különböző országban ({selected_role})")
    st.markdown("Mivel az AI számítási ára globálisan azonos (USD), de a bérek országonként eltérnek, teljesen más a megtérülés Budapesten, Stockholmban vagy New Yorkban:")

    comp_rows = []
    for c_name, c_info in COUNTRIES.items():
        sal = c_info["salaries"][selected_role]
        saved = sal * net_substitution
        net_roi = saved - customer_price
        comp_rows.append({
            "Ország": c_name,
            "Teljes havi bérköltség": f"${sal:,.0f}",
            "Kiváltott munkaerő értéke": f"${saved:,.0f}",
            "AI Agent havi ára": f"${customer_price:,.0f}",
            "Vállalati nettó nyereség (ROI)": f"${net_roi:,.0f}",
            "ROI szorzó": f"{(saved / customer_price):.1f}x"
        })
    st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True)

    fig_comp = go.Figure()
    c_names = list(COUNTRIES.keys())
    saved_vals = [COUNTRIES[c]["salaries"][selected_role] * net_substitution for c in c_names]
    agent_vals = [customer_price for _ in c_names]

    fig_comp.add_trace(go.Bar(name='Kiváltott emberi munkabér értéke ($)', x=c_names, y=saved_vals, marker_color='#27ae60'))
    fig_comp.add_trace(go.Bar(name='AI Agent havi ára ($)', x=c_names, y=agent_vals, marker_color='#e74c3c'))
    fig_comp.update_layout(barmode='group', height=400, yaxis_title="USD / hó", title="Kiváltott bér vs. Agent költség országonként")
    st.plotly_chart(fig_comp, use_container_width=True)

with tab3:
    st.subheader("🎯 Adatmegbízhatósági térkép: Mi a tény és mi a becslés?")
    st.markdown("Itt látható minden egyes változó forrása, hibahatára és pontos tudományos indoklása (nem vágja le a szöveget):")

    reliability_items = [
        ("🟢 1. Nyers futtatási költség (Inference) — Hibahatár: ±15% (Tőzsdei tény)",
         "**Mire alapozzuk:** Az Anthropic S-1/A tőzsdei beadványai (2026) és a SemiAnalysis független hardver-mérései alapján a kiszolgálási (inference) bruttó árrés 70–85% között mozog. A Prompt Caching 90%-kal csökkenti az ismétlődő bemeneti tokenek költségét, a felhős GPU/TPU bérleti díjak pedig pontosan visszafejthetők."),
        ("🟢 2. Energiaköltség (Áram és hűtés) — Hibahatár: ±20% (Fizikai tény)",
         "**Mire alapozzuk:** Az Nvidia H100/B200 és az AWS Trainium chipek névleges wattfogyasztása, az adatközpontok átlagos PUE-mutatója (~1.15, vagyis a hűtés +15% energiát visz el), valamint az amerikai ipari áramár (~$0.08–$0.10/kWh) alapján 1 millió token legenerálása ~0.8–1.2 kWh energiát igényel."),
        ("🟡 3. Át nem hárított tanítási költség (Training) — Hibahatár: ±35% (Amortizációs becslés)",
         "**Mire alapozzuk:** A Morningstar és az Epoch AI elemzései szerint egy csúcsmodell betanítása 500M–1B+ dollárba kerül, és az Anthropic infrastruktúra-kiadásainak ~74%-át viszi el. Ez fix tétel: az 1 felhasználóra jutó havi amortizáció attól függ, hány millió fizető ügyfél között oszlik el, mielőtt a modell 12–18 hónap alatt elavul."),
        ("🟡 4. Munkakiváltási arány (15% – 65%) — Hibahatár: ±10–15% pont (Empirikus mérés)",
         "**Mire alapozzuk:** A METR RCT kontrollált kísérletei, az Anthropic Economic Index (több millió munkafolyamat elemzése) és a vállalati GitHub Copilot / Cursor mérések alapján. Kezdő használóknál a hibakeresés miatt lassulás is mérhető, míg rutinos, párhuzamos agent-használatnál a nettó nyereség 35–45% körül tetőzik."),
        ("🟠 5. Beetetés utáni jövőbeli árazás — Hibahatár: ±25–30% (Piaci forgatókönyv)",
         "**Mire alapozzuk:** Az Uber (2009–2023), a Netflix (2011–2023) és az AWS (2006–2020) historikus árazási ciklusaira. A befektetői tőkével dotált piacszerzést minden esetben profitrealizálás követi, bár a nyílt forráskódú modellek (Llama, Qwen, DeepSeek) árversenye fékezheti a drágulást.")
    ]

    for title, body in reliability_items:
        with st.expander(title, expanded=True):
            st.markdown(body)

with tab4:
    st.subheader(f"📉 Vállalati Létszám- és Leépítési Szimulátor ({selected_country})")
    st.markdown(
        f"**Aktuális ország-profil:** {country_data['culture_title']} — *{country_data['culture_desc']}*"
    )

    team_size = st.slider("Szimulált vállalati csapat / részleg létszáma (fő):", min_value=10, max_value=1000, value=100, step=10)

    # Gazdasági megtérülés + Ország-specifikus kirúgási kultúra
    wage_ratio_factor = min(1.5, max(0.4, monthly_salary / 5000.0))
    economic_viability = 1.0 if net_company_gain > 0 else 0.25

    direct_layoff_rate = min(0.45, net_substitution * 0.28 * economic_viability * country_data["layoff_factor"] * wage_ratio_factor)
    hiring_freeze_rate = min(0.45, net_substitution * 0.42 * economic_viability * country_data["freeze_factor"])
    new_ai_roles_rate = net_substitution * 0.22

    laid_off_headcount = round(team_size * direct_layoff_rate)
    attrition_headcount = round(team_size * hiring_freeze_rate)
    retained_headcount = max(0, team_size - laid_off_headcount - attrition_headcount)
    new_ai_headcount = round(team_size * new_ai_roles_rate)
    net_headcount_change = new_ai_headcount - (laid_off_headcount + attrition_headcount)

    l1, l2, l3, l4 = st.columns(4)
    l1.metric("Tényleges leépítés (Kirúgás)", f"{laid_off_headcount} fő ({direct_layoff_rate*100:.0f}%)", f"{selected_country} munkajog szerint", delta_color="inverse")
    l2.metric("Létszámstop / Átképzés", f"{attrition_headcount} fő ({hiring_freeze_rate*100:.0f}%)", "Nem vesznek fel újat / belső átképzés", delta_color="off")
    l3.metric("Új AI-mérnöki / QA hely", f"+{new_ai_headcount} fő (+{new_ai_roles_rate*100:.0f}%)", "Agent-építés, auditálás, felügyelet")
    l4.metric("Nettó létszámváltozás", f"{net_headcount_change:+d} fő ({(net_headcount_change/team_size)*100:+.0f}%)", f"Végső csapat: {retained_headcount + new_ai_headcount} fő")

    fig_layoff = go.Figure(data=[
        go.Bar(name='Megmaradó csapat (AI-t használva)', x=['Létszám alakulása (fő)'], y=[retained_headcount], marker_color='#2c3e50'),
        go.Bar(name='Új AI-szakértői pozíciók', x=['Létszám alakulása (fő)'], y=[new_ai_headcount], marker_color='#27ae60'),
        go.Bar(name='Létszámstop / Átképzés', x=['Létszám alakulása (fő)'], y=[attrition_headcount], marker_color='#f39c12'),
go.Bar(name='Tényleges leépítés (kirúgás)', x=['Létszám alakulása (fő)'], y=[laid_off_headcount], marker_color='#e74c3c'),
])
fig_layoff.update_layout(barmode='stack', height=360, yaxis_title="Munkavállalók száma (fő)")
st.plotly_chart(fig_layoff, use_container_width=True)
st.markdown("---")
st.subheader("⏳ Mikor jön el az átárazás? (Mennyit kell 'kihúzniuk' a munkavállalóknak?)")
st.markdown(
"A pénzügyi elemzők (Morningstar, SemiAnalysis, Sequoia) konszenzusa szerint az AI-piac három szakaszra oszlik:\n\n"
"* 1. Szakasz — Jelenleg (2025 – 2027 közepe): A 'Beetetési ablak'. Az AI-laborok évi több milliárd dollár befektetői tőkét égetnek el, hogy nyomott áron ($20–$200/hó) szoktassák rá a cégeket az agentekre. Ebben az időszakban a legnagyobb a pánik és a leépítési kísértés (főleg az USA-ban).\n"
"* 2. Szakasz — Fordulópont (2027 vége – 2028): Az 'Átárazási sokk'. A kockázati tőke és a tőzsdei befektetők nyereséget követelnek (mint az Ubernél 2022–2023-ban). Megszűnnek a korlátlan csomagok, és bevezetik a valós, fogyasztásalapú vállalati árazást ($500–$1 200+/agent/hó). A munkavállalóknak tehát nagyjából 12–24 hónapot kell 'kihúzniuk', mire a cégvezetők szembesülnek a valódi számlával!\n"
"* 3. Szakasz — Kijózanodás és Egyensúly (2029+): Hibrid csapatok. Miután kiderül, hogy az AI agent nem olcsó, és folyamatos mérnöki felügyeletet igényel, a cégek visszavesznek a túlzott automatizációból, és stabilizálódik a hibrid (ember + agent) munkamegosztás."
)
st.markdown("### 🌍 Országspecifikus elbocsátási és munkakultúra összehasonlítás")
culture_table = [
{
"Ország / Régió": "🇺🇸 USA",
"Munkajogi keret": "'At-will' (azonnali, indoklás nélküli felmondás)",
"Vállalati reakció az AI-ra": "Gyors, látványos leépítések a negyedéves profitcélokért, majd csendes visszavétel (re-hiring), amikor kiderülnek az AI korlátai."
},
{
"Ország / Régió": "🇩🇪 Németország",
"Munkajogi keret": "Szigorú felmondásvédelem + Üzemi Tanács (Betriebsrat)",
"Vállalati reakció az AI-ra": "A kirúgás túl drága és lassú; szinte csak létszámstoppal, nyugdíjazással és belső átképzéssel csökkentik a létszámot."
},
{
"Ország / Régió": "🇸🇪 Svédország",
"Munkajogi keret": "90%+ szakszervezeti arány + Állami átképzési alapok",
"Vállalati reakció az AI-ra": "Skandináv konszenzus: nem utcára teszik az embereket, hanem magasabb hozzáadott értékű pozíciókba képzik át őket."
},
{
"Ország / Régió": "🇭🇺 Magyarország",
"Munkajogi keret": "Közepes felmondásvédelem, alacsonyabb bérköltség",
"Vállalati reakció az AI-ra": "Mivel a magyar bér alacsonyabb, a dráguló AI kevésbé éri meg – főleg a pályakezdő felvételek lassulnak le, tömeges AI-kirúgás ritka."
}
]
st.dataframe(pd.DataFrame(culture_table), use_container_width=True, hide_index=True
