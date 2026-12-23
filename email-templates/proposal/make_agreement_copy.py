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

def make_pdf(f, out):
    """Signed agreement as a PDF (booking, full terms, signature). Returns the file path, or None if no PDF tool works."""
    g = lambda k: html.escape((f.get(k) or "").strip())
    booking = "".join(f"<tr><td>{html.escape(a.rsplit(':', 1)[0].strip())}</td><td class='r'>{html.escape(a.rsplit(':', 1)[1].strip()) if ':' in a else ''}</td></tr>"
                      for a in (f.get("booking") or "").split("|") if a.strip())
    terms = re.sub(r' style="[^"]*"', "", terms_html())
    logo = os.path.join(HERE, "img1x", "logo.png"); lace = os.path.join(HERE, "img1x", "lace-down.png")
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page{{size:Letter;margin:18mm 18mm 20mm}}
body{{font:10.5pt/1.55 Helvetica,Arial,sans-serif;color:#1A1411}}
.lace{{height:23px;background:url('file://{lace}') repeat-x 0 0/300px 23px;margin:6px 0 18px}}
h1{{font:400 24pt Georgia,serif;color:#4A2C1F;margin:0 0 4px}} h3{{font:400 13pt Georgia,serif;color:#4A2C1F;margin:14px 0 4px;page-break-after:avoid}}
.k{{font-size:8pt;letter-spacing:1.5px;text-transform:uppercase;color:#7A5240}}
.box{{background:#F8E4DE;padding:12px 16px;margin:12px 0 6px}} table{{width:100%;border-collapse:collapse}} td{{padding:4px 0;border-bottom:1px solid #E3D3BF}} .r{{text-align:right}}
.meta td{{border:0;padding:2px 0;width:33%;vertical-align:top}} .sig{{margin-top:20px;border:1px solid #E3D3BF;padding:12px 16px;page-break-inside:avoid}}
.signame{{font:italic 20pt Georgia,serif;color:#4A2C1F}} p{{margin:0 0 6px}}
</style></head><body>
<img src="file://{logo}" style="height:46px"><div class="lace"></div>
<p class="k">Tonye Felix Beauty</p><h1>Signed bridal agreement</h1>
<p>Between Tonye Felix Beauty (Sotonye Stephanie Oruambo, "the artist") and the bride named below ("you").</p>
<div class="box"><table class="meta"><tr><td><span class="k">Bride</span><br>{g("bride")}</td><td><span class="k">Wedding date</span><br>{g("wedding date")}</td><td><span class="k">Getting ready at</span><br>{g("location")}</td></tr></table>
<table style="margin-top:8px">{booking}<tr><td><b>Total</b></td><td class="r"><b>{g("total")}</b></td></tr>
<tr><td>Deposit to reserve your date</td><td class="r">{g("deposit")}</td></tr><tr><td>Balance due on your wedding day</td><td class="r">{g("balance")}</td></tr></table></div>
{terms}
<div class="sig"><p class="k">Signed electronically</p><p class="signame">{g("signature")}</p>
<p>Email: {g("email")} &nbsp;·&nbsp; Phone: {g("phone")}<br>Signed on: {g("signed at")}<br>
Agreed to this bridal agreement: Yes &nbsp;·&nbsp; Photo sharing permission: {"Yes" if (f.get("photos") or "").strip() else "No"}</p></div>
</body></html>"""
    hp = os.path.join(out, "agreement-print.html"); open(hp, "w", encoding="utf-8").write(page)
    name = re.sub(r"[^A-Za-z0-9 ]", "", (f.get("bride") or f.get("signature") or "Bride")).strip() or "Bride"
    pdf = os.path.join(out, f"Signed bridal agreement - {name}.pdf")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(); pg.goto("file://" + hp); pg.wait_for_timeout(300)
            pg.pdf(path=pdf, format="Letter", print_background=True, margin={"top": "18mm", "bottom": "20mm", "left": "18mm", "right": "18mm"}); b.close()
        return pdf
    except Exception as ex:
        print("PDF via browser failed:", ex, file=sys.stderr)
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        st = getSampleStyleSheet(); story = [Paragraph("Signed bridal agreement — Tonye Felix Beauty", st["Title"])]
        for k in ("bride", "wedding date", "location", "booking", "total", "deposit", "balance", "signature", "email", "phone", "signed at", "photos"):
            story.append(Paragraph(f"<b>{k.title()}:</b> {html.escape((f.get(k) or '').strip())}", st["Normal"]))
        story.append(Spacer(1, 12))
        for h, body in re.findall(r"<h3[^>]*>(.*?)</h3>(.*?)(?=<h3|$)", terms_html(), re.S):
            story.append(Paragraph(re.sub("<[^>]+>", "", h), st["Heading3"]))
            for para in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S): story.append(Paragraph(para, st["Normal"]))
        SimpleDocTemplate(pdf, pagesize=letter).build(story); return pdf
    except Exception as ex:
        print("PDF fallback failed:", ex, file=sys.stderr); return None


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
    pdf = make_pdf(f, out)
    if pdf:
        d["attachments"] = [{"content": f"sha256:{hashlib.sha256(open(pdf, 'rb').read()).hexdigest()}:{pdf}",
                             "filename": os.path.basename(pdf), "mimeType": "application/pdf"}]
        d["body"] += " Your signed agreement is attached as a PDF."
    d["cc"] = ["tonyefelixbeauty@gmail.com"]
    json.dump(d, open(os.path.join(out, "agreement-draft.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: d[k] for k in ("to", "subject", "bride", "wedding_date", "deposit")}, ensure_ascii=False))

if __name__ == "__main__":
    main()
