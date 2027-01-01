import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="AI Agent Valóság-kalkulátor (Fenntartható TCO & ROI)",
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
        "culture_desc": "Mivel a magyar bérek alacsonyabbak a nyugat-európainál, a profittal növelt AI-költség hamar eléri a megtérülési határt. A cégek ritkán rúgnak ki tömegesen; inkább nem vesznek fel új juniorokat.",
        "context_note": "Magyarországon a nyugatihoz képest alacsonyabb bérek miatt a profittal terhelt AI-ár drasztikusan összeszűkíti a vállalati megtakarítást."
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
        "culture_desc": "A német munkajog (Kündigungsschutz) és az üzemi tanácsok (Betriebsrat) miatt az AI miatti közvetlen kirúgás drága és lassú. A cégek szinte kizárólag létszámstoppal és belső átképzéssel alkalmazkodnak.",
        "context_note": "Németországban a magas szuperbruttó miatt még a profittal terhelt AI is megtérül, de a munkajog miatt ezt létszámstopra használják."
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
        "culture_desc": "Svédországban a 90% feletti szakszervezeti lefedettség és az állami-vállalati átképzési alapok miatt a cégek magasabb hozzáadott értékű pozíciókba képzik át az embereket.",
        "context_note": "Svédországban a skandináv munkakultúra az átképzést (reskilling) preferálja az elbocsátással szemben."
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
        "culture_desc": "Hollandiában a külsős tanácsadók (ZZP) és határozott szerződések leépítésével rugalmasan csökkentik a létszámot, míg a belső állományt megtartják.",
        "context_note": "Hollandiában a magas bérköltség miatt a profittal növelt AI is erős megtérülést hoz, de a komplex rendszereknél a szenior mérnök a szűk keresztmetszet."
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
        "culture_desc": "Az USA-ban nincs felmondási védelem ('at-will'), a bérköltségek pedig extrém magasak. A tőzsdei cégek azonnal leépítenek, majd később csendben visszavesznek mérnököket a hibák javítására.",
        "context_note": "Az USA-ban olyan magasak a fejlesztői bérek, hogy még egy profittal terhelt AI agent is töredéke a munkabérnek."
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
st.sidebar.subheader("💼 Gyártói Árazási Elvárás")
profit_margin_pct = st.sidebar.slider(
    "AI gyártó elvárt profitrátája (%):",
    min_value=20, max_value=40, value=28, step=1,
    help="A komoly cégek nem számolhatnak veszteséges diszkontárakkal: a teljes önköltségre +25-30% üzleti profitot kell számolni."
)
show_confidence = st.sidebar.checkbox("Hibahatárok (Konfidencia-sáv) megjelenítése", value=True)

intensity_map = {
    "Alacsony (Napi 1-2 óra)": {"mult": 0.4, "net_sub": role_data["net_sub_low"], "train_share": 40},
    "Átlagos (Napi 4 óra)": {"mult": 1.0, "net_sub": role_data["net_sub_med"], "train_share": 80},
    "Csúcsra járatott (Napi 8+ óra)": {"mult": 2.6, "net_sub": role_data["net_sub_high"], "train_share": 140}
}
params = intensity_map[intensity]

# 1. Fenntartható önköltség és piaci ár (Önköltség + 25-30% profit)
monthly_tokens_m = role_data["daily_api_tokens_m"] * workdays * params["mult"]
effective_api_value = monthly_tokens_m * 2.60

energy_cost = monthly_tokens_m * 0.09
hardware_inference_cost = (effective_api_value * 0.22) - energy_cost
training_amortization = params["train_share"]

true_anthropic_cost = energy_cost + hardware_inference_cost + training_amortization
cost_error_margin = (energy_cost + hardware_inference_cost) * 0.15 + (training_amortization * 0.35)

# Fenntartható vállalati ár = Önköltség + 25-30% elvárt profit
sustainable_agent_price = true_anthropic_cost * (1 + profit_margin_pct / 100.0)
provider_profit = sustainable_agent_price - true_anthropic_cost
price_uncertainty = cost_error_margin * (1 + profit_margin_pct / 100.0)

# 2. Munkavállalói kiváltás és vállalati megtakarítás
net_substitution = params["net_sub"]
sub_err = role_data["sub_uncertainty"]
net_sub_min = max(0.05, net_substitution - sub_err)
net_sub_max = min(0.85, net_substitution + sub_err)

supervision_overhead = role_data["supervision_ratio"]
pure_human_work = max(0.05, 1.0 - net_substitution - supervision_overhead)

saved_human_value = monthly_salary * net_substitution
net_company_gain = saved_human_value - sustainable_agent_price
roi_min = (monthly_salary * net_sub_min) - (sustainable_agent_price + price_uncertainty)
roi_max = (monthly_salary * net_sub_max) - max(0, sustainable_agent_price - price_uncertainty)
st.title("🤖 AI Agent Valóság-kalkulátor: Fenntartható Üzleti Modell")
st.markdown(f"**Ország:** `{selected_country}` | **Munkakör:** `{selected_role}` | **Pánikkeltő ígéret:** *{role_data['panic_claim']}*")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 1. Fenntartható Költség & ROI",
    "🌍 2. Nemzetközi Összehasonlítás",
    "🧩 3. '100 ember vs. 0,45 fő' Ellentmondás",
    "🎯 4. Adatmegbízhatóság & Források",
    "⚖️ 5. Hóhér vagy Áldozat? (Leépítés)",
    "🎓 6. Miért aranyat ér a Mérnökinfós diploma?"
])

    st.subheader("🎓 Miért NEM értéktelen a mérnökinformatikus diploma az AI-korszakban? (Üzenet a fiúknak)")
    st.success(
        "**A legfontosabb igazság:** Az AI nem a mérnököket teszi feleslegessé, hanem a *'szintaxis-gépelőket'* (akik csak favágó kódot másolnak StackOverflow-ról). "
        "Minél több kódot generál az AI, annál nagyobb szükség van olyan mérnökökre, akik értik, **mi történik a motorháztető alatt**."
    )

    st.markdown("### 📊 Hogyan alakul át egy mérnökinformatikus munkája? (2022 vs. 2027+)")
    fig_edu = go.Figure(data=[
        go.Bar(name='2022 (AI előtt)', x=['Szintaxis és favágó kódírás', 'Rendszertervezés és architektúra', 'Hibakeresés, biztonság, auditálás', 'Üzleti probléma megértése'], y=[55, 20, 15, 10], marker_color='#95a5a6'),
        go.Bar(name='2027+ (AI Agent korszak)', x=['Szintaxis és favágó kódírás', 'Rendszertervezés és architektúra', 'Hibakeresés, biztonság, auditálás', 'Üzleti probléma megértése'], y=[10, 35, 35, 20], marker_color='#2980b9'),
    ])
    fig_edu.update_layout(barmode='group', height=380, yaxis_title="Munkaidő megoszlása (%)", title="A mérnöki tudás súlypontjának eltolódása")
    st.plotly_chart(fig_edu, use_container_width=True)

    st.markdown("### 🛡️ 5 kőkemény érv, amiért a mérnökinfós diploma most értékelődik fel igazán:")

    diploma_arguments = [
        ("1. A '80%-os fal' és a mély hibakeresés (Debugging)",
         "Az AI 10 másodperc alatt megír 500 sor kódot, de amikor egy éles rendszerben memóriaszivárgás, versenyhelyzet (race condition) vagy adatbázis-holtpont lép fel, az AI gyakran csak körbe-körbe hallucinál. Csak az tudja megtalálni és kijavítani a hibát, aki **tanult operációs rendszereket, hálózatokat, adatbázis-kezelést és algoritmuselméletet**."),
        ("2. Rendszerarchitektúra és skálázhatóság (A 'Nagy Kép')",
         "Egy AI agent kiválóan megír egy-egy függvényt vagy modult, de nem látja át, hogyan fog egy 50 mikroszolgáltatásból álló rendszer 100 000 egyidejű felhasználó alatt viselkedni, hol lesz a szűk keresztmetszet, és hogyan lehet **költséghatékonyan** üzemeltetni. Ezt a rendszerszemléletet adja a mérnöki képzés."),
        ("3. Biztonság, adatvédelem és felelősség (Security & Compliance)",
         "Az AI által generált kódok statisztikailag gyakrabban tartalmaznak biztonsági réseket (pl. SQL injection, hibás jogosultságkezelés). Egy banknál, egészségügyi cégnél vagy nagyvállalatnál **egy diplomás mérnöknek kell aláírnia és felelősséget vállalnia** azért, hogy a rendszer biztonságos és auditálható."),
        ("4. A matematika és az AI belső működésének ismerete",
         "Aki csak kész AI-eszközöket nyomkod (promptol), az bármikor lecserélhető. Aki viszont érti a **lineáris algebrát, valószínűségszámítást, gépi tanulást (ML) és adatstruktúrákat**, az képes saját modelleket finomhangolni, optimalizálni a tokenköltségeket, és felépíteni magát az AI-infrastruktúrát."),
        ("5. A 'Vibe Coderek' bukása = A diplomás mérnökök aranykora",
         "Most rengetegen dobnak össze AI-val tákolt, átláthatatlan ('spaghetti') alkalmazásokat, amiket senki nem ért. 1–2 éven belül ezek a rendszerek összeroppannak a saját súlyuk alatt, és **pont a diplomás mérnökinformatikusokat fogják aranyáron megfizetni**, hogy rendet tegyenek és újraépítsék őket.")
    ]

    for d_title, d_text in diploma_arguments:
        with st.expander(d_title, expanded=True):
            st.markdown(d_text)

    st.info(
        "**Útravaló a fiúknak az egyetemre:** Ne a programozási nyelvek szintaxisát magoljátok be (azt az AI tényleg tudja), hanem **értsétek meg az alapokat**: "
        "hogyan működik a memória, a hálózat, az adatbázis, a biztonság és a matematika – és tanuljátok meg **irányítani az AI agenteket** úgy, mint egy építészmérnök a darukat!"
    )
 a Mérnökinfós diploma?"
])


with tab2:
    fte_agents_needed = 1.0 / net_substitution
    full_fte_agent_cost = sustainable_agent_price * fte_agents_needed

    st.subheader(f"🌍 Nemzetközi Összehasonlítás: 1 teljes munkavállaló (100%) kiváltásának ára")
    st.markdown(
        f"**Jelenlegi hatékonyság ({selected_role}):** 1 db AI Agent a munkaidő **{net_substitution*100:.0f}%-át** váltja ki "
        f"(napi {net_substitution*8:.1f} órát).\n\n"
        f"Ez azt jelenti, hogy **1 teljes emberi munkakör (100% / 1.0 FTE) kiváltásához {fte_agents_needed:.1f} db párhuzamos AI Agentre van szükség**, "
        f"aminek a fenntartható havi költsége **${full_fte_agent_cost:,.0f}/hó** (egyedi agent ár: ${sustainable_agent_price:,.0f}/hó)."
    )

    comp_rows = []
    for c_name, c_info in COUNTRIES.items():
        sal = c_info["salaries"][selected_role]
        saved_one_agent = sal * net_substitution
        full_fte_saving = sal - full_fte_agent_cost
        comp_rows.append({
            "Ország": c_name,
            "Teljes havi bér (100%)": f"${sal:,.0f}",
            f"Kiváltott bér (1 agent = {net_substitution*100:.0f}%)": f"${saved_one_agent:,.0f}",
            "1 db Agent ára": f"${sustainable_agent_price:,.0f}",
            "1 teljes ember (100%) kiváltási ára": f"${full_fte_agent_cost:,.0f}",
            "Nettó megtakarítás (1 teljes főre)": f"${full_fte_saving:,.0f}"
        })
    st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True)

    fig_comp = go.Figure()
    c_names = list(COUNTRIES.keys())
    full_salaries = [COUNTRIES[c]["salaries"][selected_role] for c in c_names]
    fte_costs = [full_fte_agent_cost for _ in c_names]

    fig_comp.add_trace(go.Bar(name='1 teljes emberi bérköltség (100% FTE)', x=c_names, y=full_salaries, marker_color='#2c3e50'))
    fig_comp.add_trace(go.Bar(name=f'{fte_agents_needed:.1f} db AI Agent ára (100% kiváltáshoz)', x=c_names, y=fte_costs, marker_color='#e74c3c'))
    fig_comp.update_layout(
        barmode='group',
        height=400,
        yaxis_title="USD / hó",
        title=f"1 teljes munkavállaló bére vs. 100%-os kiváltás AI-költsége ({net_substitution*100:.0f}%-os hatékonyságnál)"
    )
    st.plotly_chart(fig_comp, use_container_width=True)

    st.warning(
        f"**A nagy felismerés:** Ha a munkakiváltási arány csak **{net_substitution*100:.0f}%**, akkor 1 teljes munkavállaló pótlása "
        f"**${full_fte_agent_cost:,.0f}/hó** összegbe kerül a cégnek (önköltség + {profit_margin_pct}% profit mellett). "
        f"Magyarországon egy junior/medior fejlesztő teljes bére **${COUNTRIES['🇭🇺 Magyarország']['salaries'][selected_role]:,.0f}/hó** – "
        f"vagyis a profittal terhelt AI-ár mellett a megtérülés töredéke annak, mint amit az amerikai tech-média sugall!"
    )

with tab3:
    st.subheader("🧩 Az Ellentmondás Feloldása: Hogyan vált ki a Klarna '700 embert', miközben 1 agent csak ~0,45 főt ér?")
    st.markdown(
        "A tech-média egyik legnagyobb csúsztatása, hogy összekeveri a **vízszintes tranzakciós skálázódást** (egyszerű ügyfélszolgálati chat) "
        "a **függőleges, mély kontextusú szakmunkával** (szoftverfejlesztés, tervezés, elemzés)."
    )

    col_left, col_right = st.columns(2)
    with col_left:
        with st.expander("🚨 1. Esettanulmány: A 'Klarna-csapda' (Vízszintes skálázás)", expanded=True):
            st.markdown(
                "* **Független kérdések:** 10 000 ügyfél kérdezi meg egyszerre, hogy *'Hol van a csomagom?'*. A feladatok nem épülnek egymásra.\n"
                "* **Nem 1 agent volt, hanem több ezer párhuzamos hívás:** A tokenköltség a kérések számával együtt nőtt.\n"
                "* **Visszavételi hullám (Re-hiring):** A Klarna vezetése 2025-ben nyilvánosan elismerte, hogy a túlzott automatizáció miatt zuhant a minőség, ezért **újra élő embereket vettek fel**."
            )

    with col_right:
        with st.expander("🧠 2. Mérnöki valóság: Miért csak ~0,45 fő? (Amdahl-törvény)", expanded=True):
            st.markdown(
                "* **Az emberi agy a szűk keresztmetszet:** Hiába ír meg az AI 1 000 sor kódot 10 másodperc alatt, **egy embernek el kell olvasnia és jóvá kell hagynia**.\n"
                "* **Egymásra épülő lépések:** Egy szoftverben minden lépés az előzőre épül – egyetlen hiba az egész rendszert megállítja.\n"
                "* **Felelősség hiánya:** Az AI nem vállal jogi vagy üzleti felelősséget, ezért mindig kell egy ember a volánnál."
            )

    st.markdown("---")
    st.subheader("📐 Interaktív bizonyíték: A 'Hibaszorzódási Csapda' egy többlépéses Agentnél")
    st.markdown("Próbáljátok ki a csúszkákkal, mi történik a megbízhatósággal, ha az AI agentnek több egymásra épülő lépést kell önállóan végrehajtania:")

    s1, s2 = st.columns(2)
    steps = s1.slider("Egymásra épülő agent-lépések száma:", min_value=1, max_value=20, value=10)
    step_acc = s2.slider("Egyetlen lépés pontossága (%):", min_value=80, max_value=99, value=95) / 100.0

    chain_success = (step_acc ** steps) * 100
    st.metric(
        f"Hibátlan végeredmény esélye {steps} lépés után:",
        f"{chain_success:.1f}%",
        f"Emberi beavatkozás / hibakeresés szükséges: {100 - chain_success:.1f}%-ban",
        delta_color="inverse" if chain_success < 70 else "normal"
    )

    step_range = list(range(1, 21))
    probs = [(step_acc ** x) * 100 for x in step_range]
    fig_chain = go.Figure(data=[
        go.Scatter(x=step_range, y=probs, mode='lines+markers', name='Sikerességi valószínűség (%)', line=dict(color='#e74c3c', width=3))
    ])
    fig_chain.add_vline(x=steps, line_dash="dash", line_color="black", annotation_text=f"Jelenlegi folyamat ({steps} lépés)")
    fig_chain.update_layout(height=320, xaxis_title="Egymásra épülő lépések száma", yaxis_title="Hibátlan kimenet esélye (%)", yaxis_range=[0, 105])
    st.plotly_chart(fig_chain, use_container_width=True)

with tab4:
    st.subheader("🎯 Adatmegbízhatósági térkép: Mire alapozzuk a számokat?")
    st.markdown("Minden egyes változó forrása, hibahatára és pontos tudományos indoklása teljes terjedelemben:")

    reliability_items = [
        ("🟢 1. Nyers futtatási költség (Inference) — Hibahatár: ±15% (Tőzsdei tény)",
         "**Mire alapozzuk:** Az Anthropic S-1/A tőzsdei beadványai (2026) és a SemiAnalysis független hardver-mérései alapján a kiszolgálási (inference) bruttó árrés 70–85% között mozog. A Prompt Caching 90%-kal csökkenti az ismétlődő bemeneti tokenek költségét, a felhős GPU/TPU bérleti díjak pedig pontosan visszafejthetők."),
        ("🟢 2. Energiaköltség (Áram és hűtés) — Hibahatár: ±20% (Fizikai tény)",
         "**Mire alapozzuk:** Az Nvidia H100/B200 és az AWS Trainium chipek névleges wattfogyasztása, az adatközpontok átlagos PUE-mutatója (~1.15, vagyis a hűtés +15% energiát visz el), valamint az amerikai ipari áramár (~$0.08–$0.10/kWh) alapján 1 millió token legenerálása ~0.8–1.2 kWh energiát igényel."),
        ("🟡 3. Át nem hárított tanítási költség (Training) — Hibahatár: ±35% (Amortizációs becslés)",
         "**Mire alapozzuk:** A Morningstar és az Epoch AI elemzései szerint egy csúcsmodell betanítása 500M–1B+ dollárba kerül, és az Anthropic infrastruktúra-kiadásainak ~74%-át viszi el. Ez fix tétel: az 1 felhasználóra jutó havi amortizáció attól függ, hány millió fizető ügyfél között oszlik el, mielőtt a modell 12–18 hónap alatt elavul."),
        ("🟡 4. Munkakiváltási arány (15% – 65%) — Hibahatár: ±10–15% pont (Empirikus mérés)",
         "**Mire alapozzuk:** A METR RCT kontrollált kísérletei, az Anthropic Economic Index (több millió munkafolyamat elemzése) és a vállalati GitHub Copilot / Cursor mérések alapján. Kezdő használóknál a hibakeresés miatt lassulás is mérhető, míg rutinos, párhuzamos agent-használatnál a nettó nyereség 35–45% körül tetőzik."),
        ("🟣 5. Gyártói elvárt profitráta (+25–30%) — Pénzügyi sztenderd",
         "**Mire alapozzuk:** Egyetlen tőzsdei vagy intézményi befektetőkkel rendelkező technológiai cég sem működhet tartósan önköltségen. A felhő- és AI-infrastruktúra cégektől elvárt fenntartható nettó üzemi árrés minimum 25–30%, így a komoly vállalatoknak ezzel az árral kell kalkulálniuk.")
    ]

    for title, body in reliability_items:
        with st.expander(title, expanded=True):
            st.markdown(body)
with tab5:
    st.subheader(f"📉 Vállalati Létszám- és Leépítési Szimulátor ({selected_country})")
    st.info(f"**{country_data['culture_title']}:** {country_data['culture_desc']}")

    team_size = st.slider("Szimulált vállalati csapat / részleg létszáma (fő):", min_value=10, max_value=1000, value=100, step=10)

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
    st.subheader(f"🤔 Miért csak ~{direct_layoff_rate*100:.0f}% a leépítés, ha {net_substitution*100:.0f}% munkaidőt spórolnak meg?")
    st.markdown("A felszabaduló kapacitást a cégek többsége nem költségcsökkentésre, hanem gyorsabb növekedésre fordítja. Ennek négy fő oka van:")

    why_not_more_layoffs = [
        ("1. A Jevons-paradoxon (A 'végtelen backlog' törvénye)", "Minden cégnél van egy 2–3 évre előre betelt kívánságlista (backlog) olyan fejlesztésekből és termékekből, amikre eddig azért nem volt keret, mert drága volt a munkaóra. Ha az AI olcsóbbá teszi a munkát, a cég nem elküldi az embereket, hanem végre megvalósítja a félretett projekteket."),
        ("2. Versenykényszer (Ha leépítesz, a konkurencia lehagy)", "Ha 'A' cég bevezeti az AI-t és kirúgja a csapata felét, ugyanannyit termel, mint eddig. Ha 'B' cég megtartja a csapatát AI mellett, kétszer annyi új terméket dob piacra, és fél év alatt elszívja az ügyfeleket 'A' cég elől."),
        ("3. Nem lehet 'fél embert' kirúgni (Tudástöredezettség)", "Egy 10 fős csapatban a 45%-os időmegtakarítás papíron 4,5 ember, de a rendszerekhez tartozó üzleti tudás és ügyfélkapcsolat 10 ember fejében van. Ha elküldenek 4 embert, eltűnik a szaktudás 40%-a, amit az AI nem pótol."),
        ("4. A kirúgás és visszavétel brutális ára", "Európában egy szakember elbocsátása (végkielégítés, felmondási idő) több havi bér, egy új ember felvétele és betanítása pedig 6–9 hónap veszteség. Ezért a cégek először csak létszámstopot vezetnek be, és nem kockáztatnak tömeges kirúgással.")
    ]

    for w_title, w_text in why_not_more_layoffs:
        with st.expander(w_title, expanded=True):
            st.markdown(w_text)

    st.markdown("---")
    st.subheader("🌍 Országspecifikus elbocsátási és munkakultúra összehasonlítás")

    culture_cards = [
        ("🇺🇸 USA — 'At-Will' azonnali elbocsátás", "**Munkajogi keret:** Azonnali, indoklás nélküli felmondási lehetőség és extrém magas tech-bérek. **Vállalati reakció:** Gyors, látványos leépítések a negyedéves profitcélokért, majd csendes visszavétel (re-hiring), amikor kiderülnek az AI korlátai."),
        ("🇩🇪 Németország — Szigorú felmondásvédelem és Üzemi Tanács", "**Munkajogi keret:** Erős munkajog (Kündigungsschutz) és Üzemi Tanács (Betriebsrat). **Vállalati reakció:** A kirúgás túl drága és lassú; szinte csak létszámstoppal, nyugdíjazással és belső átképzéssel csökkentik a létszámot."),
        ("🇸🇪 Svédország — Skandináv konszenzus és átképzés", "**Munkajogi keret:** 90% feletti szakszervezeti arány és állami-vállalati átképzési alapok (Trygghetsråden). **Vállalati reakció:** Nem utcára teszik az embereket, hanem magasabb hozzáadott értékű pozíciókba képzik át őket."),
        ("🇭🇺 Magyarország — Alacsonyabb bérköltség és árérzékenység", "**Munkajogi keret:** Közepes felmondásvédelem, de a nyugat-európainál jóval alacsonyabb bérköltség. **Vállalati reakció:** Mivel a magyar bér alacsonyabb, a profittal növelt AI-ár kevésbé éri meg – főleg a pályakezdő felvételek lassulnak le, tömeges AI-kirúgás ritka.")
    ]

    for c_title, c_text in culture_cards:
        with st.expander(c_title, expanded=True):
            st.markdown(c_text)
with tab6:
    st.subheader("🎓 Miért NEM értéktelen a mérnökinformatikus diploma az AI-korszakban? (Üzenet a fiúknak)")
    st.success(
        "**A legfontosabb igazság:** Az AI nem a mérnököket teszi feleslegessé, hanem a *'szintaxis-gépelőket'* (akik csak favágó kódot másolnak StackOverflow-ról). "
        "Minél több kódot generál az AI, annál nagyobb szükség van olyan mérnökökre, akik értik, **mi történik a motorháztető alatt**."
    )

    st.markdown("### 📊 Hogyan alakul át egy mérnökinformatikus munkája? (2022 vs. 2027+)")
    fig_edu = go.Figure(data=[
        go.Bar(name='2022 (AI előtt)', x=['Szintaxis és favágó kódírás', 'Rendszertervezés és architektúra', 'Hibakeresés, biztonság, auditálás', 'Üzleti probléma megértése'], y=[55, 20, 15, 10], marker_color='#95a5a6'),
        go.Bar(name='2027+ (AI Agent korszak)', x=['Szintaxis és favágó kódírás', 'Rendszertervezés és architektúra', 'Hibakeresés, biztonság, auditálás', 'Üzleti probléma megértése'], y=[10, 35, 35, 20], marker_color='#2980b9'),
    ])
    fig_edu.update_layout(barmode='group', height=380, yaxis_title="Munkaidő megoszlása (%)", title="A mérnöki tudás súlypontjának eltolódása")
    st.plotly_chart(fig_edu, use_container_width=True)

    st.markdown("### 🛡️ 5 kőkemény érv, amiért a mérnökinfós diploma most értékelődik fel igazán:")

    diploma_arguments = [
        ("1. A '80%-os fal' és a mély hibakeresés (Debugging)",
         "Az AI 10 másodperc alatt megír 500 sor kódot, de amikor egy éles rendszerben memóriaszivárgás, versenyhelyzet (race condition) vagy adatbázis-holtpont lép fel, az AI gyakran csak körbe-körbe hallucinál. Csak az tudja megtalálni és kijavítani a hibát, aki **tanult operációs rendszereket, hálózatokat, adatbázis-kezelést és algoritmuselméletet**."),
        ("2. Rendszerarchitektúra és skálázhatóság (A 'Nagy Kép')",
         "Egy AI agent kiválóan megír egy-egy függvényt vagy modult, de nem látja át, hogyan fog egy 50 mikroszolgáltatásból álló rendszer 100 000 egyidejű felhasználó alatt viselkedni, hol lesz a szűk keresztmetszet, és hogyan lehet **költséghatékonyan** üzemeltetni. Ezt a rendszerszemléletet adja a mérnöki képzés."),
        ("3. Biztonság, adatvédelem és felelősség (Security & Compliance)",
         "Az AI által generált kódok statisztikailag gyakrabban tartalmaznak biztonsági réseket (pl. SQL injection, hibás jogosultságkezelés). Egy banknál, egészségügyi cégnél vagy nagyvállalatnál **egy diplomás mérnöknek kell aláírnia és felelősséget vállalnia** azért, hogy a rendszer biztonságos és auditálható."),
        ("4. A matematika és az AI belső működésének ismerete",
         "Aki csak kész AI-eszközöket nyomkod (promptol), az bármikor lecserélhető. Aki viszont érti a **lineáris algebrát, valószínűségszámítást, gépi tanulást (ML) és adatstruktúrákat**, az képes saját modelleket finomhangolni, optimalizálni a tokenköltségeket, és felépíteni magát az AI-infrastruktúrát."),
        ("5. A 'Vibe Coderek' bukása = A diplomás mérnökök aranykora",
         "Most rengetegen dobnak össze AI-val tákolt, átláthatatlan ('spaghetti') alkalmazásokat, amiket senki nem ért. 1–2 éven belül ezek a rendszerek összeroppannak a saját súlyuk alatt, és **pont a diplomás mérnökinformatikusokat fogják aranyáron megfizetni**, hogy rendet tegyenek és újraépítsék őket.")
    ]

    for d_title, d_text in diploma_arguments:
        with st.expander(d_title, expanded=True):
            st.markdown(d_text)

    st.info(
        "**Útravaló a fiúknak az egyetemre:** Ne a programozási nyelvek szintaxisát magoljátok be (azt az AI tényleg tudja), hanem **értsétek meg az alapokat**: "
        "hogyan működik a memória, a hálózat, az adatbázis, a biztonság és a matematika – és tanuljátok meg **irányítani az AI agenteket** úgy, mint egy építészmérnök a darukat!"
    )


