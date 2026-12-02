<p align="center">
  <img src="assets/banner.svg" alt="pitch-pack — Any local business → a pitch they actually reply to." width="100%">
</p>

<p align="center">
  <a href="https://github.com/SumanthChary/pitch-pack/stargazers"><img src="https://img.shields.io/github/stars/SumanthChary/pitch-pack?style=flat&color=A78BFA" alt="Stars"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-F472B6" alt="MIT"></a>
  <img src="https://img.shields.io/badge/for-freelancers%20·%20agencies%20·%20students-1E1915" alt="For">
  <img src="https://img.shields.io/badge/dependencies-0-A78BFA" alt="Zero dependencies">
</p>

<h3 align="center">Stop sending "Hi, I make websites, interested?" and start getting replies.</h3>

---

Every freelancer selling websites, SEO, ads or AI automation to small businesses knows the problem: **generic cold messages get ignored.**

The messages that get replies say something specific: *"your site doesn't open properly on phones, your Google listing has no booking link, and here's a free 2-minute preview of a fix."* Writing that by hand for every business takes an hour.

**pitch-pack** turns one business name into a complete, personalised **Pitch Pack** in about a minute.

## ⚡ What you get

```
💼 PITCH PACK — Sri Sai Dental Care, Kukatpally

Snapshot      4.6★ (128 reviews) · old single-page site · Instagram quiet for 5 months
Top 3         1. Site isn't built for phones → patients on mobile go back to Google
problems      2. No tap-to-call / WhatsApp → booking takes extra steps
              3. "Not secure" + © 2018 footer → looks abandoned
Offer         Mobile-first site + WhatsApp booking · ₹14,999 · 5 days · pay 50% after preview

📱 WhatsApp (≤ 60 words)        📧 Email (subject + ≤ 120 words)
📸 Instagram / LinkedIn DM       📞 30-sec call opener + discovery questions
🚶 Walk-in script                🔁 Day 3 / 7 / 14 follow-ups, then stop
🛡️ Objection replies             🎨 One-shot demo-site prompt for Lovable / Bolt / v0
```

👉 [Full sample Pitch Pack](examples/sample-pitch-pack.md)

## 🔎 Built-in site checker

```console
$ python3 site_check.py http://srisaidental.in
🔎 SITE CHECK — http://srisaidental.in
Opportunity Score: 98/100 — Big opportunity

Problems found (biggest first):
  • No mobile viewport tag, so the page renders as a zoomed-out desktop site on phones
  • Site doesn't use HTTPS (browsers show 'Not secure')
  • Phone number isn't tappable (no click-to-call link)
  • No WhatsApp link
  • Weak page title ('Home')
  • Footer says © 2018, so the site looks unmaintained
  …
Top pitch angles:
  1. Most people searching for a local business are on their phones, and right now the site is hard to use there.
  2. Browsers label your site 'Not secure', which puts visitors off, especially before they call or fill a form.
  3. On a phone, customers can't tap to call, so some of them won't call at all.
```

It checks mobile, speed, HTTPS, click-to-call, WhatsApp, enquiry or booking options, maps, title and description, LocalBusiness schema, link-preview image, an outdated © year, free builder subdomains (including dead `business.site` links), the site builder and social links.

**Batch a lead list:** `python3 site_check.py url1 url2 url3 --csv` gives you a CSV ranked by opportunity.

**Honest by design:** if the site can't be fetched (firewall, proxy, timeout), it **never** claims "your site is down". It tells you to confirm in a browser first.

## 📦 Install

**Claude.ai / Claude app:** download [`dist/pitch-pack.zip`](dist/pitch-pack.zip), then open **Customize → Skills** and upload it. With web search on, Claude can look up the business's Google profile itself.

**Claude Code**
```bash
/plugin marketplace add SumanthChary/pitch-pack
/plugin install pitch-pack@pitch-pack
```

**Any agent (Codex, Cursor, Gemini CLI…)**
```bash
npx skills add SumanthChary/pitch-pack
```

## 🧰 What's inside

```
skills/pitch-pack/
├── SKILL.md                    # workflow: research → 3 problems → offer → pack → demo
├── references/
│   ├── audit-checklist.md      # website + Google Business Profile checks, with cost-to-business framing
│   ├── pitch-templates.md      # WhatsApp, email, DM, call, walk-in, follow-ups, objections
│   ├── pricing-packages.md     # package ladder (₹ and $), risk-reducers
│   └── demo-site-prompt.md     # one-shot prompt for a "concept preview" site
└── scripts/site_check.py       # homepage audit + Opportunity Score (tested)
```

## 🤝 Outreach rules it follows

- **Personal, low-volume, honest.** One business at a time, real observations only, an easy way to say no, and a stop after the Day 14 follow-up.
- **Never invents** problems, reviews, rankings or numbers.
- **Demo sites only use real info**, are labelled "concept preview", stay unlisted, and come down if the business isn't interested.
- **Respects channel rules.** It knows the basics of TRAI DND limits in India, WhatsApp's stance on bulk messages to strangers, and GDPR/CAN-SPAM for email.

## 🧩 More free skills by Sumanth

| Skill | What it does |
|---|---|
| 🇮🇳 [india-mode](https://github.com/SumanthChary/india-mode) | Claude defaults to American. This makes it think Indian: ₹, lakh/crore, GST, UPI, Diwali, Hinglish |
| 🚀 [launch-check](https://github.com/SumanthChary/launch-check) | Pre-launch audit for AI-built apps: leaked keys, RLS, webhooks, SEO, with a Launch Score out of 100 |
| 📝 [exam-mode](https://github.com/SumanthChary/exam-mode) | Turns any syllabus topic into exam-ready answers for 2, 5 and 10 marks, plus viva questions |
| 💼 **pitch-pack** | You're here |

## 👋 Author

Built by **Sumanth Chary**, a freelance developer and digital marketer from Hyderabad who pitches local businesses for a living and turned his own process into this skill.

[Portfolio](https://sumanthchary.vercel.app) · [X @SumanthChary07](https://x.com/SumanthChary07) · [LinkedIn](https://www.linkedin.com/in/sumanthchary) · [hello@sumanthdev.me](mailto:hello@sumanthdev.me)

**⭐ Star it** if it lands you a client. And tell me about it!

<p align="center"><sub>MIT © 2026 Sumanth Chary</sub></p>
