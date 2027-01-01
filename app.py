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
        "context_note": "Magyarországon a nyugatihoz képest alacsonyabb bérek miatt a jövőbeli AI-áremelések (2-3. fázis) drasztikusan összeszűkítik a vállalati megtakarítást."
    },
    "🇩🇪 Németország": {
        "currency_note": "Német teljes munkáltatói költség (~21% munkáltatói járulék)",
        "salaries": {
            "Junior / Medior Szoftverfejlesztő": 6500,
            "Szenior AI Mérnök / Rendszertervező": 10500,
            "1. Szintű Ügyfélszolgálat (Support)": 3400,
            "Adminisztráció / Adatelemzés": 4200
        },
        "context_note": "Németországban az erős munkajogi védelem és a magas szuperbruttó miatt az AI-t elsősorban létszámstopra és a szakemberhiány pótlására használják."
    },
    "🇳🇱 Hollandia": {
        "currency_note": "Holland teljes munkáltatói költség (vakációpénzzel és járulékokkal)",
        "salaries": {
            "Junior / Medior Szoftverfejlesztő": 6800,
            "Szenior AI Mérnök / Rendszertervező": 11200,
            "1. Szintű Ügyfélszolgálat (Support)": 3500,
            "Adminisztráció / Adatelemzés": 4400
        },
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
st.sidebar.subheader("📈 Piaci Fázis (Uber/Netflix/AWS modell)")
market_phase = st.sidebar.radio(
    "Válassz piaci időszakot:",
    [
        "1. Jelenlegi beetetési periódus (Befektetői dotáció)",
        "2. Uber/Netflix fordulat (Dotáció vége, áremelés)",
        "3. AWS érett fázis (Olcsóbb chip, vállalati skála)"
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

# 1. Tokenforgalom és költségek
monthly_tokens_m = role_data["daily_api_tokens_m"] * workdays * params["mult"]
effective_api_value = monthly_tokens_m * 2.60

chip_efficiency = 0.65 if "3. AWS" in market_phase else 1.0
energy_cost = monthly_tokens_m * 0.09 * chip_efficiency
hardware_inference_cost = ((effective_api_value * 0.22) - energy_cost) * chip_efficiency
training_amortization = params["train_share"] * chip_efficiency

true_anthropic_cost = energy_cost + hardware_inference_cost + training_amortization
# Hibahatár az Anthropic önköltségére (Inference +-15%, Training +-35%)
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

# 2. Munkavállalói kiváltás és hibahatár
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
    "🎯 3. Adatmegbízhatóság & Hibahatárok",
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
    st.subheader(f"🌍 Ugyanaz az AI Agent 4 különböző országban ({selected_role})")
    st.markdown("Mivel az AI számítási ára globálisan azonos (USD), de a bérek országonként eltérnek, teljesen más a megtérülés Budapesten, mint New Yorkban:")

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
            "ROI (Megtérülési szorzó)": f"{(saved / customer_price):.1f}x"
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
    st.markdown("A kalkulátor nem kezeli egyforma bizonyossággal az összes adatot. Az alábbi táblázat megmutatja minden egyes változó forrását és hibahatárát:")

    reliability_data = [
        {
            "Változó / Költségelem": "Nyers futtatási költség (Inference)",
            "Bizonyossági szint": "🟢 Nagyon magas (Tőzsdei tény)",
            "Hibahatár": "±15%",
            "Mire alapozzuk?": "Anthropic S-1/A tőzsdei beadvány (70-85% bruttó árrés a tokeneken) és SemiAnalysis hardver-mérések."
        },
        {
            "Változó / Költségelem": "Energiaköltség (Áram és hűtés)",
            "Bizonyossági szint": "🟢 Magas (Fizikai tény)",
            "Hibahatár": "±20%",
            "Mire alapozzuk?": "Nvidia H100/B200 és AWS Trainium chipek wattfogyasztása, adatközponti PUE (~1.15) és amerikai ipari áramár."
        },
        {
            "Változó / Költségelem": "Át nem hárított tanítási költség (Training)",
            "Bizonyossági szint": "🟡 Közepes (Amortizációs modell)",
            "Hibahatár": "±35%",
            "Mire alapozzuk?": "A modelltanítás 500M-1B+ dolláros fix költsége tény, de az 1 főre jutó teher a jövőbeli fizető felhasználók számától függ."
        },
        {
            "Változó / Költségelem": "Munkakiváltási arány (15% - 65%)",
            "Bizonyossági szint": "🟡 Közepes (Empirikus szórás)",
            "Hibahatár": "±10–15% pont",
            "Mire alapozzuk?": "METR RCT kísérletek, Anthropic Economic Index és vállalati Copilot/Cursor mérések. Nagyban függ a kódbázis korától és a fejlesztő rutinjától."
        },
        {
            "Változó / Költségelem": "Beetetés utáni jövőbeli árazás",
            "Bizonyossági szint": "🟠 Alacsonyabb (Piaci forgatókönyv)",
            "Hibahatár": "±25–30%",
            "Mire alapozzuk?": "Uber, Netflix és AWS historikus árazási ciklusai. A nyílt modellek (Llama, Qwen, DeepSeek) árversenye fékezheti az áremelést."
        }
    ]
    st.dataframe(pd.DataFrame(reliability_data), use_container_width=True, hide_index=True)

    st.success(
        "**Mérnöki következtetés:** Még ha minden bizonytalansági sávot a legpesszimistább irányba tolunk is el (legmagasabb AI-ár + legalacsonyabb kiváltás), "
        "a számok akkor is azt igazolják, hogy az AI agent **nem teszi feleslegessé a szakembereket**, viszont radikálisan átalakítja a munkamegosztást."
    )

with tab4:
    st.subheader("📉 Vállalati Létszám- és Leépítési Szimulátor (3–5 éves távlat)")
    st.markdown(
        "Mennyi embert építenek le valójában a cégek az AI agentek miatt? Az **IMF, a Goldman Sachs és a World Economic Forum (WEF)** "
        "makroökonómiai kutatásai alapján a nyers feladat-kiváltásnak csak a töredéke jelenik meg tényleges kirúgásként."
    )

    team_size = st.slider("Szimulált vállalati csapat / részleg létszáma (fő):", min_value=10, max_value=1000, value=100, step=10)

    # Makroökonómiai átváltás: a nettó feladat-kiváltásból mennyi lesz tényleges leépítés vs. bővülés/átképzés
    # Ha az AI ára túl magas a helyi bérhez képest (negatív ROI), a cég nem épít le
    economic_viability = 1.0 if net_company_gain > 0 else 0.25

    direct_layoff_rate = min(0.35, net_substitution * 0.30 * economic_viability)       # Valós leépítés (kb. 4-20%)
    hiring_freeze_rate = min(0.40, net_substitution * 0.45 * economic_viability)       # Nem vesznek fel újat a távozók helyére (csendes leépítés)
    upskilled_kept_rate = max(0.20, 1.0 - direct_layoff_rate - hiring_freeze_rate)     # Megmaradó, AI-val felturbózott csapat
    new_ai_roles_rate = net_substitution * 0.22                                        # Újonnan létrejövő AI-mérnöki / felügyeleti helyek

    laid_off_headcount = round(team_size * direct_layoff_rate)
    attrition_headcount = round(team_size * hiring_freeze_rate)
    retained_headcount = team_size - laid_off_headcount - attrition_headcount
    new_ai_headcount = round(team_size * new_ai_roles_rate)
    net_headcount_change = new_ai_headcount - (laid_off_headcount + attrition_headcount)

    l1, l2, l3, l4 = st.columns(4)
    l1.metric("Tényleges leépítés (Kirúgás)", f"{laid_off_headcount} fő ({direct_layoff_rate*100:.0f}%)", "Közvetlen létszámcsökkentés", delta_color="inverse")
    l2.metric("Létszámstop (Fluktuáció)", f"{attrition_headcount} fő ({hiring_freeze_rate*100:.0f}%)", "Távozók helyére nem vesznek fel újat", delta_color="off")
    l3.metric("Új AI-mérnöki / felügyeleti hely", f"+{new_ai_headcount} fő (+{new_ai_roles_rate*100:.0f}%)", "AI architektúra, QA, auditálás")
    l4.metric("Nettó létszámváltozás", f"{net_headcount_change:+d} fő ({(net_headcount_change/team_size)*100:+.0f}%)", f"Végső csapat: {retained_headcount + new_ai_headcount} fő")

    fig_layoff = go.Figure(data=[
go.Bar(name='Megmaradó csapat (AI-t használva)', x=['Létszám alakulása (fő)'], y=[retained_headcount], marker_color='#2c3e50'),
go.Bar(name='Új AI-szakértői pozíciók', x=['Létszám alakulása (fő)'], y=[new_ai_headcount], marker_color='#27ae60'),
go.Bar(name='Létszámstop (nem pótolt fluktuáció)', x=['Létszám alakulása (fő)'], y=[attrition_headcount], marker_color='#f39c12'),
go.Bar(name='Tényleges leépítés (kirúgás)', x=['Létszám alakulása (fő)'], y=[laid_off_headcount], marker_color='#e74c3c'),
])
fig_layoff.update_layout(barmode='stack', height=380, yaxis_title="Munkavállalók száma (fő)")
st.plotly_chart(fig_layoff, use_container_width=True)
st.markdown("### 📊 Valószínűsíthető leépítési arányok munkakörönként (3–5 éves távlat)")
layoff_table = [
{
"Munkakör": "1. Szintű Ügyfélszolgálat / Call Center",
"Valószínűsíthető tényleges leépítés": "20% – 35%",
"Létszámstop (nem vesznek fel újat)": "25% – 35%",
"Mi történik a gyakorlatban?": "A rutin chat/hang alapú kérdéseket átveszi az AI, az emberek csak a bonyolult reklamációkat és VIP ügyfeleket kezelik."
},
{
"Munkakör": "Adminisztráció / Back-office / Adatrögzítés",
"Valószínűsíthető tényleges leépítés": "15% – 25%",
"Létszámstop (nem vesznek fel újat)": "20% – 30%",
"Mi történik a gyakorlatban?": "A számlafeldolgozás és adategyeztetés automatizálódik, a megmaradó munkatársak kivételkezelők és ellenőrök lesznek."
},
{
"Munkakör": "Junior / Medior Szoftverfejlesztő",
"Valószínűsíthető tényleges leépítés": "5% – 15%",
"Létszámstop (nem vesznek fel újat)": "20% – 30%",
"Mi történik a gyakorlatban?": "Ritka a tömeges kirúgás, inkább a pályakezdő felvételek lassulnak le, miközben a meglévő csapat sokkal több szoftvert szállít le."
},
{
"Munkakör": "Szenior AI Mérnök / Rendszertervező",
"Valószínűsíthető tényleges leépítés": "0% – 3% (Növekvő kereslet!)",
"Létszámstop (nem vesznek fel újat)": "0% (+15–25% új pozíció)",
"Mi történik a gyakorlatban?": "Ők építik, optimalizálják és felügyelik az agenteket. Minél több AI-t használ egy cég, annál nagyobb szüksége van rájuk."
}
]
st.dataframe(pd.DataFrame(layoff_table), use_container_width=True, hide_index=True)
st.markdown("---")
st.subheader("🎭 Miért nem lesz az AI-mérnökből sem 'hóhér', sem 'áldozat'?")
st.markdown(
"1. Jevons-paradoxon a szoftverfejlesztésben: Ha olcsóbb és gyorsabb szoftvert írni, a cégek nem felezik le az IT-csapatot, hanem tízszer annyi szoftvert és belső automatizációt építenek.\n"
"2. A '80%-os fal' (Reliability Gap): Az Anthropic Economic Index adatai szerint a komplex feladatoknál az AI megbízhatósága 66% körül tetőzik. A maradék 34% hiba elhárítása több szenior mérnöki tudást igényel, mint valaha.\n"
"3. Az olcsó beetetés vége = Felértékelődő AI-mérnökök: Amikor az AI-cégek lezárják a befektetői dotációt és árat emelnek (Uber/Netflix fordulat), a cégeknek égető szükségük lesz olyan mérnökökre, akik képesek optimalizálni a tokenfogyasztást és nyílt forráskódú modellekre váltani."
)
