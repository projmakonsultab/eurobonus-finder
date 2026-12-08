# ✈️ EuroBonus Finder

**Första körbara testversionen – endast simulerade bonusresor.**

Mobilvänlig Streamlit-webbapp för att testa användargränssnitt och grundläggande sökfilter för SAS EuroBonus och SkyTeam. Repot är privat. Ingen verklig bonusresa kan hittas, verifieras eller bokas i detta läge.

## Testa direkt i Safari på iPhone

1. Öppna [Streamlit Community Cloud](https://share.streamlit.io/) och logga in med GitHub-kontot.
2. Välj **Create app → Deploy a public app from GitHub** eller motsvarande GitHub-driftsättning i din arbetsyta.
3. Ge Streamlit behörighet till det **privata** repot vid behov.
4. Välj repository `projmakonsultab/eurobonus-finder`, branch `main`, main file path `app.py`.
5. Klicka på **Deploy**. När Streamlit ger dig en `*.streamlit.app`-adress: öppna den i Safari på iPhone.
6. Under appens åtkomstinställningar: **behåll appen privat** om du inte uttryckligen vill dela den. Privat GitHub-repo betyder inte alltid automatiskt privat webbapp.

Du behöver **inte** ladda ner ZIP, installera Python eller ha en dator påslagen. En Streamlit Community Cloud-app från privat repository blir normalt privat för utvecklarna, men kontrollera åtkomstinställningen efter publicering.

**OBS:** Jag kan inte publicera denna app i ditt Streamlit-konto utan att du själv genomför GitHub-inloggning och godkänner åtkomst hos Streamlit. Ingen skarp URL finns innan dess.

## Dator (valfritt)

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Tester utan extra beroenden:

```bash
python -m unittest discover -s tests -v
```

## Vad som fungerar i testläget

- Sökfilter: ARN, antal resenärer, maxpoäng, nätter, upp till ett år, kabinklass, voucher och valda destinationer.\n- Utökade filter: tidigaste/senaste avresa, flygbolag, minsta antal platser och sortering.\n- Voucherlägen i demot är Premium och ingen voucher; andra voucherregelverk är avsiktligt inte aktiverade före verifiering.
- Matchning av simulerad utresa och hemresa till samma destination.
- Tydligt markerade resultat och nedladdningsbar test-CSV.
- Automatiska Python-tester via GitHub Actions.

## Viktiga begränsningar

- Alla flyg, poäng, platser och resdatum är **syntetiska**. Ingen live-API-anslutning finns.
- Voucherberäkningen är **en förenklad demo**, inte verifierad mot SAS officiella regler, tillgänglighet, skatter eller avgifter.
- Inget konto eller inloggning i själva appen, ingen beständig databas, ingen automatisk bevakning, ingen e-post eller push.
- Välj inte offentlig drift för framtida funktioner som innehåller personliga uppgifter förrän riktig autentisering och säkerhet finns.
- Klistra aldrig in lösenord, API-nycklar eller sessionstoken i GitHub eller i den här demoversionen.

## Nästa tekniska utvecklingssteg

Verifierad och tillåten datakälla, korrekta SAS-poäng-/voucherregler, användarinloggning, beständig databas, schemalagda sökningar och säkra notiser. GitHub Actions testar endast programlogiken, inte webbgränssnitt i en webbläsare eller verklig bonusresedata.

**Senaste projektstatus:** testbar demo för webbdrift förberedd; driftsättning kräver användarens Streamlit-godkännande.


## Valfritt test med verkliga cachedata

En separat, manuell Seats.aero-anslutning är implementerad. Den kräver **din egen API-nyckel**, som läggs i privata Streamlit Secrets; ingen nyckel ska läggas i GitHub. Appen frågar bara leverantören efter cacheposter för en vald destination när du klickar på knappen. Den ger inte garanterade bokningsbara resor, verifierade returresor eller voucherpriser.

[Instruktioner för API-åtkomst, säkerhet och begränsningar](docs/LIVE_DATA.md).
