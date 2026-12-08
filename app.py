"""Mobile-friendly Streamlit prototype. SIMULATED DATA ONLY."""
from datetime import date, timedelta
import csv
import io
import hmac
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
    csv_writer = csv.DictWriter(csv_buffer, fieldnames=rows[0].keys(), delimiter=";", lineterminator="\n")
    csv_writer.writeheader()
    csv_writer.writerows(rows)
    st.download_button(
        "Ladda ner simulerade resultat (CSV)",
        data="\ufeff" + csv_buffer.getvalue(),
        file_name="eurobonus-demo-testdata.csv",
        mime="text/csv",
        use_container_width=True,
    )
st.divider()
st.caption("Utvecklingsdemo • ingen autentisering, verklig API-koppling eller schemalagd bevakning • Inga inmatade uppgifter sparas permanent.")

st.divider()
st.header("🔌 Verklig datakälla – API-test")
st.warning("Separat API-läge. Seats.aero visar **cachad** EuroBonus-tillgänglighet, inte verifierade bokningsbara biljetter. Inga voucheravdrag görs på dessa uppgifter.")
from provider import fetch_cached_awards, ProviderError

try:
    seats_api_key = st.secrets.get("SEATS_API_KEY", "")
    live_access_password = st.secrets.get("LIVE_TEST_PASSWORD", "")
except (FileNotFoundError, KeyError):
    seats_api_key = ""
    live_access_password = ""

if not seats_api_key or not live_access_password:
    st.info("För att testa verklig data behöver du ett Seats.aero-konto med API-åtkomst. Lägg nyckeln i Streamlit → App settings → Secrets. Klistra aldrig in nyckeln i GitHub eller i appens sökfält.")
    st.markdown("[Läs säker konfiguration och begränsningar](https://github.com/projmakonsultab/eurobonus-finder/blob/main/docs/LIVE_DATA.md)")
else:
    entered_password = st.text_input("Åtkomstkod för API-test", type="password", key="live_access_code")
    if not entered_password or not hmac.compare_digest(entered_password, live_access_password):
        st.info("Ange din privata åtkomstkod för att låsa upp API-testet. Ingen API-begäran görs utan rätt kod.")
        st.stop()
    st.success("API-åtkomst upplåst. Anrop görs först när du klickar på sökknappen.")
    live_destination = st.selectbox("Testa en destination", list(names), format_func=lambda x: f"{names[x]} ({x})", key="live_destination")
    first = date.today()
    last = first + timedelta(days=365)
    live_start = st.date_input("Från datum", value=first + timedelta(days=14), min_value=first, max_value=last, key="live_start")
    live_end = st.date_input("Till datum", value=first + timedelta(days=28), min_value=first, max_value=last, key="live_end")
    live_people = st.selectbox("Antal resenärer i API-sökningen", [1, 2], index=1)
    if st.button("Hämta cachad EuroBonus-data (1 API-anrop)", type="secondary"):
        if live_start > live_end:
            st.error("Datumintervallet är ogiltigt.")
        else:
            try:
                with st.spinner("Frågar Seats.aero efter cachade resultat..."):
                    awards, partial = fetch_cached_awards(
                        seats_api_key, "ARN", live_destination, live_start, live_end,
                        people=live_people
                    )
            except ProviderError as error:
                st.error(str(error))
            else:
                if partial:
                    st.warning("API-resultatet kan vara ofullständigt. Bara första sidan hämtas.")
                if not awards:
                    st.info("API:t gav inga matchande poster i den hämtade sidan. Det bevisar inte att inga bonusplatser finns hos SAS.")
                else:
                    st.caption(f"{len(awards)} cachade enkelreseposter. Poängvärden avser vad leverantören rapporterar per person, före eventuell voucher. Skatter och avgifter ingår inte.")
                    st.dataframe([item.as_row() for item in awards], use_container_width=True, hide_index=True)
                st.info("Kontrollera alltid flyg, kabin, 2 platser, poängpris och voucher i SAS bokningsflöde innan du bokar.")
