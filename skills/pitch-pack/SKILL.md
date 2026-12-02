---
name: pitch-pack
description: Turns any local or small business into a ready-to-send freelance pitch. Audits their website (or lack of one) and Google Business Profile, finds 3 specific, evidence-backed problems, and writes a personalised WhatsApp message, cold email, Instagram/LinkedIn DM, 30-second call script, follow-up sequence, objection replies, package pricing, and a one-shot demo-site prompt for Lovable/Bolt/v0. Use when the user is a freelancer or agency selling websites, SEO, ads, automation or AI agents and says "pitch this business", "cold outreach", "find problems with their website", "write a cold email/DM", "how do I get clients", or gives a business name, Google Maps link or URL.
license: MIT
---

# pitch-pack 💼

Generic cold messages ("Hi, I make websites, interested?") get ignored. Messages that say **"I noticed your site doesn't open properly on phones and your Google listing has no booking link — here's a 2-minute preview of a fix"** get replies.

This skill turns one business name into a complete, personalised **Pitch Pack**: audit → 3 concrete problems → offer → messages for every channel → demo → follow-ups.

## Workflow

### 1. Collect what you can see (don't guess)
Ask for, or look up if you have web access:
- Business name, category, city/area
- Website URL (or confirm they have none)
- Google Business Profile: rating, number of reviews, photos, hours, whether the website/booking/WhatsApp links are set, owner responses to reviews
- Instagram/Facebook presence, last post date
- What **the user** sells (website, redesign, SEO, ads, WhatsApp automation, AI chatbot, booking system) and their price range

If there's a website, run:
```bash
python3 scripts/site_check.py https://example.com            # human report
python3 scripts/site_check.py https://a.com https://b.com --csv   # batch for a lead list
python3 scripts/site_check.py --html saved_page.html          # offline (no network)
```
It reports speed, page weight, HTTPS, mobile viewport, title/description, click-to-call, WhatsApp link, contact form, maps, LocalBusiness schema, social links, outdated copyright year, site builder, plus an **Opportunity Score** (higher = more for you to fix) and ready-made pitch angles.

### 2. Pick the 3 strongest problems
Use `references/audit-checklist.md`. A good problem is:
- **Specific and verifiable** ("your site takes 9 seconds to load on mobile", not "your site is bad")
- **Tied to money** for *their* business (missed calls, lost bookings, lower Google ranking, looking less trustworthy than the competitor down the road)
- **Something the user can fix**

Never invent problems, reviews, rankings or numbers. If unsure, phrase it as an observation ("I couldn't find a booking link on…").

### 3. Choose the offer
One clear offer, sized to the business — see `references/pricing-packages.md`. Lead with the smallest valuable step (a fix, a one-page site, a WhatsApp button + Google profile clean-up), not a ₹2 lakh redesign.

### 4. Write the Pitch Pack
Use `references/pitch-templates.md`. Output this structure:

```
💼 PITCH PACK — <Business>, <Area>

Snapshot: what they do, where they show up online, rating/reviews
Top 3 problems (with evidence) → what each costs them
The offer: <package>, <price>, <timeline>, <one guarantee or risk-reducer>

📱 WhatsApp message (≤ 60 words)
📧 Email (subject + ≤ 120 words)
📸 Instagram / LinkedIn DM (≤ 50 words)
📞 30-second call opener + 3 discovery questions + close
🚶 Walk-in script (for shops/clinics nearby)
🔁 Follow-ups: Day 3, Day 7, Day 14 (then stop)
🛡️ Likely objections → replies
🎨 Demo-site prompt (paste into Lovable/Bolt/v0)
```

Match language to the owner: English by default; Hinglish or a regional language (Telugu, Tamil, Hindi…) when the user asks or the business clearly operates in it.

### 5. Demo site (the unfair advantage)
A free preview built from their real details converts better than any message. Generate the prompt from `references/demo-site-prompt.md`. Rules: use only real information, label it a "concept preview", keep it unlisted, and take it down if they're not interested.

## Ground rules

- **Personal, low-volume, honest outreach only.** One business at a time, real observations, an easy way to say no. No mass spam, no fake urgency, no pretending to be a customer.
- Respect channel rules: in India, unsolicited telemarketing to DND-registered numbers is restricted (TRAI); WhatsApp bans accounts that bulk-message strangers; email to EU/UK/US contacts must follow GDPR/CAN-SPAM (identify yourself, honour opt-outs). When unsure, prefer email or a walk-in.
- Don't criticise the owner or their current developer. Problems are opportunities, not insults.
- Use competitors only as neutral context ("other clinics in Kukatpally show a booking button on Google"), never to disparage.
- If the business is already doing great online, say so and suggest a smaller or different offer — or skip them.
