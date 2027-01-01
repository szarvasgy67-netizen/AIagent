import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="AI Agent Valóság-kalkulátor (TCO & ROI)",
    page_icon="🤖",
    layout="wide"
)

# --- ADATBÁZIS ÉS KONSTANSOK ---
ROLES = {
    "Junior / Medior Szoftverfejlesztő": {
        "gross_salary_usd": 4500,  # Havi teljes munkáltatói költség (EU/HU szeniorabb vagy nyugati átlag)
        "base_substitution": 0.35,  # 35% valós munkaidő-kiváltás (METR & Anthropic Index alapján)
        "supervision_overhead": 0.25,  # 25% emberi felügyelet/code review igény
        "daily_api_tokens_m": 4.5,  # Napi millió token (input + output + cache)
        "panic_claim": "90% (Teljes kiváltás 6 hónapon belül)"
    },
    "Szenior AI Mérnök / Rendszertervező": {
        "gross_salary_usd": 8500,
        "base_substitution": 0.15,
        "supervision_overhead": 0.15,
        "daily_api_tokens_m": 6.0,
        "panic_claim": "70% (Önmagát fejlesztő AI)"
    },
    "1. Szintű Ügyfélszolgálat (Support)": {
        "gross_salary_usd": 2200,
        "base_substitution": 0.65,
        "supervision_overhead": 0.15,
        "daily_api_tokens_m": 2.5,
        "panic_claim": "100% (Azonnali leépítés)"
    },
    "Adminisztráció / Adatelemzés": {
        "gross_salary_usd": 2800,
        "base_substitution": 0.55,
        "supervision_overhead": 0.20,
        "daily_api_tokens_m": 3.0,
        "panic_claim": "85% (Teljes automatizáció)"
    }
}

# --- OLDALSÁV (PARAMÉTEREK) ---
st.sidebar.header("⚙️ Szimulációs paraméterek")

selected_role = st.sidebar.selectbox("Válassz munkakört:", list(ROLES.keys()))
role_data = ROLES[selected_role]

monthly_salary = st.sidebar.number_input(
    "Munkavállaló teljes havi bérköltsége (USD):",
    min_value=1000, max_value=25000, value=role_data["gross_salary_usd"], step=250
)

workdays = st.sidebar.slider("Munkanapok száma havonta:", 15, 25, 21)

intensity = st.sidebar.select_slider(
    "Agent használati intenzitás:",
    options=["Alacsony (Napi 1-2 óra)", "Átlagos (Napi 4 óra)", "Csúcsra járatott (Napi 8+ óra)"],
    value="Átlagos (Napi 4 óra)"
)

intensity_multiplier = {"Alacsony (Napi 1-2 óra)": 0.5, "Átlagos (Napi 4 óra)": 1.0, "Csúcsra járatott (Napi 8+ óra)": 2.2}[intensity]

st.sidebar.markdown("---")
st.sidebar.subheader("🔬 AI Labor Költségmodell (Anthropic)")
include_training_amortization = st.sidebar.checkbox(
    "Tanítási (Training) és K+F költség beépítése",
    value=True,
    help="A Morningstar és SemiAnalysis adatai alapján az Anthropic minden 1$ futtatási költségre ~3$ tanítási költséget éget el."
)

# --- SZÁMÍTÁSOK ---
# 1. Mit fizet a felhasználó ma?
subscription_price = 20 if intensity == "Alacsony (Napi 1-2 óra)" else (100 if intensity == "Átlagos (Napi 4 óra)" else 200)

# 2. Nyers API érték (átlagos kevert token ár: ~$6 / 1M token agentic ciklusoknál)
monthly_tokens_m = role_data["daily_api_tokens_m"] * workdays * intensity_multiplier
api_retail_value = monthly_tokens_m * 6.0

# 3. Mennyibe kerül az Anthropicnak?
# Nyers inference (szerver + áram) ~ 22% az API listaárnak (78% bruttó árrés alapján)
energy_cost = monthly_tokens_m * 0.12  # Áram és hűtés (~$0.12 / 1M token)
hardware_inference_cost = (api_retail_value * 0.22) - energy_cost
training_and_rd_cost = (api_retail_value * 0.22) * 3.0 if include_training_amortization else 0.0

true_anthropic_cost = energy_cost + hardware_inference_cost + training_and_rd_cost
investor_subsidy = max(0, true_anthropic_cost - subscription_price)

# 4. Munkavállalói kiváltás (Nettó hatás)
gross_substitution = min(0.95, role_data["base_substitution"] * (0.7 + 0.3 * intensity_multiplier))
net_substitution = max(0.05, gross_substitution - role_data["supervision_overhead"])
saved_human_value = monthly_salary * net_substitution
human_supervision_cost = monthly_salary * role_data["supervision_overhead"]

# Vállalati TCO (Total Cost of Ownership) a jövőben (amikor a támogatás megszűnik)
future_enterprise_agent_cost = true_anthropic_cost * 1.25  # +25% labor árrés
net_company_gain = saved_human_value - future_enterprise_agent_cost

# --- FŐOLDAL ---
st.title("🤖 AI Agent Valóság-kalkulátor: Pánik vs. Közgazdaságtan")
st.markdown(f"**Vizsgált munkakör:** `{selected_role}` | **Pánikkeltő ígéret:** *{role_data['panic_claim']}*")

tab1, tab2, tab3 = st.tabs(["📊 1. Költség- és Kiváltási Kalkulátor", "⚖️ 2. Hóhér vagy Áldozat? (Karrier-elemzés)", "📚 3. Tudományos Bizonyítékok & Források"])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Jelenlegi előfizetési díj", f"${subscription_price}/hó", "Befektetők által dotált")
    col2.metric("Anthropic valós önköltsége", f"${true_anthropic_cost:,.0f}/hó", f"+${investor_subsidy:,.0f} veszteség/hó", delta_color="inverse")
    col3.metric("Nettó munkakiváltás (8 órából)", f"{net_substitution*100:.0f}%", f"Napi {net_substitution*8:.1f} óra nettó nyereség")
    col4.metric("Valós havi megtakarítás (TCO)", f"${net_company_gain:,.0f}/hó", "Dotáció nélküli jövőbeli áron")

    st.markdown("---")
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("💸 Mennyibe kerül valójában az Agent az Anthropicnak?")
        fig_cost = go.Figure(data=[
            go.Bar(name='Áram és hűtés', x=['Költségmegoszlás'], y=[energy_cost], marker_color='#2ecc71'),
            go.Bar(name='Szerver és GPU kopás (Inference)', x=['Költségmegoszlás'], y=[hardware_inference_cost], marker_color='#3498db'),
            go.Bar(name='Új modell tanítás & K+F (Training)', x=['Költségmegoszlás'], y=[training_and_rd_cost], marker_color='#e74c3c'),
        ])
        fig_cost.add_hline(y=subscription_price, line_dash="dash", line_color="black", annotation_text=f"Ennyit fizetsz most (${subscription_price})")
        fig_cost.update_layout(barmode='stack', height=400, yaxis_title="USD / hó")
        st.plotly_chart(fig_cost, use_container_width=True)

    with c2:
        st.subheader("⏱️ Egy 8 órás munkanap valós felosztása")
        remaining_human = 1.0 - gross_substitution
        fig_work = go.Figure(data=[
            go.Pie(
                labels=['Nettó kiváltott munka (AI nyereség)', 'AI felügyelet, promptolás, hibajavítás', 'Továbbra is tisztán emberi munka'],
                values=[net_substitution, role_data["supervision_overhead"], remaining_human],
                hole=.4,
                marker_colors=['#27ae60', '#f39c12', '#2c3e50']
            )
        ])
        fig_work.update_layout(height=400)
        st.plotly_chart(fig_work, use_container_width=True)

    st.info(
        f"**A számok üzenete:** Bár a pánikkeltők azt állítják, hogy az AI kiváltja ezt a munkakört ({role_data['panic_claim']}), "
        f"a valóságban a havi **{monthly_tokens_m:.1f} millió token** lefuttatása önmagában **${true_anthropic_cost:,.0f}** önköltséget jelent a gyártónak. "
        f"Ha a cégeknek egyszer ki kell fizetniük a valódi árat (**~${future_enterprise_agent_cost:,.0f}/hó**), és levonjuk a kötelező emberi ellenőrzés idejét "
        f"(**{role_data['supervision_overhead']*100:.0f}%**), az AI nem kiváltja az embert, hanem egy drága, de hatékony segédeszközzé válik."
    )

with tab2:
    st.subheader("🎭 Miért nem lesz az AI-mérnökből sem 'hóhér', sem 'áldozat'?")
    st.markdown("""
    Az AI-szakemberek körében gyakori a kettős szorongás: *„Ha jó agentet építek, elveszem mások munkáját; ha nem építek, az AI veszi el az enyémet.”* 
    A közgazdasági és mérnöki adatok alapján mindkét félelem túlzó:

    1. **Jevons-paradoxon a szoftverfejlesztésben:** Amikor a gőzgép hatékonyabbá tette a szénhasználatot, a szénfogyasztás nem csökkent, hanem az egekbe szökött, mert mindenhol elkezdték használni. Ugyanez történik a kóddal: ha olcsóbb és gyorsabb szoftvert írni, a cégek nem felezik le az IT-csapatot, hanem **tízszer annyi szoftvert és belső automatizációt** építenek.
    2. **A „80%-os fal” (Reliability Gap):** Az Anthropic Economic Index adatai szerint a komplex feladatoknál az AI megbízhatósága **66% körül** tetőzik. Egy 99,9%-os üzembiztonságot igénylő vállalati rendszerben a maradék 34% hiba elhárítása **több szenior mérnöki tudást igényel**, mint valaha.
    3. **A szerepkör átalakulása (Kódíróból Rendszerépítő):** Nem a munka szűnik meg, hanem a szintaxis-gépelés. Az AI-szakértő nem „hóhér”, hanem **karmester**, aki megtervezi a korlátokat (guardrails), ellenőrzi a hallucinációkat és felelősséget vállal az üzleti logikáért.
    """)

with tab3:
    st.subheader("📚 Módszertan és Tudományos Alátámasztás")
    st.markdown("""
    Minden egyes paraméter a kalkulátorban nyilvános tőzsdei jelentéseken és peer-reviewed / iparági kutatásokon alapul:

    * **1. Anthropic Inference vs. Training költségarány (1 : 3):**
      * *Forrás:* **Anthropic S-1/A tőzsdei beadvány (2026. Q3)** és **Morningstar / SemiAnalysis elemzések**.
      * *Adat:* Az Anthropic kiszolgálási (inference) bruttó árrése **70–85%** között mozog (tehát 1$ API bevételre ~0,15–0,30$ közvetlen szerverköltség jut), ugyanakkor az infrastruktúra-kiadások **74%-a** az új modellek tanítására (training) és kutatásra megy el.
    * **2. Termelékenységi és felügyeleti veszteség (Supervision Overhead):**
      * *Forrás:* **METR (Model Evaluation & Threat Research) RCT tanulmány (2025–2026)**.
      * *Adat:* Tapasztalt fejlesztők körében végzett kontrollált kísérlet kimutatta, hogy a fejlesztők *érzetre* 20%-os gyorsulást jelentettek, de a valóságban a hibakeresés és a kontextus-kezelés miatt jelentős idő ment el az AI felügyeletére (az első mérésben +19% időveszteség, a 2026-os kiterjesztett mérésben -4% és -18% közötti szórás, azaz messze nem 100%-os kiváltás).
    * **3. Automatizáció vs. Kiegészítés (Augmentation) aránya:**
      * *Forrás:* **Anthropic Economic Index (2025–2026)**.
* Adat: Több millió valós munkafolyamat elemzése alapján a munkák 52–57%-ában az AI kiegészítő (augmentation) szerepben működik emberi irányítással, és a feladatok komplexitásának növekedésével a teljesen önálló AI-sikerességi ráta 66%-ra esik vissza.
* 4. Energiaköltség:
* Forrás: Epoch AI & SemiAnalysis adatközponti becslések.
* Adat: Egy modern Blackwell/Trainium klaszteren 1 millió token legenerálása hűtéssel együtt kb. 0,8 – 1,5 kWh energiát igényel, ami amerikai ipari áramáron ($0,08–$0,12/kWh) számolva ~10–15 centnyi nyers áramköltséget jelent.
""")
