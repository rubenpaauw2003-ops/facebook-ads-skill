"""
Diagnostisch script — waarom geeft de campagne geen geld uit?
Controleert: account, campagnes, ad sets, ads, en betaalstatus.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from setup import get, ACCOUNT_ID


def diagnose():
    print("=" * 60)
    print("META ADS DIAGNOSE")
    print("=" * 60)

    # 1. Account status
    print("\n[1] ACCOUNT STATUS")
    account = get(ACCOUNT_ID, {
        "fields": "name,account_status,disable_reason,amount_spent,spend_cap,balance,currency,funding_source_details"
    })
    print(f"  Naam:           {account.get('name')}")
    status_map = {1: "ACTIVE", 2: "DISABLED", 3: "UNSETTLED", 7: "PENDING_RISK_REVIEW",
                  8: "PENDING_SETTLEMENT", 9: "IN_GRACE_PERIOD", 100: "PENDING_CLOSURE",
                  101: "CLOSED", 201: "ANY_ACTIVE", 202: "ANY_CLOSED"}
    acct_status = account.get("account_status")
    print(f"  Status:         {status_map.get(acct_status, acct_status)}")
    if account.get("disable_reason"):
        print(f"  Reden disabled: {account.get('disable_reason')}")

    spend_cap = account.get("spend_cap")
    amount_spent = account.get("amount_spent", 0)
    currency = account.get("currency", "EUR")
    print(f"  Uitgegeven:     {int(amount_spent)/100:.2f} {currency}")
    if spend_cap and int(spend_cap) > 0:
        print(f"  Spend cap:      {int(spend_cap)/100:.2f} {currency}")
        if int(amount_spent) >= int(spend_cap):
            print("  !! SPEND CAP BEREIKT — account geeft niets meer uit")
    else:
        print("  Spend cap:      geen")

    funding = account.get("funding_source_details", {})
    if funding:
        print(f"  Betaalmethode:  {funding.get('type', 'onbekend')} — {funding.get('display_string', '')}")
    else:
        print("  Betaalmethode:  NIET GEVONDEN — mogelijk de oorzaak!")

    # 2. Campagnes
    print("\n[2] CAMPAGNES")
    campaigns = get(f"{ACCOUNT_ID}/campaigns", {
        "fields": "id,name,status,effective_status,objective,daily_budget,lifetime_budget,spend_cap,start_time,stop_time",
        "limit": 20,
    })
    active_campaigns = []
    for c in campaigns.get("data", []):
        eff = c.get("effective_status", c.get("status"))
        marker = ">" if eff == "ACTIVE" else " "
        db = c.get("daily_budget")
        lb = c.get("lifetime_budget")
        budget_str = f"dagelijks €{int(db)/100:.2f}" if db else (f"lifetime €{int(lb)/100:.2f}" if lb else "geen budget")
        print(f"  {marker} [{eff}] {c['name']}")
        print(f"       ID: {c['id']} | {budget_str}")
        if c.get("stop_time"):
            print(f"       Eindtijd: {c['stop_time']}")
        if eff == "ACTIVE":
            active_campaigns.append(c)

    if not active_campaigns:
        print("  Geen actieve campagnes gevonden.")
        return

    # 3. Ad Sets per actieve campagne
    print("\n[3] AD SETS")
    active_adsets = []
    for campaign in active_campaigns:
        print(f"\n  Campagne: {campaign['name']}")
        adsets = get(f"{campaign['id']}/adsets", {
            "fields": "id,name,status,effective_status,daily_budget,lifetime_budget,optimization_goal,start_time,end_time,targeting,bid_amount,bid_strategy",
            "limit": 20,
        })
        for a in adsets.get("data", []):
            eff = a.get("effective_status", a.get("status"))
            marker = ">" if eff == "ACTIVE" else " "
            db = a.get("daily_budget")
            lb = a.get("lifetime_budget")
            budget_str = f"€{int(db)/100:.2f}/dag" if db else (f"€{int(lb)/100:.2f} lifetime" if lb else "GEEN BUDGET")
            print(f"    {marker} [{eff}] {a['name']}")
            print(f"         ID: {a['id']} | budget: {budget_str}")
            print(f"         Optimization: {a.get('optimization_goal', '?')}")
            if a.get("start_time"):
                print(f"         Start: {a['start_time']}")
            if a.get("end_time"):
                print(f"         Einde: {a['end_time']}")
            targeting = a.get("targeting", {})
            geo = targeting.get("geo_locations", {})
            if geo:
                countries = geo.get("countries", [])
                custom = geo.get("custom_locations", [])
                if countries:
                    print(f"         Geo: {', '.join(countries)}")
                elif custom:
                    loc = custom[0]
                    print(f"         Geo: {loc.get('radius')} km radius rond ({loc.get('latitude')}, {loc.get('longitude')})")
            age_min = targeting.get("age_min")
            age_max = targeting.get("age_max")
            if age_min or age_max:
                print(f"         Leeftijd: {age_min or '?'}-{age_max or '?'}")
            if eff == "ACTIVE":
                active_adsets.append(a)
            elif eff == "PAUSED":
                print("         !! AD SET IS GEPAUZEERD terwijl campagne actief is")
            elif eff in ("PENDING_REVIEW", "WITH_ISSUES", "DISAPPROVED"):
                print(f"         !! AD SET STATUS: {eff}")

    # 4. Ads per actieve ad set
    print("\n[4] ADS")
    if not active_adsets:
        print("  Geen actieve ad sets — dit is waarschijnlijk de oorzaak!")
    for adset in active_adsets:
        print(f"\n  Ad set: {adset['name']}")
        ads = get(f"{adset['id']}/ads", {
            "fields": "id,name,status,effective_status,review_feedback",
            "limit": 20,
        })
        for ad in ads.get("data", []):
            eff = ad.get("effective_status", ad.get("status"))
            print(f"    [{eff}] {ad['name']} (ID: {ad['id']})")
            feedback = ad.get("review_feedback", {})
            if feedback:
                print(f"    Review feedback: {feedback}")
            if eff == "DISAPPROVED":
                print("    !! AD AFGEKEURD — geen spend mogelijk")
            elif eff == "PENDING_REVIEW":
                print("    !! AD IN REVIEW — wacht op goedkeuring")
            elif eff == "PAUSED":
                print("    !! AD GEPAUZEERD terwijl hoger niveau actief is")
            elif eff == "WITH_ISSUES":
                print("    !! AD HEEFT PROBLEMEN")

    # 5. Recente spend check
    print("\n[5] RECENTE SPEND (afgelopen 7 dagen)")
    try:
        insights = get(f"{ACCOUNT_ID}/insights", {
            "fields": "impressions,clicks,spend",
            "date_preset": "last_7d",
            "level": "account",
        })
        for row in insights.get("data", []):
            print(f"  Impressies: {row.get('impressions', 0)}")
            print(f"  Kliks:      {row.get('clicks', 0)}")
            print(f"  Spend:      €{float(row.get('spend', 0)):.2f}")
        if not insights.get("data"):
            print("  Geen data — geen uitgaven in afgelopen 7 dagen")
    except Exception as e:
        print(f"  Kon insights niet ophalen: {e}")

    print("\n" + "=" * 60)
    print("DIAGNOSE COMPLEET")
    print("=" * 60)


if __name__ == "__main__":
    diagnose()
