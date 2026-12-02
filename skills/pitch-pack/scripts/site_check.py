#!/usr/bin/env python3
"""
site_check.py — quick local-business website audit for the pitch-pack skill.

Usage:
  python3 site_check.py https://example.com                 human report
  python3 site_check.py https://a.com https://b.com --csv   batch (lead lists)
  python3 site_check.py https://example.com --json          JSON
  python3 site_check.py --html saved_page.html [--url https://example.com]   offline

Fetches ONE page (the homepage) politely, read-only, and checks what matters to
a small business: mobile, speed, HTTPS, click-to-call, WhatsApp, enquiry form,
map, local SEO basics, freshness. Outputs an Opportunity Score (0-100, higher =
more for a freelancer to fix) and plain-language pitch angles.
Python 3 standard library only.
"""
from __future__ import annotations

import csv
import datetime as _dt
import io
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser

UA = "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Mobile Safari/537.36 pitch-pack-site-check"
FREE_HOSTS = ("wixsite.com", "blogspot.com", "weebly.com", "godaddysites.com", "business.site",
              "webnode.", "jimdosite.com", "sites.google.com", "wordpress.com", "carrd.co", "mystrikingly.com")
GENERIC_TITLES = {"home", "index", "untitled", "welcome", "home page", "homepage", "my site", "website", "default"}
LOCAL_TYPES = ("LocalBusiness", "Dentist", "MedicalClinic", "Physician", "Restaurant", "Store", "Hotel",
               "BeautySalon", "HairSalon", "AutoRepair", "HomeAndConstructionBusiness", "ProfessionalService",
               "LegalService", "RealEstateAgent", "EducationalOrganization", "HealthAndBeautyBusiness",
               "FoodEstablishment", "LodgingBusiness", "SportsActivityLocation", "Hospital", "Pharmacy",
               "Plumber", "Electrician", "Locksmith", "MovingCompany", "TravelAgency", "Bakery", "CafeOrCoffeeShop")


class _Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self._in_title = "", False
        self.metas, self.links, self.hrefs = [], [], []
        self.imgs = self.scripts = self.forms = self.iframes_maps = self.h1 = 0
        self.jsonld, self._in_jsonld, self._buf = [], False, []
        self.text_parts = []
        self.html_lang = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "link":
            self.links.append(a)
        elif tag == "a":
            self.hrefs.append(a.get("href", ""))
        elif tag == "img":
            self.imgs += 1
        elif tag == "script":
            self.scripts += 1
            if "ld+json" in a.get("type", ""):
                self._in_jsonld, self._buf = True, []
        elif tag == "form":
            self.forms += 1
        elif tag == "iframe" and re.search(r"google\.[^/]+/maps|maps\.google", a.get("src", "")):
            self.iframes_maps += 1
        elif tag == "h1":
            self.h1 += 1
        elif tag == "html":
            self.html_lang = a.get("lang")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "script" and self._in_jsonld:
            self.jsonld.append("".join(self._buf))
            self._in_jsonld = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_jsonld:
            self._buf.append(data)
        else:
            self.text_parts.append(data)


def fetch(url: str, timeout: float = 15.0) -> dict:
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    started = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(3_000_000)
            elapsed = time.monotonic() - started
            charset = resp.headers.get_content_charset() or "utf-8"
            return {"ok": True, "url": url, "final_url": resp.geturl(), "status": resp.status,
                    "seconds": round(elapsed, 2), "bytes": len(raw),
                    "html": raw.decode(charset, errors="ignore")}
    except ssl.SSLError as exc:
        return {"ok": False, "url": url, "error": f"SSL certificate problem: {exc.reason or exc}", "kind": "ssl"}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "url": url, "error": f"HTTP {exc.code}", "kind": "http", "status": exc.code}
    except urllib.error.URLError as exc:
        reason = exc.reason
        kind = "ssl" if isinstance(reason, ssl.SSLError) else "dns" if isinstance(reason, socket.gaierror) else "network"
        return {"ok": False, "url": url, "error": str(reason), "kind": kind}
    except (socket.timeout, TimeoutError):
        return {"ok": False, "url": url, "error": f"timed out after {timeout:.0f}s", "kind": "timeout"}


def analyze_html(html: str, url: str = "", seconds: float | None = None, size: int | None = None,
                 now_year: int | None = None) -> dict:
    now_year = now_year or _dt.date.today().year
    c = _Collector()
    try:
        c.feed(html)
    except Exception:
        pass
    meta = {}
    for m in c.metas:
        key = (m.get("name") or m.get("property") or "").lower()
        if key:
            meta[key] = m.get("content", "")
    hrefs = [h.strip() for h in c.hrefs]
    low_html = html.lower()
    text = " ".join(c.text_parts)

    issues, good = [], []

    def issue(points, key, finding, angle):
        issues.append({"key": key, "points": points, "finding": finding, "pitch_angle": angle})

    host = re.sub(r"^https?://", "", url or "").split("/")[0].lower()
    if url and url.lower().startswith("http://"):
        issue(15, "no_https", "Site doesn't use HTTPS (browsers show 'Not secure')",
              "Browsers label your site 'Not secure', which puts visitors off, especially before they call or fill a form.")
    elif url:
        good.append("HTTPS enabled")
    if any(h in host for h in FREE_HOSTS):
        sunset = " (Google shut down business.site websites in 2024, so this link is likely dead)" if "business.site" in host else ""
        issue(10, "free_subdomain", f"Runs on a free builder subdomain ({host}){sunset}",
              "A proper .com / .in domain looks more established and is easier to remember and share.")

    if "viewport" not in meta:
        issue(20, "no_viewport", "No mobile viewport tag, so the page renders as a zoomed-out desktop site on phones",
              "Most people searching for a local business are on their phones, and right now the site is hard to use there.")
    else:
        good.append("Mobile viewport set")

    title = re.sub(r"\s+", " ", c.title).strip()
    if not title or title.lower() in GENERIC_TITLES or len(title) < 8:
        issue(8, "weak_title", f"Weak page title ({title or 'missing'!r})",
              "Google shows this title in search results. It should say what you do and where (e.g. 'Dental Clinic in Kukatpally').")
    else:
        good.append(f"Page title: {title[:60]}")
    if not meta.get("description"):
        issue(6, "no_description", "No meta description",
              "Without it, Google picks random text from the page for your search result.")

    has_tel = any(h.lower().startswith("tel:") for h in hrefs)
    if not has_tel:
        issue(10, "no_click_to_call", "Phone number isn't tappable (no click-to-call link)",
              "On a phone, customers can't tap to call, so some of them won't call at all.")
    else:
        good.append("Click-to-call link")
    has_wa = any(re.search(r"wa\.me/|api\.whatsapp\.com|whatsapp://|web\.whatsapp\.com", h, re.I) for h in hrefs) \
        or "wa.me/" in low_html
    if not has_wa:
        issue(10, "no_whatsapp", "No WhatsApp link",
              "Many customers prefer to WhatsApp rather than call. A WhatsApp button turns visits into chats.")
    else:
        good.append("WhatsApp link")
    booking = re.search(r"calendly|practo|book(ing)?\s*(now|an?\s*appointment)|appointment|reserve|zomato\.com|"
                        r"swiggy\.com|dineout|booksy|fresha|setmore|simplybook|tidycal|cal\.com", low_html)
    if c.forms == 0 and not booking:
        issue(8, "no_enquiry", "No enquiry form or booking option",
              "People browsing after hours have no way to leave an enquiry, so those leads are lost.")
    else:
        good.append("Enquiry form or booking option")
    has_map = c.iframes_maps > 0 or any(re.search(r"google\.[a-z.]+/maps|maps\.app\.goo\.gl|goo\.gl/maps|maps\.google", h)
                                        for h in hrefs)
    if not has_map:
        issue(5, "no_map", "No map or directions link", "A 'Get directions' button helps walk-in customers find you.")
    else:
        good.append("Map / directions")
    jsonld = " ".join(c.jsonld)
    if not any(t in jsonld for t in LOCAL_TYPES):
        issue(4, "no_local_schema", "No LocalBusiness structured data",
              "Structured data helps Google understand your address, hours and phone number for local results.")
    else:
        good.append("LocalBusiness structured data")
    if "og:image" not in meta:
        issue(4, "no_og_image", "No link-preview image (og:image)",
              "When the link is shared on WhatsApp it shows as plain text instead of a nice preview card.")

    years = [int(y) for y in re.findall(r"(?:©|&copy;|copyright)\s*(?:\d{4}\s*[-–]\s*)?((?:19|20)\d{2})", html, re.I)]
    if years and max(years) <= now_year - 2:
        issue(8, "outdated", f"Footer says © {max(years)}, so the site looks unmaintained",
              f"The footer still says {max(years)}. Visitors may wonder if the business is still open.")

    if seconds is not None and seconds > 3:
        issue(6, "slow", f"Homepage HTML took {seconds:.1f}s to load (before images)",
              "The page is slow to load, and visitors on mobile data often give up before it opens.")
    if size is not None and size > 500_000:
        issue(4, "heavy_html", f"Homepage HTML is {size / 1024:.0f} KB (heavy)",
              "The page is heavy, which makes it slow on mobile data.")
    if c.imgs > 60:
        issue(3, "many_images", f"{c.imgs} images on the homepage", "Too many unoptimised images slow the page down.")

    generator = meta.get("generator", "")
    builder = next((b for b in ("WordPress", "Wix", "Blogger", "Weebly", "Squarespace", "Shopify", "Webflow",
                                "GoDaddy", "Joomla", "Drupal", "Framer") if b.lower() in (generator + low_html[:20000]).lower()),
                   generator or "unknown")
    socials = sorted({s for s in ("instagram", "facebook", "youtube", "linkedin", "x.com", "twitter")
                      if any(s in h.lower() for h in hrefs)})

    score = min(100, sum(i["points"] for i in issues))
    issues.sort(key=lambda i: -i["points"])
    return {
        "url": url, "title": title, "builder": builder, "socials": socials,
        "load_seconds_html": seconds, "html_kb": round(size / 1024) if size else None,
        "images": c.imgs, "forms": c.forms, "words": len(text.split()),
        "opportunity_score": score,
        "verdict": ("Big opportunity" if score >= 50 else "Some quick wins" if score >= 25 else
                    "Site is in good shape: pitch something else (ads, SEO, automation) or skip"),
        "issues": issues, "good": good,
        "top_pitch_angles": [i["pitch_angle"] for i in issues[:3]],
    }


def check(url: str) -> dict:
    res = fetch(url)
    if not res["ok"]:
        err = res["error"]
        blocked = bool(re.search(r"tunnel|proxy|forbidden|network is unreachable|temporary failure", err, re.I))
        if blocked:
            verdict = ("Couldn't reach the site from this environment (network restricted). That says nothing about the site. "
                       "Check it in a browser or save the page and use --html.")
            angle = None
        elif res.get("kind") == "ssl":
            verdict = "Site has an SSL/certificate problem. Confirm in a browser before pitching it."
            angle = ("If it shows a security warning in your browser too: visitors see a warning screen before your site opens, "
                     "and most of them turn back.")
        else:
            verdict = f"Site didn't load ({err}). Confirm in a browser before pitching it."
            angle = ("If it doesn't open in your browser either: the website link on your Google listing doesn't open, "
                     "so people who were ready to contact you are leaving.")
        return {
            "url": res["url"], "opportunity_score": None, "verdict": verdict, "error": err,
            "issues": [], "good": [], "top_pitch_angles": [angle] if angle else [],
            "needs_manual_check": True,
        }
    return analyze_html(res["html"], res["final_url"], res["seconds"], res["bytes"])


def render(r: dict) -> str:
    score = "?" if r["opportunity_score"] is None else r["opportunity_score"]
    lines = [f"🔎 SITE CHECK — {r['url']}",
             f"Opportunity Score: {score}/100 — {r['verdict']}"]
    if r.get("title") is not None and "error" not in r:
        speed = (f"HTML: {r['html_kb']} KB in {r['load_seconds_html']}s · "
                 if r.get("html_kb") is not None and r.get("load_seconds_html") is not None else "Speed: not measured (offline) · ")
        lines.append(f"Title: {r.get('title') or '(none)'} · Builder: {r.get('builder')} · {speed}"
                     f"Images: {r.get('images')} · Socials: {', '.join(r.get('socials') or []) or 'none linked'}")
    lines.append("")
    if r["issues"]:
        lines.append("Problems found (biggest first):")
        for i in r["issues"]:
            lines.append(f"  • {i['finding']}")
        lines.append("")
    if r["top_pitch_angles"]:
        lines.append("Top pitch angles:")
        for n, a in enumerate(r["top_pitch_angles"], 1):
            lines.append(f"  {n}. {a}")
    if r["good"]:
        lines.append("")
        lines.append("Already good: " + "; ".join(r["good"]))
    return "\n".join(lines)


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or "-h" in args or "--help" in args:
        print(__doc__)
        return 0 if args else 2
    as_json, as_csv = "--json" in args, "--csv" in args
    args = [a for a in args if a not in ("--json", "--csv")]
    results = []
    if "--html" in args:
        i = args.index("--html")
        path = args[i + 1]
        url = args[args.index("--url") + 1] if "--url" in args else ""
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                html = fh.read()
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        results.append(analyze_html(html, url))
    else:
        for n, url in enumerate(args):
            if n:
                time.sleep(1)  # be polite in batch mode
            results.append(check(url))
    if as_json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2, ensure_ascii=False))
    elif as_csv:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["url", "opportunity_score", "verdict", "top_issue_1", "top_issue_2", "top_issue_3"])
        for r in sorted(results, key=lambda x: -(x["opportunity_score"] if x["opportunity_score"] is not None else -1)):
            top = [i["finding"] for i in r["issues"][:3]] + ["", "", ""]
            score = "" if r["opportunity_score"] is None else r["opportunity_score"]
            w.writerow([r["url"], score, r["verdict"], *top[:3]])
        print(buf.getvalue().rstrip())
    else:
        print("\n\n".join(render(r) for r in results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
