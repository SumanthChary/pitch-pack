import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "pitch-pack", "scripts"))
import site_check as sc  # noqa: E402

OLD_SITE = """<html><head><title>Home</title></head><body>
<h1>Sri Sai Dental Care</h1><p>Call us: 98765 43210</p>
<p>Address: Kukatpally, Hyderabad</p>
<footer>© 2018 Sri Sai Dental Care</footer></body></html>"""

GOOD_SITE = """<!doctype html><html lang="en"><head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sri Sai Dental Care — Dental Clinic in Kukatpally, Hyderabad</title>
<meta name="description" content="Painless dental treatment in Kukatpally. Book on WhatsApp.">
<meta property="og:image" content="https://srisaidental.in/og.jpg">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"Dentist","name":"Sri Sai Dental Care"}</script>
</head><body>
<a href="tel:+919876543210">Call</a>
<a href="https://wa.me/919876543210?text=Hi">WhatsApp</a>
<a href="https://maps.app.goo.gl/abc">Directions</a>
<a href="https://instagram.com/srisaidental">Instagram</a>
<form><input name="name"></form>
<footer>© 2026 Sri Sai Dental Care</footer></body></html>"""


class AnalyzeTests(unittest.TestCase):
    def test_old_site_big_opportunity(self):
        r = sc.analyze_html(OLD_SITE, "http://srisaidental.in", seconds=4.2, size=20000, now_year=2026)
        keys = {i["key"] for i in r["issues"]}
        for k in ("no_https", "no_viewport", "weak_title", "no_click_to_call", "no_whatsapp",
                  "no_enquiry", "no_map", "outdated", "slow"):
            self.assertIn(k, keys, k)
        self.assertGreaterEqual(r["opportunity_score"], 50)
        self.assertEqual(r["verdict"], "Big opportunity")
        self.assertEqual(len(r["top_pitch_angles"]), 3)
        self.assertIn("phones", r["top_pitch_angles"][0])  # viewport is the biggest issue

    def test_good_site_low_opportunity(self):
        r = sc.analyze_html(GOOD_SITE, "https://srisaidental.in", seconds=0.8, size=15000, now_year=2026)
        self.assertLess(r["opportunity_score"], 25, r["issues"])
        self.assertIn("instagram", r["socials"])
        self.assertTrue(any("LocalBusiness" in g for g in r["good"]))

    def test_free_subdomain_and_business_site(self):
        r = sc.analyze_html(GOOD_SITE, "https://srisaidental.business.site", now_year=2026)
        issue = next(i for i in r["issues"] if i["key"] == "free_subdomain")
        self.assertIn("2024", issue["finding"])

    def test_copyright_range(self):
        html = GOOD_SITE.replace("© 2026", "© 2015-2023")
        r = sc.analyze_html(html, "https://x.in", now_year=2026)
        self.assertIn("outdated", {i["key"] for i in r["issues"]})

    def test_score_capped(self):
        r = sc.analyze_html("<html></html>", "http://x.wixsite.com/site", seconds=9, size=900000, now_year=2026)
        self.assertLessEqual(r["opportunity_score"], 100)


class FetchFailureTests(unittest.TestCase):
    """A failed fetch must never be reported as 'the business's site is down' without a manual check."""

    def run_with(self, fake):
        orig = sc.fetch
        sc.fetch = lambda url, timeout=15.0: fake
        try:
            return sc.check("https://x.in")
        finally:
            sc.fetch = orig

    def test_proxy_block_is_not_site_down(self):
        r = self.run_with({"ok": False, "url": "https://x.in", "kind": "network",
                           "error": "Tunnel connection failed: 403 Forbidden"})
        self.assertIsNone(r["opportunity_score"])
        self.assertEqual(r["top_pitch_angles"], [])
        self.assertIn("says nothing about the site", r["verdict"])
        self.assertIn("?/100", sc.render(r))

    def test_dns_failure_needs_confirmation(self):
        r = self.run_with({"ok": False, "url": "https://x.in", "kind": "dns", "error": "Name or service not known"})
        self.assertTrue(r["needs_manual_check"])
        self.assertTrue(r["top_pitch_angles"][0].startswith("If it doesn't open"))


class CliTests(unittest.TestCase):
    def test_offline_html(self):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
            f.write(OLD_SITE)
        try:
            self.assertEqual(sc.main(["--html", f.name, "--url", "http://x.in"]), 0)
            self.assertEqual(sc.main(["--html", f.name, "--json"]), 0)
        finally:
            os.unlink(f.name)

    def test_usage(self):
        self.assertEqual(sc.main([]), 2)
        self.assertEqual(sc.main(["--html", "/no/such.html"]), 2)


if __name__ == "__main__":
    unittest.main()
