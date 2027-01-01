import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="AI Agent Valóság-kalkulátor (TCO & ROI)",
    page_icon="🤖",
    layout="wide"
)

# --- ORSZÁG SPECIFIKUMOK (Teljes havi munkáltatói költség USD-ben) ---
COUNTRIES = {
    "🇭🇺 Magyarország": {
        "currency_note": "Magyar szuperbruttó (~13% szochó) USD-re átszámítva",
        "salaries": {
            "Junior / Medior Szoftverfejlesztő": 3200,
            "Szenior AI Mérnök / Rendszertervező": 6200,
            "1. Szintű Ügyfélszolgálat (Support)": 1600,
            "Adminisztráció / Adatelemzés": 2000
        },
        "context_note": "Magyarországon a nyugatihoz képest alacsonyabb bérek miatt a jövőbeli AI-áremelések (2–3. fázis) sokkal hamarabb elérik a gazdaságossági határt."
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
        "context_note": "Az USA-ban olyan magasak a fejlesztői bérek, hogy még egy havi $500–$1000-os AI agent is töredéke a munkabérnek – ezért indul innen a globális pánik."
    }
}

# --- MUNKAKÖR ADATBÁZIS ---
ROLES = {
    "Junior / Medior Szoftverfejlesztő": {
        "net_sub_low": 0.15,
        "net_sub_med": 0.30,
        "net_sub_high": 0.45,
        "supervision_ratio": 0.20,
        "daily_api_tokens_m": 4.5,
        "panic_claim": "90% (Teljes kiváltás 6 hónapon belül)"
    },
    "Szenior AI Mérnök / Rendszertervező": {
        "net_sub_low": 0.10,
        "net_sub_med": 0.20,
        "net_sub_high": 0.30,
        "supervision_ratio": 0.15,
        "daily_api_tokens_m": 6.0,
        "panic_claim": "70% (Önmagát fejlesztő AI)"
    },
    "1. Szintű Ügyfélszolgálat (Support)": {
        "net_sub_low": 0.30,
        "net_sub_med": 0.50,
        "net_sub_high": 0.65,
        "supervision_ratio": 0.15,
        "daily_api_tokens_m": 2.5,
        "panic_claim": "100% (Azonnali leépítés)"
    },
    "Adminisztráció / Adatelemzés": {
        "net_sub_low": 0.25,
        "net_sub_med": 0.40,
        "net_sub_high": 0.55,
        "supervision_ratio": 0.18,
        "daily_api_tokens_m": 3.0,
        "panic_claim": "85% (Teljes automatizáció)"
    }
}

# --- OLDALSÁV (PARAMÉTEREK) ---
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

# --- SZÁMÍTÁSOK ---
intensity_map = {
    "Alacsony (Napi 1-2 óra)": {"mult": 0.5, "sub_price": 20, "net_sub": role_data["net_sub_low"], "train_share": 35},
    "Átlagos (Napi 4 óra)": {"mult": 1.0, "sub_price": 100, "net_sub": role_data["net_sub_med"], "train_share": 55},
    "Csúcsra járatott (Napi 8+ óra)": {"mult": 2.2, "sub_price": 200, "net_sub": role_data["net_sub_high"], "train_share": 75}
}
params = intensity_map[intensity]

# 1. Tokenfogyasztás és Prompt Caching
monthly_tokens_m = role_data["daily_api_tokens_m"] * workdays * params["mult"]
effective_api_value = monthly_tokens_m * 2.20

# 2. Anthropic valós önköltsége (Globális, országtól független!)
chip_efficiency = 0.65 if "3. AWS" in market_phase else 1.0
energy_cost = monthly_tokens_m * 0.08 * chip_efficiency
hardware_inference_cost = ((effective_api_value * 0.22) - energy_cost) * chip_efficiency
training_amortization = params["train_share"] * chip_efficiency

true_anthropic_cost = energy_cost + hardware_inference_cost + training_amortization

# 3. Mit fizet a vállalat az adott piaci fázisban?
if "1. Jelenlegi" in market_phase:
    customer_price = params["sub_price"]
    price_label = "Befektetők által dotált előfizetés"
elif "2. Uber/Netflix" in market_phase:
    customer_price = true_anthropic_cost * 1.35
    price_label = "Valós önköltség + 35% profitárrés"
else:
    customer_price = (true_anthropic_cost * 2.2) * 1.30
    price_label = "Vállalati fogyasztásarányos (AWS-modell)"

provider_margin = customer_price - true_anthropic_cost

# 4. Munkavállalói kiváltás és vállalati megtakarítás
net_substitution = params["net_sub"]
supervision_overhead = role_data["supervision_ratio"]
pure_human_work = max(0.05, 1.0 - net_substitution - supervision_overhead)

saved_human_value = monthly_salary * net_substitution
net_company_gain = saved_human_value - customer_price

# --- FŐOLDAL ---
st.title("🤖 AI Agent Valóság-kalkulátor: Pánik vs. Közgazdaságtan")
st.markdown(f"**Ország:** `{selected_country}` | **Munkakör:** `{selected_role}` | **Pánikkeltő ígéret:** *{role_data['panic_claim']}*")

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 1. Költség- és Kiváltási Kalkulátor",
    "🌍 2. Nemzetközi Összehasonlítás",
    "⚖️ 3. Hóhér vagy Áldozat? (Karrier-elemzés)",
    "📚 4. Tudományos Bizonyítékok & Források"
])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ügyfél által fizetett ár", f"${customer_price:,.0f}/hó", price_label)
    
    margin_text = f"+${provider_margin:,.0f} profit/hó" if provider_margin >= 0 else f"-${abs(provider_margin):,.0f} veszteség/hó"
    col2.metric(
        "Anthropic valós önköltsége",
        f"${true_anthropic_cost:,.0f}/hó",
        margin_text,
        delta_color="normal" if provider_margin >= 0 else "inverse"
    )
    
    col3.metric("Nettó munkakiváltás (8 órából)", f"{net_substitution*100:.0f}%", f"Napi {net_substitution*8:.1f} óra nettó nyereség")
    col4.metric(
        f"Vállalati nettó ROI ({selected_country})",
        f"${net_company_gain:,.0f}/hó",
        f"Kiváltott bér: ${saved_human_value:,.0f}"
    )

    st.markdown("---")
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("💸 Az Anthropic valós költségszerkezete vs. Ár")
        fig_cost = go.Figure(data=[
            go.Bar(name='Áram és hűtés', x=['Havi önköltség'], y=[energy_cost], marker_color='#2ecc71'),
            go.Bar(name='Szerver és GPU kopás (Inference)', x=['Havi önköltség'], y=[hardware_inference_cost], marker_color='#3498db'),
            go.Bar(name='Modelltanítás amortizáció (Training)', x=['Havi önköltség'], y=[training_amortization], marker_color='#e74c3c'),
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
st.subheader("🎭 Miért nem lesz az AI-mérnökből sem 'hóhér', sem 'áldozat'?")
st.markdown("""
Az AI-szakemberek körében gyakori a kettős szorongás: „Ha jó agentet építek, elveszem mások munkáját; ha nem építek, az AI veszi el az enyémet.”
A közgazdasági és mérnöki adatok alapján mindkét félelem túlzó:
1. Jevons-paradoxon a szoftverfejlesztésben: Amikor a gőzgép hatékonyabbá tette a szénhasználatot, a szénfogyasztás nem csökkent, hanem az egekbe szökött, mert mindenhol elkezdték használni. Ugyanez történik a kóddal: ha olcsóbb és gyorsabb szoftvert írni, a cégek nem felezik le az IT-csapatot, hanem tízszer annyi szoftvert és belső automatizációt építenek.
2. A „80%-os fal” (Reliability Gap): Az Anthropic Economic Index adatai szerint a komplex feladatoknál az AI megbízhatósága 66% körül tetőzik. Egy 99,9%-os üzembiztonságot igénylő vállalati rendszerben a maradék 34% hiba elhárítása több szenior mérnöki tudást igényel, mint valaha.
3. A szerepkör átalakulása (Kódíróból Rendszerépítő): Nem a munka szűnik meg, hanem a szintaxis-gépelés. Az AI-szakértő nem „hóhér”, hanem karmester, aki megtervezi a korlátokat (guardrails), ellenőrzi a hallucinációkat és felelősséget vállal az üzleti logikáért.
4. Az olcsó beetetés vége = Felértékelődő AI-mérnökök: Amikor az AI-cégek lezárják a befektetői dotációt és árat emelnek (Uber/Netflix fordulat), a cégeknek égető szükségük lesz olyan mérnökökre, akik képesek optimalizálni a tokenfogyasztást és nyílt forráskódú modellekre váltani.
""")
with tab4:
st.subheader("📚 Módszertan és Tudományos Alátámasztás")
st.markdown("""
Minden egyes paraméter a kalkulátorban nyilvános tőzsdei jelentéseken és iparági kutatásokon alapul:
* 1. Anthropic Inference vs. Training költségszerkezet:
* Forrás: Anthropic S-1/A tőzsdei beadvány (2026) és Morningstar / SemiAnalysis elemzések.
* Adat: Az Anthropic kiszolgálási (inference) bruttó árrése 70–85% között mozog (a Prompt Caching 90%-kal csökkenti az ismétlődő bemeneti költséget). A modelltanítás (training) nagy fix tétel, amely a teljes aktív felhasználói bázisra leosztva jelenik meg az amortizációban.
* 2. Termelékenységi és felügyeleti egyensúly:
* Forrás: METR RCT tanulmány (2025–2026), GitHub Copilot & Cursor vállalati mérések.
* Adat: Kezdő AI-használóknál a tanulási görbe és hibakeresés miatt átmeneti lassulás is mérhető, míg rutinos, párhuzamos agent-használatnál a bruttó gyorsulás eléri a 60–65%-ot, amiből a kötelező emberi ellenőrzés (code review, architektúra) ~20%-ot visz el -> ~45% nettó munkakiváltás.
* 3. Automatizáció vs. Kiegészítés (Augmentation) aránya:
* Forrás: Anthropic Economic Index.
* Adat: Több millió valós munkafolyamat elemzése alapján a munkák 52–57%-ában az AI kiegészítő (augmentation) szerepben működik emberi irányítással, és a feladatok komplexitásának növekedésével a teljesen önálló AI-sikerességi ráta 66%-ra esik vissza.
* 4. Ország-specifikus béradatok:
* Forrás: OECD, Eurostat és Hays Salary Guide (2026) teljes munkáltatói bérköltség (szuperbruttó) átlagok USD-re átszámítva.
""")
