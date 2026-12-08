# Live-datakälla (valfri, kräver eget konto)

**Seats.aero** har ett dokumenterat Partner API med SAS EuroBonus som program (`eurobonus`). Data i `/partnerapi/search` är **cachade**, inte en garanti för bokningsbara platser. SAS måste bekräfta resultat och voucherpriser i sitt bokningsflöde.

API-referenser:
- https://developers.seats.aero/reference/getting-started-p
- https://developers.seats.aero/reference/cached-search
- https://developers.seats.aero/reference/concepts-copy
- https://www.sas.se/eurobonus/betalkort/amex-voucher

## Konfigurera privat i Streamlit

1. Ordna ett Seats.aero-konto med **API-åtkomst enligt deras gällande villkor**.
2. Öppna din publicerade app i Streamlit Community Cloud → Manage app → Settings → Secrets.
3. Ange i Secrets (aldrig i GitHub):

```toml
SEATS_API_KEY = "din-egna-API-nyckel"
LIVE_TEST_PASSWORD = "ett-starkt-unikt-lösenord-för-api-testet"
```

4. Spara och starta om appen vid behov. Välj fliken **API-test (Seats.aero)** i appen.

Appen gör högst **ett** cache-sökanrop per klick i den fliken. En destination och datumperiod åt gången (minskar risk för API-kostnader). Läs API-leverantörens aktuella abonnemangsvillkor och anropsgränser innan användning.

Visningen ger endast **enskilda enkelresor** för economy/business när källan har explicit två eller fler platser och ett känt poängpris. Premium Economy returneras inte som säkerställd av nuvarande EuroBonus Y/J-kontrakt; appen tillämpar **ingen voucher** på API-resultat och sätter inte ihop eller prissätter riktiga tur-och-returer. SkyTeam-berättigande, bokningsbarhet, ruttens segment, skatter/avgifter och voucherpriser måste verifieras hos SAS innan bokning.

Om API-nyckel saknas, förblir demosökning aktiv och fliken för API-test visar ett tydligt konfigurationsmeddelande. Ingen lösenordsinloggning i appen eller automatisk bevakning är implementerad. 

**Säkerhet:** API-testet är skyddat av en separat lösenordskontroll, men detta är inte fullständig användarautentisering eller ett skydd mot automatiserade lösenordsgissningar. Se även till att den publicerade appen har begränsad åtkomst. Den är inte avsedd för offentlig drift med API-nyckel. Ändra repo till privat vid behov.\n