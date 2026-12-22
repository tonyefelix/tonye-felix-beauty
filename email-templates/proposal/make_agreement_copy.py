"""Turn a Netlify bridal-agreement notification email into a 'copy of your signed agreement' email draft.

Usage: python3 make_agreement_copy.py <notification.txt>
Writes out/agreement-copy.html and out/agreement-draft.json (to, subject, body, htmlBody file reference).
The agreement wording is read from src/agreement.njk so the copy always matches the live page.
"""
import hashlib, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_proposal import parse  # noqa: E402

def terms_html():
    src = open(os.path.join(HERE, "..", "..", "src", "agreement.njk"), encoding="utf-8").read()
    sec = re.search(r'<section class="terms".*?</section>', src, re.S).group(0)
    out = []
    for i, (h, body) in enumerate(re.findall(r'<div class="term"><h3>(.*?)</h3>(.*?)</div>', sec, re.S), 1):
        paras = "".join(f'<p style="margin:0 0 8px;font:15px/1.6 Helvetica,Arial,sans-serif;color:#1A1411;">{p}</p>'
                        for p in re.findall(r"<p>(.*?)</p>", body, re.S))
        out.append(f'<h3 style="margin:18px 0 6px;font:400 19px Georgia,serif;color:#4A2C1F;">{i}. {h}</h3>{paras}')
    return "".join(out)

def main():
    f = parse(open(sys.argv[1], encoding="utf-8").read())
    g = lambda k: html.escape((f.get(k) or "").strip())
    first = (f.get("signature") or f.get("bride") or "").strip().split(" ")[0] or "there"
    booking = "".join(f'<li style="margin:0 0 4px;">{html.escape(x.strip())}</li>' for x in (f.get("booking") or "").split("|") if x.strip())
    body = f'''<!DOCTYPE html><html><body style="margin:0;background:#F3ECE6;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#FDFAF7;"><tr><td style="padding:32px 32px 40px;">
<p style="margin:0 0 6px;font:11px Helvetica,Arial,sans-serif;letter-spacing:2px;text-transform:uppercase;color:#7A5240;">Tonye Felix Beauty</p>
<h1 style="margin:0 0 16px;font:400 32px Georgia,serif;color:#4A2C1F;">Your signed bridal agreement</h1>
<p style="font:16px/1.6 Helvetica,Arial,sans-serif;color:#1A1411;">Hi {html.escape(first)}, thank you for signing! Here is a copy of your bridal agreement for your records.</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F8E4DE;margin:18px 0;"><tr><td style="padding:18px 22px;font:15px/1.6 Helvetica,Arial,sans-serif;color:#1A1411;">
<b>Bride:</b> {g("bride")}<br><b>Wedding date:</b> {g("wedding date")}<br><b>Getting ready at:</b> {g("location")}<br>
<ul style="margin:10px 0;padding-left:18px;">{booking}</ul>
<b>Total:</b> {g("total")}<br><b>Deposit:</b> {g("deposit")}<br><b>Balance due on your wedding day:</b> {g("balance")}<br>
<b>Signed by:</b> {g("signature")}<br><b>Signed on:</b> {g("signed at")}<br><b>Photo sharing:</b> {"Yes" if (f.get("photos") or "").strip() else "No"}
</td></tr></table>
{terms_html()}
<p style="margin:24px 0 0;font:15px/1.6 Helvetica,Arial,sans-serif;color:#1A1411;">With love,<br>Soti<br>Tonye Felix Beauty &middot; tonyefelixbeauty@gmail.com</p>
</td></tr></table></td></tr></table></body></html>'''
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "agreement-copy.html"); open(p, "w", encoding="utf-8").write(body)
    d = {"to": (f.get("email") or "").strip(), "subject": f"Your signed bridal agreement | Tonye Felix Beauty",
         "body": f"Hi {first}, thank you for signing your bridal agreement with Tonye Felix Beauty. A copy is included in this email.",
         "htmlBody": f"sha256:{hashlib.sha256(open(p, 'rb').read()).hexdigest()}:{p}",
         "bride": f.get("bride", ""), "wedding_date": f.get("wedding date", ""), "deposit": f.get("deposit", "")}
    json.dump(d, open(os.path.join(out, "agreement-draft.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: d[k] for k in ("to", "subject", "bride", "wedding_date", "deposit")}, ensure_ascii=False))

if __name__ == "__main__":
    main()
