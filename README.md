# EuroBonus Finder

Privat utvecklingsprojekt för att bevaka SAS EuroBonus-bonusresor, inklusive berättigade SkyTeam-partners.

## Mål
- Svensk, mobilanpassad webbapp (iPhone/Safari och dator).
- Sökkriterier: avresa från ARN, två vuxna, valfria destinationer, reslängd 7–21 dagar och upp till 12 månader framåt.
- Poängbudget: upp till 170 000 poäng totalt efter tillämplig Amex 2-for-1-voucher.
- Filtrering på resklass, voucherregler, datum och destination.
- Automatiserad bevakning, historik och notiser.
- Säker personlig inloggning och molndrift utan att privat dator behöver vara igång.

## Status
Repositoryt har initierats. Den tidigare utvecklingskodens ZIP-arkiv har **inte** överförts hit ännu. Funktionerna ovan är mål, inte verifierad levererad funktionalitet.

## Viktiga begränsningar
- Verklig bonusresedata kräver tillåten API-åtkomst och skarpa integrationstester.
- Voucherregler, poängtabeller och partnerbehörighet måste verifieras mot SAS innan priser kan visas som verkliga.
- Testdata måste märkas tydligt som simulerade.
- Lagra aldrig API-nycklar, lösenord, sessionstoken eller databaser med personuppgifter i Git.

## Nästa steg
1. För över den senaste utvecklingskodbasen.
2. Kör tester och åtgärda eventuella fel.
3. Bygg säkra integrationer och autentisering.
4. Publicera en skyddad testmiljö för iPhone.
