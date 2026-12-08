"""Mobile-friendly Streamlit prototype. SIMULATED DATA ONLY."""
from datetime import date, timedelta
import csv
import io
import streamlit as st
from engine import sample_legs, search, names_for_codes

st.set_page_config(page_title="EuroBonus Finder – demo", page_icon="✈️", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1050px; padding-top: 1.3rem; padding-bottom: 4rem}
div[data-testid="stMetric"] {border:1px solid #dfe5ec; border-radius:14px; padding:14px}
h1 {letter-spacing:-.03em}
</style>
""", unsafe_allow_html=True)

st.title("✈️ EuroBonus Finder")
st.caption("Mobilvänlig förhandsversion – SAS EuroBonus / SkyTeam")
st.error("🧪 ENDAST TESTDATA – inga verkliga bonusplatser, bokningsbara resor eller verifierade poängpriser visas.")
st.info("Testa gränssnittet och filtren. Voucherberäkningen är ett förenklat matematiskt demoestimat och speglar inte SAS officiella regler.")

with st.sidebar:
    st.header("🔎 Din bevakning")
    st.text_input("Avreseflygplats", value="ARN · Stockholm Arlanda", disabled=True)
    people = st.number_input("Antal resenärer", min_value=1, max_value=9, value=2, step=1)
    budget = st.number_input("Max totalpoäng", min_value=0, max_value=2_000_000, value=170000, step=10000)
    min_nights, max_nights = st.slider("Reslängd (nätter)", min_value=1, max_value=35, value=(7, 21))
    horizon = st.slider("Sök framåt (dagar)", min_value=30, max_value=365, value=365, step=5)
    voucher = st.selectbox("Voucher (förenklad testmodell)", ["Amex Premium", "Ingen voucher"])
    st.caption("Classic/Elite visas inte som val förrän giltighets- och partnerregler har verifierats.")
    cabins = st.multiselect("Resklass", ["Economy", "Premium Economy", "Business"], default=["Economy", "Premium Economy"])
    names = names_for_codes()
    selected = st.multiselect("Destinationer", options=list(names), format_func=lambda x: f"{names[x]} ({x})")
    st.divider()
    st.subheader("Fler filter")
    earliest = date.today()
    latest = earliest + timedelta(days=365)
    from_date = st.date_input("Tidigaste avresa", value=earliest, min_value=earliest, max_value=latest)
    to_date = st.date_input("Senaste avresa", value=latest, min_value=earliest, max_value=latest)
    airlines = st.multiselect("Flygbolag (demo)", sorted({x.airline for x in sample_legs()}))
    min_seats = st.number_input("Minsta antal lediga platser", min_value=1, max_value=9, value=2)
    sort_by = st.selectbox("Sortera efter", ["Lägsta poäng", "Tidigaste avresa", "Flest platser"])
    search_clicked = st.button("Sök testresor", type="primary", use_container_width=True)

if "searched" not in st.session_state:
    st.session_state.searched = True
if search_clicked:
    st.session_state.searched = True

if from_date > to_date:
    st.error("Tidigaste avresa måste infalla före senaste avresa.")
    st.stop()

rows = search(
    sample_legs(),
    people=int(people), budget=int(budget),
    min_nights=min_nights, max_nights=max_nights,
    max_days=horizon, voucher=voucher, cabins=cabins, destinations=selected,
    departure_from=from_date, departure_to=to_date, airlines=airlines,
    min_seats=min_seats, sort_by=sort_by,
)
a, b, c = st.columns(3)
a.metric("Matchningar", len(rows))
b.metric("Poängbudget", f"{budget:,}".replace(",", " "))
c.metric("Resenärer", people)
st.subheader("Hittade testresor")
if not rows:
    st.warning("Inga simulerade resor matchar filtren. Prova fler resklasser, längre reslängd eller högre budget.")
else:
    for row in rows:
        city = names.get(row["Destination"], row["Destination"])
        with st.container(border=True):
            left, right = st.columns([3, 2])
            with left:
                st.markdown(f"#### 🌍 {city} ({row['Destination']})")
                st.write(f"📆 {row['Utresa']} – {row['Hemresa']} · {row['Nätter']} nätter")
                st.caption(f"{row['Flygbolag']} · {row['Kabin']} · {row['Platser']} simulerade platser")
            with right:
                st.metric("Demoestimat – totalt", f"{row['Poäng (demoestimat)']:,} p".replace(",", " "))
                st.caption("Inte ett erbjudande eller ett bokningspris")
    csv_buffer = io.StringIO()
    csv_writer = csv.DictWriter(csv_buffer, fieldnames=rows[0].keys(), delimiter=";", lineterminator="\\n")
    csv_writer.writeheader()
    csv_writer.writerows(rows)
    st.download_button(
        "Ladda ner simulerade resultat (CSV)",
        data="\\ufeff" + csv_buffer.getvalue(),
        file_name="eurobonus-demo-testdata.csv",
        mime="text/csv",
        use_container_width=True,
    )
st.divider()
st.caption("Utvecklingsdemo • ingen autentisering, verklig API-koppling eller schemalagd bevakning • Inga inmatade uppgifter sparas permanent.")
