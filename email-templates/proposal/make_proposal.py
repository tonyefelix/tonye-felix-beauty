"""Turn a Netlify bridal-enquiry notification email into a filled-in proposal email.

Usage:
  python3 make_proposal.py <enquiry.txt> <received ISO date, e.g. 2026-12-22T21:46:08Z>

Writes, next to this script:
  out/proposal-email.html   HTML body (images as cid:attN)
  out/draft.json            to, subject, body (plain text), attachments (file refs), values used

Pricing rules (from Soti, Dec 2026):
  - Bridal makeup $350, bridal trial $150, trial + bridal together $450 (package), traditional makeup $350.
  - Bridesmaids and moms: $130 each.
  - Deposit: 30% of the bride's services + $20 per bridal party member. No full payment before the wedding.
  - Balance due on the wedding day. Proposal valid 7 days after the enquiry.
  - Travel: included for locations in Edmonton. Outside Edmonton -> "To be confirmed" (Soti calculates it).
  - Bridal party only (no bride services) with fewer than 5 people -> travel "To be confirmed" (Soti sends it).
"""
import datetime as dt, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402

PRICES = {"Bridal makeup": 350, "Bridal trial": 150, "Traditional makeup": 350}
PACKAGE = 450  # trial + bridal makeup
PARTY_EACH = 130


def parse(text):
    fields, key = {}, None
    for line in text.splitlines():
        m = re.match(r"^([A-Z][A-Za-z ]+):\s*$", line.strip())
        if m:
            key = m.group(1).strip().lower(); fields[key] = ""; continue
        if line.strip() == "---":
            break
        if key is not None:
            fields[key] = (fields[key] + "\n" + line).strip()
    return fields


def services_list(raw):
    raw = raw or ""
    try:
        v = json.loads(raw)
        if isinstance(v, list):
            return [str(x) for x in v]
    except Exception:
        pass
    return [x.strip(' "[]') for x in raw.split(",") if x.strip(' "[]')]


def nice_date(iso):
    try:
        d = dt.date.fromisoformat(iso.strip())
        return f"{d:%A}, {d:%B} {d.day}, {d.year}"
    except Exception:
        return iso.strip() or "To be confirmed"


def values(fields, received):
    svc = services_list(fields.get("services"))
    items = []
    if "Bridal makeup" in svc and "Bridal trial" in svc:
        items.append(["Bridal trial + wedding-day makeup", PACKAGE])
    elif "Bridal makeup" in svc:
        items.append(["Bridal makeup", PRICES["Bridal makeup"]])
    elif "Bridal trial" in svc:
        items.append(["Bridal trial", PRICES["Bridal trial"]])
    if "Traditional makeup" in svc:
        items.append(["Traditional wedding makeup", PRICES["Traditional makeup"]])
    try:
        party = max(0, int(float(fields.get("party size") or 0)))
    except ValueError:
        party = 0
    loc = (fields.get("location") or "").strip()
    in_edmonton = "edmonton" in loc.lower()
    travel, note = 0, ""
    if not items and party < 5:
        travel, note = None, "I\u2019ll confirm your travel fee by email once I\u2019ve calculated it for your location."
    elif not in_edmonton:
        travel, note = None, "Travel is included within Edmonton; I\u2019ll confirm your travel fee by email once I\u2019ve calculated it for your location."
    got = dt.datetime.fromisoformat(received.replace("Z", "+00:00")).astimezone(dt.timezone(dt.timedelta(hours=-7))).date()
    valid = got + dt.timedelta(days=7)
    v = dict(build.SAMPLE)
    v.update({
        "bride_name": (fields.get("name") or "").strip() or "Beautiful bride",
        "wedding_date": nice_date(fields.get("wedding date") or ""),
        "location": loc or "To be confirmed",
        "bride_email": (fields.get("email") or "").strip(), "bride_items": items, "bridal_price": 0, "bridesmaids": party, "bridesmaid_price": PARTY_EACH,
        "travel_fee": travel, "travel_note": note,
        "valid_until": f"{valid:%B} {valid.day}, {valid.year}",
    })
    return v, svc


def main():
    text = open(sys.argv[1], encoding="utf-8").read()
    received = sys.argv[2]
    fields = parse(text)
    v, svc = values(fields, received)
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    html_path = os.path.join(out, "proposal-email.html")
    open(html_path, "w", encoding="utf-8").write(build.build(v, lambda n: f"cid:att{build.IMAGES.index(n)}"))
    open(os.path.join(out, "proposal-preview.html"), "w", encoding="utf-8").write(build.build(v, lambda n: "../img1x/" + n))
    att = []
    for n in build.IMAGES:
        pth = os.path.join(HERE, "img1x", n)
        att.append({"content": f"sha256:{hashlib.sha256(open(pth, 'rb').read()).hexdigest()}:{pth}", "filename": n,
                    "inline": True, "mimeType": "image/png" if n.endswith(".png") else "image/jpeg"})
    first = v["bride_name"].split()[0]
    items_txt = "; ".join(f"{l} ${p}" for l, p in v["bride_items"])
    plain = (f"Hi {first}, thank you for your enquiry! Here is your bridal beauty proposal from Tonye Felix Beauty. "
             f"{items_txt + '. ' if items_txt else ''}"
             f"{str(v['bridesmaids']) + ' bridesmaids/moms x $130. ' if v['bridesmaids'] else ''}"
             f"Reply to this email to reserve your date. Valid until {v['valid_until']}. — Tonye Felix Beauty")
    draft = {"to": (fields.get("email") or "").strip(), "subject": f"Your bridal beauty proposal, {first} \U0001f90d | Tonye Felix Beauty",
             "body": plain, "htmlBody": f"sha256:{hashlib.sha256(open(html_path, 'rb').read()).hexdigest()}:{html_path}",
             "attachments": att, "values": v, "services": svc, "message": fields.get("message", ""),
             "phone": fields.get("phone", ""), "ready_by": fields.get("ready by", ""), "ceremony": fields.get("ceremony", "")}
    json.dump(draft, open(os.path.join(out, "draft.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: draft[k] for k in ("to", "subject")} | {"items": v["bride_items"], "party": v["bridesmaids"],
                      "travel": v["travel_fee"], "valid_until": v["valid_until"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
