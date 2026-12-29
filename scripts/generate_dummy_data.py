"""Generate the demo data: co_data.csv, cr_data.csv and cj_data.csv in public/data/.

Campaigns, journeys and volumes are invented. Flipkart is used only as a familiar shop to
write campaigns for; nothing here comes from it. The same seed gives the same files.

Run:  python scripts/generate_dummy_data.py
"""
import csv
import os
import random
from datetime import date, datetime, timedelta

random.seed(42)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "data")
START = date(2026, 1, 1)
END = date(2026, 12, 28)

BASE_COLS = [
    "raw_campaign_name", "campaign_name", "campaign_id", "Sent", "Delivered", "clicks", "OrderSuccess",
    "Campaign_Start_Date", "Campaign_End_Date", "Month", "Year", "Week", "Campaign_Type", "Audience_Type",
    "Product_Segment", "Mode", "Gender", "Channel", "cost_per_comm", "cost_per_undelivered", "Cost",
    "gtv_click_attr", "revenue_click_attr", "Age_Group", "Location", "Segment_1", "Segment_2", "Segment_3",
    "Segment_4", "Variant", "cost_per_sent", "delivery_rate", "click_through_rate", "conversion_rate",
    "cost_per_order", "order_per_sent", "last_event_ts", "last_order_ts",
]
JOURNEY_COLS = BASE_COLS[:3] + ["journey_id", "journey_name"] + BASE_COLS[3:] + ["Journey_Type"]

# mode -> (channel code, cost/comm, cost/undelivered, delivery rate, CTR, relative CVR)
MODES = {
    "PNS": ("P0", 0.02, 0.0, 0.45, 0.009, 0.8),
    "PS": ("P1", 0.02, 0.0, 0.55, 0.014, 0.9),
    "S": ("S0", 0.15, 0.0, 0.92, 0.014, 1.0),
    "W": ("W0", 0.50, 0.0, 0.96, 0.045, 1.3),
    "E": ("E0", 0.03, 0.0, 0.97, 0.006, 0.7),
    "RCS": ("R0", 0.25, 0.0, 0.72, 0.022, 1.1),
}
AUDIENCES = {"RU": 0.06, "NU": 0.025, "AZ": 0.035, "IL": 0.045, "OU": 0.03}
# product line -> average order value (INR)
PRODUCTS = {"SHP": 2200, "GRO": 750, "MIN": 320, "TRP": 6500, "GFT": 1100, "SPC": 600}
PRODUCT_WEIGHTS = [6, 2, 2, 1, 1, 1]
SEGMENTS = {
    "SHP": ["MOB", "ELT", "LAP", "HAP", "KIT", "FAS", "SHO", "BEU", "HLT", "P3D", "P3M", "C3M", "C3D", "W1M", "GEN"],
    "GRO": ["GEN", "P3M", "C3D"], "MIN": ["GEN", "P3D"], "TRP": ["FLT", "HTL", "BUS"], "GFT": ["GEN", "P3M"], "SPC": ["GEN", "P3M"],
}


def iso_week(d):
    y, w, _ = d.isocalendar()
    return f"{y}{w:02d}"


def december_effect(d, mode):
    """A story for the delta views to explain: in December WhatsApp CTR drops, and SMS
    volume and cost go up, so cost per order rises."""
    if (d.year, d.month) != (END.year, END.month):
        return 1.0, 1.0
    if mode == "W":
        return 1.0, 0.72  # (volume multiplier, CTR multiplier)
    if mode == "S":
        return 1.6, 0.9
    return 1.0, 1.0


def season(d):
    """Weekends click a little better, the Diwali weeks sell more, and volume grows slowly."""
    growth = 0.85 + 0.3 * (d - START).days / (END - START).days
    festive = 1.45 if date(2026, 10, 20) <= d <= date(2026, 11, 8) else 1.0
    weekend = 1.12 if d.weekday() >= 5 else 1.0
    return growth, weekend, festive


def make_row(d, camp_type, audience, product, mode, name, cid, volume, exp, variant, seg1, people):
    chan, cpc, cpu, dr, ctr, cvr_mult = MODES[mode]
    vol_mult, ctr_mult = december_effect(d, mode)
    growth, weekend, festive = season(d)
    sent = int(volume * vol_mult * growth * random.uniform(0.6, 1.4))
    delivered = int(sent * min(0.995, dr * random.uniform(0.85, 1.1)))
    clicks = int(delivered * ctr * ctr_mult * weekend * random.uniform(0.6, 1.5))
    orders = int(clicks * AUDIENCES[audience] * cvr_mult * festive * random.uniform(0.5, 1.6))
    orders = min(orders, clicks)
    cost = round(delivered * cpc + (sent - delivered) * cpu, 2)
    aov = PRODUCTS[product] * random.uniform(0.7, 1.3)
    gtv = round(orders * aov, 2)
    revenue = round(gtv * random.uniform(0.05, 0.09), 2)
    seg2 = "EXP" if exp else "Y00"
    ts = datetime(d.year, d.month, d.day, random.randint(8, 21), random.randint(0, 59))
    return {
        "raw_campaign_name": name, "campaign_name": name, "campaign_id": cid,
        "Sent": sent, "Delivered": delivered, "clicks": clicks, "OrderSuccess": orders,
        "Campaign_Start_Date": d.isoformat(), "Campaign_End_Date": d.isoformat(),
        "Month": d.strftime("%Y%m"), "Year": d.year, "Week": iso_week(d),
        "Campaign_Type": camp_type, "Audience_Type": audience, "Product_Segment": product, "Mode": mode,
        "Gender": people[4], "Channel": chan,
        "cost_per_comm": cpc, "cost_per_undelivered": cpu, "Cost": cost,
        "gtv_click_attr": gtv, "revenue_click_attr": revenue,
        "Age_Group": people[:4],
        "Location": people[5:],
        "Segment_1": seg1, "Segment_2": seg2, "Segment_3": "X00", "Segment_4": "W00", "Variant": variant,
        "cost_per_sent": round(cost / sent, 4) if sent else 0,
        "delivery_rate": round(delivered / sent, 4) if sent else 0,
        "click_through_rate": round(clicks / delivered, 4) if delivered else 0,
        "conversion_rate": round(orders / clicks, 4) if clicks else 0,
        "cost_per_order": round(cost / orders, 2) if orders else 0,
        "order_per_sent": round(orders / sent, 6) if sent else 0,
        "last_event_ts": (ts + timedelta(hours=random.randint(1, 30))).isoformat(sep=" "),
        "last_order_ts": (ts + timedelta(hours=random.randint(1, 48))).isoformat(sep=" ") if orders else "",
    }


def days():
    d = START
    while d <= END:
        yield d
        d += timedelta(days=1)


def pick_people():
    """Age range, gender and location, written the way campaign names do: 1590AIND."""
    return random.choice(["1590", "1590", "1825", "2535", "3550"]) + random.choice("AAAMF") + random.choice(["IND"] * 5 + ["KAR", "MAH", "DEL", "TAM"])


def pick_product():
    return random.choices(list(PRODUCTS), PRODUCT_WEIGHTS)[0]


def campaign_name(d, ctype, aud, prod, people, seg1, exp, chan):
    return f"{d:%Y%m%d}_{ctype}{aud}{prod}_{people}_{seg1}-{'EXP' if exp else 'Y00'}-X00-W00_{chan}"


def gen_onetime():
    rows, n = [], 0
    mode_w = {"PNS": 10, "PS": 1, "S": 2, "W": 3, "E": 1, "RCS": 1}
    for d in days():
        for _ in range(random.randint(16, 28)):
            n += 1
            mode = random.choices(list(mode_w), list(mode_w.values()))[0]
            ctype = "CS" if random.random() < 0.12 else "CO"
            aud = random.choice(list(AUDIENCES))
            prod = pick_product()
            seg1, people = random.choice(SEGMENTS[prod]), pick_people()
            exp = random.random() < 0.08
            vol = 400000 if mode in ("PNS", "PS") else 60000
            name = campaign_name(d, ctype, aud, prod, people, seg1, exp, MODES[mode][0])
            rows.append(make_row(d, ctype, aud, prod, mode, name, f"~co{n:05d}", vol, exp, "1" if exp else "0", seg1, people))
    return rows


def gen_recurring():
    camps = []
    for i in range(60):
        prod = pick_product()
        mode = random.choices(["PNS", "S", "W", "E"], [8, 2, 2, 1])[0]
        camps.append({
            "id": f"~cr{i:04d}", "type": random.choice(["CR", "CR", "CT"]), "aud": random.choice(list(AUDIENCES)),
            "prod": prod, "people": pick_people(), "mode": mode, "exp": random.random() < 0.1,
            "start": START + timedelta(days=random.randint(0, 60)),
            "end": END - timedelta(days=random.randint(0, 50)) if random.random() < 0.4 else END,
            "seg1": random.choice(SEGMENTS[prod]),
        })
    rows = []
    for d in days():
        for c in camps:
            if not (c["start"] <= d <= c["end"]) or random.random() < 0.15:
                continue
            vol = 90000 if c["mode"] == "PNS" else 9000
            name = campaign_name(c["start"], c["type"], c["aud"], c["prod"], c["people"], c["seg1"], c["exp"], MODES[c["mode"]][0])
            rows.append(make_row(d, c["type"], c["aud"], c["prod"], c["mode"], name, c["id"], vol, c["exp"], "0", c["seg1"], c["people"]))
    return rows


JOURNEYS = [
    ("Onboarding - New Users", "Onboarding", "NU", "SHP"),
    ("Cart Abandonment", "Cart Abandonment", "RU", "SHP"),
    ("Grocery Basket Left Behind", "Cart Abandonment", "IL", "GRO"),
    ("First Minutes Order", "Onboarding", "NU", "MIN"),
    ("Dormant Reactivation", "Re-engagement", "AZ", "SHP"),
    ("Grocery Monthly Reorder", "Retention", "RU", "GRO"),
    ("Travel Browse Abandon", "Browse Abandonment", "OU", "TRP"),
    ("Post-purchase Accessories", "Retention", "RU", "SHP"),
    ("Gift Card Balance Reminder", "Re-engagement", "IL", "GFT"),
    ("SuperCoins Expiring", "Retention", "AZ", "SPC"),
    ("Wishlist Price Drop", "Browse Abandonment", "RU", "SHP"),
]


def gen_journey():
    nodes = []
    for j, (jname, jtype, aud, prod) in enumerate(JOURNEYS):
        jid = f"jr{j:03d}x"
        for k, mode in enumerate(random.sample(["PNS", "S", "W", "E", "RCS"], random.randint(2, 4))):
            nodes.append({"jid": jid, "jname": jname, "jtype": jtype, "aud": aud, "prod": prod, "mode": mode,
                          "cid": f"~cj{j:02d}{k}", "exp": random.random() < 0.1, "step": k + 1,
                          "seg1": random.choice(SEGMENTS[prod])})
    rows = []
    for d in days():
        for nd in nodes:
            vol = 50000 if nd["mode"] == "PNS" else 6000
            name = f"{nd['jname']} | Step {nd['step']} | {nd['mode']}"
            r = make_row(d, "CJ", nd["aud"], nd["prod"], nd["mode"], name, nd["cid"], vol, nd["exp"], "0", nd["seg1"], "1590AIND")
            r.update({"journey_id": nd["jid"], "journey_name": nd["jname"], "Journey_Type": nd["jtype"]})
            rows.append(r)
    return rows


def write(fname, cols, rows):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, fname)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{path}: {len(rows)} rows")


if __name__ == "__main__":
    write("co_data.csv", BASE_COLS, gen_onetime())
    write("cr_data.csv", BASE_COLS, gen_recurring())
    write("cj_data.csv", JOURNEY_COLS, gen_journey())
