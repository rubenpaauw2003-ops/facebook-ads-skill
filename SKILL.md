---
name: facebook-ads
description: Manage Facebook/Instagram ad campaigns via the Meta Marketing API. Use this skill whenever the user wants to create, update, or read Meta ads — campaigns, ad sets, creatives, images, videos, captions, dynamic variations, or performance insights. Also trigger when the user asks about ad results, wants to upload media, set up targeting, or build a new campaign structure. The skill contains ready-to-run Python scripts for every common operation.
---

# Facebook Ads Skill

Python scripts voor de Meta Marketing API. Elke bewerking is een los script — kopieer, pas aan, run.

## Onboarding wizard — voer dit altijd uit bij eerste gebruik

Zodra deze skill wordt geladen, controleer je direct of de configuratie compleet is. Loop de volgende stappen in volgorde af en stop niet totdat alles is ingevuld.

### Stap 1 — System user token
Controleer of `META_ADS_API` aanwezig is in `.env`.

**Als het ontbreekt:**
Leg uit hoe de gebruiker een system user token aanmaakt:
1. Ga naar developers.facebook.com. Maak een nieuwe app aan (type: Business). Voeg het product "Marketing API" toe.
2. Ga naar business.facebook.com → Instellingen → Gebruikers → Systeemgebruikers. Maak een systeemgebruiker aan met admin-rol.
3. Voeg het advertentieaccount én de Facebook-pagina toe als assets aan die systeemgebruiker.
4. Klik op "Token genereren". Selecteer de app en kies: `ads_management`, `ads_read`, `pages_manage_ads`, `pages_read_engagement`.
5. Kopieer het token. Dit token verloopt nooit.

Vraag daarna: "Plak je token hier, dan sla ik hem op."
Schrijf het token naar `.env` als `META_ADS_API=<token>`.

**Als het aanwezig is:** ga door naar stap 2.

### Stap 2 — Account ID en Page ID automatisch ophalen
Controleer of `META_ADS_ACCOUNT_ID` en `META_PAGE_ID` aanwezig zijn in `.env`.

**Als een van beide ontbreekt:**
Zeg: "Ik haal je account ID en page ID automatisch op."
Voer uit: `python configure.py`
Dit script haalt beide waardes op via de API en schrijft ze naar `.env`. De gebruiker hoeft niets op te zoeken.

**Als beide aanwezig zijn:** ga door naar stap 3.

### Stap 3 — Bedrijfsinfo
Controleer of `COMPANY_NAME` aanwezig is in `.env`.

**Als het ontbreekt:** stel de volgende vragen één voor één en sla de antwoorden op in `.env`:
- "Wat is je bedrijfsnaam?" → `COMPANY_NAME`
- "Wat is je website URL?" → `WEBSITE_URL`
- "Heb je een privacy policy URL? (nodig voor lead forms, optioneel)" → `PRIVACY_URL` — als ze geen antwoord geven, sla dit stap over
- "Wat is je bedankpagina na het invullen van een formulier? (optioneel)" → `FOLLOWUP_URL` — optioneel

### Stap 4 — Verbinding verifiëren
Voer uit: `python setup.py`
Als dit slaagt: meld dat alles werkt en vraag wat ze willen doen.
Als dit faalt: toon de foutmelding en help de gebruiker het probleem oplossen.

---

## Setup (handmatig, als alternatief voor de wizard)

```
META_ADS_API=<system_user_token>
META_ADS_ACCOUNT_ID=act_XXXXXXXXXX
META_PAGE_ID=<facebook_page_id>
COMPANY_NAME=Mijn Bedrijf
WEBSITE_URL=https://mijnwebsite.nl
PRIVACY_URL=https://mijnwebsite.nl/privacy
FOLLOWUP_URL=https://mijnwebsite.nl/bedankt
```

## API versie

Zit in `setup.py` als `API_VERSION`. Huidige stabiele versie: `v21.0`.
Check https://developers.facebook.com/docs/graph-api/changelog voor de nieuwste versie.

## Bestanden

| Bestand | Wat het doet |
|---|---|
| `configure.py` | Eenmalige setup — haalt account ID en page ID op via token |
| `setup.py` | Client config, token laden, reusable helpers |
| `01_campaigns.py` | Campagnes aanmaken, lezen, pauzeren, verwijderen |
| `02_adsets.py` | Ad sets met targeting, budget en planning |
| `03_creatives.py` | Ad creatives voor afbeelding- en video-advertenties |
| `04_ads.py` | Ads aanmaken en beheren, preview genereren |
| `05_media.py` | Afbeeldingen en video's uploaden |
| `06_insights.py` | Prestaties ophalen (impressies, kliks, spend, leads) |
| `07_variations.py` | Dynamic creative — meerdere variaties automatisch testen |
| `08_captions.py` | Ondertitels toevoegen aan video-advertenties |
| `09_leadforms.py` | Lead forms aanmaken en leads ophalen |
| `diagnose.py` | Diagnostisch script — waarom geeft mijn campagne geen geld uit? |

## Campagne-hiërarchie

```
Campaign (objective + budget type)
  └── Ad Set (targeting + budget + planning)
        └── Ad (creatief + status)
              └── Ad Creative (afbeelding/video + tekst + CTA)
```

Altijd in deze volgorde aanmaken. Je hebt de ID van de vorige stap nodig voor de volgende.

## Veelgebruikte objectives

| Objective | Gebruik voor |
|---|---|
| `OUTCOME_LEADS` | Leadgeneratie |
| `OUTCOME_TRAFFIC` | Websiteverkeer |
| `OUTCOME_ENGAGEMENT` | Bereik en interactie |
| `OUTCOME_SALES` | Conversies / verkoop |
| `OUTCOME_AWARENESS` | Naamsbekendheid |

## Notities

- Budgetten altijd in **centen** (€10 = `1000`)
- Status bij aanmaken altijd op `PAUSED` zetten — handmatig activeren na controle
- Ad account ID heeft altijd prefix `act_`
- System user tokens verlopen niet

---

## System user token aanmaken

Je hebt dit eenmalig nodig.

1. Ga naar [developers.facebook.com](https://developers.facebook.com) en maak een nieuwe app aan (type: Business). Voeg het product "Marketing API" toe.

2. Ga naar [business.facebook.com](https://business.facebook.com) → Instellingen → Gebruikers → Systeemgebruikers. Maak een nieuwe systeemgebruiker aan met admin-rol.

3. Voeg je advertentieaccount en Facebook-pagina toe als assets aan die systeemgebruiker.

4. Klik op "Token genereren". Selecteer je app en kies de volgende permissies:
   - `ads_management`
   - `ads_read`
   - `pages_manage_ads`
   - `pages_read_engagement`

5. Kopieer het token en zet het in je .env als `META_ADS_API`. Dit token verloopt nooit.
