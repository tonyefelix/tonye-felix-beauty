"""Builds the Tonye Felix Beauty bridal proposal email.

Usage: python3 build.py            -> writes proposal-preview.html (local image paths) and proposal-email.html (cid: images)
Fill-in values live in SAMPLE below; the automation will pass real values per bride.
"""
import html, json, sys

IMAGES = ["hero-split.jpg", "lace-down.png", "exp-strip.jpg",
          "i-calendar.png", "i-shield.png", "i-car.png", "i-bag.png", "lace-up.png", "button.png"]

SAMPLE = {
    "bride_name": "[Bride\u2019s name]",
    "wedding_date": "[Day, month, year]",
    "location": "[Venue or address]",
    "bridal_price": 450,
    "bridesmaids": 4,
    "bridesmaid_price": 130,
    "travel_fee": 0,
    "balance_due": "[date]",
    "valid_until": "[date]",
    "reviews": [
        {"text": "Tonye is simply amazing! Her work speaks for itself! Elegant and beautiful and she is so professional.", "name": "Oge"},
        {"text": "Soti is incredibly professional, organized, and efficient. The glam was stunning and I felt completely comfortable throughout the process.", "name": "Kunmi Banjo"},
    ],
    "email": "tonyefelixbeauty@gmail.com",
    "instagram": "tonyefelixbeauty",
    "website": "tonye-felix-beauty.netlify.app",
}

BROWN, SOFT, INK, LINE, IVORY, BLUSH, CREAM = "#4A2C1F", "#7A5240", "#1A1411", "#E3D3BF", "#FDFAF7", "#F8E4DE", "#F6EFE8"
AGREEMENT_PAGE = "bridal-agreement-34458e8f.html"
SERIF = "'Newsreader', Georgia, 'Times New Roman', serif"
SANS = "'Jost', 'Helvetica Neue', Helvetica, Arial, sans-serif"


def money(x):
    return "$" + (f"{x:,.2f}" if x % 1 else f"{x:,.0f}")


def build(v, src):
    e = lambda s: html.escape(str(s))
    items = v.get("bride_items") or ([[v.get("bridal_label", "Bridal consultation + bridal makeup"), v["bridal_price"]]] if v.get("bridal_price") else [])
    b = sum(p for _, p in items)
    n, each, t = v["bridesmaids"], v["bridesmaid_price"], v["travel_fee"]
    total = b + n * each + (t or 0)
    bdep, pdep = round(b * 0.3, 2), n * 20
    due, bal = bdep + pdep, total - bdep - pdep
    img = lambda name: src(name)
    label = f"font-family:{SANS};font-size:11px;letter-spacing:2px;text-transform:uppercase;color:{SOFT};"
    h2 = f"margin:0;font-family:{SERIF};font-weight:400;font-size:34px;line-height:40px;color:{BROWN};"

    def heading(word, em, pad="36px 32px 18px"):
        return (f'<tr><td align="center" style="padding:{pad};"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
                f'<td style="border-bottom:1px solid {LINE};font-size:0;line-height:0;" width="22%">&nbsp;</td>'
                f'<td align="center" style="padding:0 14px;"><h2 style="{h2}">{word} <em>{em}</em></h2></td>'
                f'<td style="border-bottom:1px solid {LINE};font-size:0;line-height:0;" width="22%">&nbsp;</td></tr></table></td></tr>')

    def row(name, people, amt, bold=False):
        w = "font-weight:600;" if bold else ""
        return (f'<tr><td style="padding:9px 0;border-bottom:1px solid {LINE};font-family:{SANS};font-size:15px;color:{INK};">{name}</td>'
                f'<td style="padding:9px 0;border-bottom:1px solid {LINE};font-family:{SANS};font-size:14px;color:{SOFT};">{people}</td>'
                f'<td align="right" style="padding:9px 0;border-bottom:1px solid {LINE};font-family:{SANS};font-size:15px;color:{INK};{w}">{amt}</td></tr>')

    feats = [("i-calendar.png", "A look planned with you", "Your consultation helps us choose a style that complements your outfit, headpiece and inspiration."),
             ("i-shield.png", "No surprises on the day", "Your trial look and product choices are noted, so your wedding-day makeup feels familiar."),
             ("i-car.png", "Makeup that comes to you", "On-location service with early starts available. Travel within Edmonton is included; outside the city, a travel fee may apply."),
             ("i-bag.png", "Your own touch-up kit", "A bridal touch-up kit is included to help you stay fresh through photos, dinner and dancing.")]
    feat_cells = "".join(
        f'<td width="25%" valign="top" align="center" style="padding:6px 8px;{"border-left:1px solid " + LINE + ";" if i else ""}">'
        f'<img src="{img(ic)}" width="24" height="24" alt="" style="display:block;margin:0 auto 10px;border:0;">'
        f'<p style="margin:0 0 8px;font-family:{SANS};font-size:14px;line-height:19px;font-weight:600;color:{INK};">{ti}</p>'
        f'<p style="margin:0;font-family:{SANS};font-size:13px;line-height:19px;color:{SOFT};">{tx}</p></td>'
        for i, (ic, ti, tx) in enumerate(feats))
    reviews = "".join(
        f'<td width="50%" valign="top" style="padding:0 6px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{CREAM};border-radius:12px;"><tr><td align="center" style="padding:20px 16px 18px;">'
        f'<p style="margin:0 0 6px;font-family:{SERIF};font-size:30px;line-height:20px;color:#C9AE8A;">&ldquo;</p>'
        f'<p style="margin:0 0 10px;font-family:{SERIF};font-style:italic;font-size:16px;line-height:24px;color:{INK};">{e(r["text"])}</p>'
        f'<p style="margin:0;font-family:{SANS};font-size:13px;color:{SOFT};">&mdash; {e(r["name"])}</p></td></tr></table></td>'
        for r in v["reviews"][:2])
    steps = [("Tell us you\u2019re in", "Reply to this proposal by email or Instagram DM, with any changes you\u2019d like."),
             ("Sign your bridal agreement", "It sets out times, services and payments."),
             ("Pay your deposit", "Your date is reserved once it arrives."),
             ("You\u2019re booked", "You\u2019ll get a confirmation and everything you need to prepare.")]
    step_rows = "".join(
        f'<tr><td width="34" valign="top" style="padding:7px 0;"><div style="width:24px;height:24px;border-radius:12px;background:{BLUSH};text-align:center;font-family:{SANS};font-size:13px;line-height:24px;color:{BROWN};">{i}</div></td>'
        f'<td style="padding:7px 0;font-family:{SANS};font-size:15px;line-height:22px;color:{INK};"><b>{a}</b> &mdash; {c}</td></tr>'
        for i, (a, c) in enumerate(steps, 1))
    party_label = f"{n} {'person' if n == 1 else 'people'} &times; {money(each)}"
    import base64
    payload = {"n": v["bride_name"], "d": v["wedding_date"], "l": v["location"], "i": items, "b": n, "e": each,
               "t": t, "tot": total, "dep": due, "bal": bal, "m": v.get("bride_email", "")}
    token = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode().rstrip("=")
    mail = html.escape(f"https://{v['website']}/{AGREEMENT_PAGE}?p={token}", quote=True)

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light only">
<title>Your bridal beauty proposal</title>
<style>
body{{margin:0;padding:0;background:#F3ECE6;}} img{{-ms-interpolation-mode:bicubic;}}
@media only screen and (max-width:620px){{
 .wrap{{width:100%!important;}} .stack{{display:block!important;width:100%!important;box-sizing:border-box;border-left:0!important;padding:10px 16px!important;}}
 .hero-text{{padding:28px 24px!important;}} .hero-img img{{width:100%!important;height:auto!important;}} .px{{padding-left:20px!important;padding-right:20px!important;}}
 .exp img{{height:auto!important;}}
}}
</style></head>
<body style="margin:0;padding:0;background:#F3ECE6;-webkit-text-size-adjust:100%;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F3ECE6;"><tr><td align="center" style="padding:0;">
<table role="presentation" class="wrap" width="100%" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:{IVORY};">

<!-- Hero -->
<tr><td style="font-size:0;line-height:0;"><img src="{img('hero-split.jpg')}" alt="tonye felix beauty — Your bridal beauty proposal. Soft, timeless glam, made to last from your first look to your last dance." style="display:block;width:100%;max-width:600px;height:auto;border:0;"></td></tr>
<tr><td style="font-size:0;line-height:0;"><img src="{img('lace-down.png')}" alt="" style="display:block;width:100%;height:auto;border:0;"></td></tr>
<tr><td style="padding:14px 18px 4px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td width="33%" valign="top" align="center" style="padding:0 6px;"><p style="margin:0 0 4px;{label}">Prepared for</p><p style="margin:0;font-family:{SERIF};font-size:18px;line-height:22px;color:{INK};">{e(v['bride_name'])}</p></td><td width="33%" valign="top" align="center" style="padding:0 6px;"><p style="margin:0 0 4px;{label}">Wedding date</p><p style="margin:0;font-family:{SANS};font-size:15px;line-height:22px;color:{INK};">{e(v['wedding_date'])}</p></td><td width="33%" valign="top" align="center" style="padding:0 6px;"><p style="margin:0 0 4px;{label}">Getting ready at</p><p style="margin:0;font-family:{SANS};font-size:15px;line-height:22px;color:{INK};">{e(v['location'])}</p></td></tr></table>
 <div style="width:48px;border-top:1px solid #C9AE8A;margin:24px auto 0;font-size:0;line-height:0;">&nbsp;</div></td></tr>

<!-- Welcome -->
<tr><td class="px" align="center" style="padding:20px 48px 8px;">
 <h2 style="{h2}">A warm <em>welcome</em></h2>
 <p style="margin:12px 0 0;font-family:{SANS};font-size:16px;line-height:25px;color:{INK};">Thank you for considering Tonye Felix Beauty for your wedding morning. I would love to be part of your day and create a look that feels like you &mdash; <b>timeless, polished and beautifully you.</b></p>
</td></tr>

<!-- Experience -->
{heading('Your', 'experience')}
<tr><td class="px" style="padding:0 24px;"><img src="{img('exp-strip.jpg')}" alt="Three Tonye Felix Beauty clients: a smiling bride in her robe, two wedding guests in soft glam, and a bride in blue lace" style="display:block;width:100%;height:auto;border:0;"></td></tr>
<tr><td style="padding:22px 14px 8px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{feat_cells}</tr></table></td></tr>

<!-- Investment -->
{heading('Your', 'investment')}
<tr><td class="px" style="padding:0 48px;">
 <p style="margin:-8px 0 12px;text-align:center;font-family:{SANS};font-size:14px;color:{SOFT};">All prices are in Canadian dollars.</p>
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
  {''.join(row(e(l), '1 person', money(p)) for l, p in items)}
  {row('Bridesmaid &amp; mom makeup', party_label, money(n * each)) if n else ''}
  {row('Bridal touch-up kit', '', 'Included', True) if items else ''}
  {row('Travel to your location', '', ('To be confirmed' if t is None else (money(t) if t else 'Included')), True)}
  <tr><td colspan="2" style="padding:14px 0 0;font-family:{SANS};font-size:18px;font-weight:600;letter-spacing:1px;color:{BROWN};">TOTAL{" <span style='font-size:13px;font-weight:400;letter-spacing:0;'>(plus travel)</span>" if t is None else ""}</td>
  <td align="right" style="padding:14px 0 0;font-family:{SERIF};font-size:30px;color:{BROWN};">{money(total)}</td></tr>
 </table>
</td></tr>

<!-- Deposit -->
<tr><td class="px" style="padding:34px 24px 0;font-size:0;line-height:0;"><img src="{img('lace-up.png')}" alt="" style="display:block;width:100%;height:auto;border:0;"></td></tr>
<tr><td class="px" style="padding:0 24px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{BLUSH};"><tr><td class="px" style="padding:18px 64px 22px;">
 <h2 style="{h2}text-align:center;margin-bottom:14px;">To reserve your date</h2>
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font-family:{SANS};font-size:15px;color:{INK};">
  {f'<tr><td style="padding:4px 0;">Bride&rsquo;s deposit (30% of bridal services)</td><td align="right">{money(bdep)}</td></tr>' if items else ''}
  <tr><td style="padding:4px 0 12px;border-bottom:1px solid #D9B9AD;">Bridal party deposit ($20 per person)</td><td align="right" style="padding-bottom:12px;border-bottom:1px solid #D9B9AD;">{money(pdep)}</td></tr>
  <tr><td style="padding:12px 0 4px;font-size:17px;font-weight:600;color:{BROWN};">DUE NOW</td><td align="right" style="padding:12px 0 4px;font-size:17px;font-weight:600;color:{BROWN};">{money(due)}</td></tr>
  <tr><td style="padding:4px 0;font-weight:600;">Balance due on your wedding day</td><td align="right" style="font-weight:600;">{money(bal)}{' + travel' if t is None else ''}</td></tr>
 </table>
 <p style="margin:14px 0 0;text-align:center;font-family:{SANS};font-style:italic;font-size:13px;line-height:19px;color:{SOFT};">{e(v['travel_note']) + ' ' if t is None and v.get('travel_note') else ''}Deposits are non-refundable and go toward your total; the balance is paid on your wedding day. This proposal is valid until {e(v['valid_until'])}.</p>
</td></tr></table></td></tr>

<!-- Reviews -->
{heading('Kind', 'words')}
<tr><td style="padding:0 18px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>{reviews}</tr></table></td></tr>

<!-- Steps -->
{heading('How to say', 'yes')}
<tr><td class="px" style="padding:0 48px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{step_rows}</table></td></tr>
<tr><td align="center" style="padding:28px 32px 8px;">
 <a href="{mail}" style="text-decoration:none;"><img src="{img('button.png')}" width="300" alt="Reserve my date" style="display:block;margin:0 auto;width:300px;max-width:100%;height:auto;border:0;"></a>
</td></tr>

<!-- Footer -->
<tr><td style="padding:24px 0 0;font-size:0;line-height:0;"><img src="{img('lace-up.png')}" alt="" style="display:block;width:100%;height:auto;border:0;"></td></tr>
<tr><td align="center" style="background:#F8EFE9;padding:14px 24px 30px;">
 <p style="margin:0 0 10px;font-family:{SERIF};font-style:italic;font-size:26px;color:{BROWN};">Tonye Felix Beauty</p>
 <p style="margin:0;font-family:{SANS};font-size:14px;line-height:24px;color:{INK};">
  <a href="mailto:{e(v['email'])}" style="color:{INK};text-decoration:none;">{e(v['email'])}</a> &nbsp;&middot;&nbsp;
  <a href="https://www.instagram.com/{e(v['instagram'])}/" style="color:{INK};text-decoration:none;">@{e(v['instagram'])}</a><br>
  <a href="https://{e(v['website'])}" style="color:{INK};text-decoration:none;">{e(v['website'])}</a></p>
</td></tr>
</table></td></tr></table>
</body></html>"""


if __name__ == "__main__":
    v = dict(SAMPLE)
    if len(sys.argv) > 1:
        v.update(json.load(open(sys.argv[1])))
    open("proposal-preview.html", "w").write(build(v, lambda n: "img1x/" + n))
    open("proposal-email.html", "w").write(build(v, lambda n: f"cid:att{IMAGES.index(n)}"))
    print("ok")
