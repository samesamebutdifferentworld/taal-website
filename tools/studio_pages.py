import re
"""Builds the studio pages (gyms, wellness, yoga, Pilates) from the copy the
studio-type toggle uses in index.html, and keeps the nav and footer of every
inner page the same.

Run from the repo root:  python3 tools/studio_pages.py
"""
import html, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / 'public'
T = json.loads(subprocess.check_output(['node', str(ROOT / 'tools/extract_t.js'), str(PUB / 'index.html')]))

MARK = ('<svg{cls} width="{s}" height="{s}" viewBox="0 0 24 24" aria-hidden="true">'
        '<rect class="ts" x="2.5" y="4" width="3" height="16" rx="1.5" fill="#A8382B"/>'
        '<rect class="t2" x="8.5" y="7" width="3" height="10" rx="1.5" fill="#0F5C57"/>'
        '<circle class="tk" cx="15.5" cy="12" r="2.1" fill="none" stroke="#13201E" stroke-width="1.6"/>'
        '<rect class="t3" x="19.5" y="7" width="3" height="10" rx="1.5" fill="#0F5C57"/></svg>')

# The large looping mark used as the art on the compare and leaving pages.
ART = ('<div class="art" aria-hidden="true"><svg class="tala-loop" viewBox="0 0 24 24">'
       '<rect class="ts" x="2.5" y="4" width="3" height="16" rx="1.5" fill="#A8382B"/>'
       '<rect class="t2" x="8.5" y="7" width="3" height="10" rx="1.5" fill="#0F5C57"/>'
       '<circle class="tk" cx="15.5" cy="12" r="2.1" fill="none" stroke="#13201E" stroke-width="1.4"/>'
       '<rect class="t3" x="19.5" y="7" width="3" height="10" rx="1.5" fill="#0F5C57"/></svg></div>')

FAVICON = ("data:image/svg+xml,%3Csvg width='64' height='64' viewBox='0 0 24 24' xmlns='http://www.w3.org/2000/svg'%3E"
           "%3Crect width='24' height='24' rx='5.76' fill='%230F5C57'/%3E%3Cg transform='translate(3.5 3.5) scale(0.7083)'%3E"
           "%3Crect x='2.5' y='4' width='3' height='16' rx='1.5' fill='%23E59A8C'/%3E%3Crect x='8.5' y='7' width='3' height='10' rx='1.5' fill='%23F2F3EE'/%3E"
           "%3Ccircle cx='15.5' cy='12' r='2.1' fill='none' stroke='%23F2F3EE' stroke-width='1.8'/%3E"
           "%3Crect x='19.5' y='7' width='3' height='10' rx='1.5' fill='%23F2F3EE'/%3E%3C/g%3E%3C/svg%3E")

# file, key in T, menu label, how the page names the studio, the team, the sample brand
KINDS = [
    ('gyms.html', 'fitness', 'Gyms', 'your gym', 'coaches', ('Forge', '#24365C')),
    ('wellness.html', 'wellness', 'Wellness', 'your wellness studio', 'therapists', ('Haven', '#155E5A')),
    ('yoga-pilates.html', 'yoga', 'Yoga and Pilates', 'your yoga or Pilates studio', 'teachers', ('Still', '#5E2C4E'), 'yoga and Pilates studios'),
    ('dance.html', 'dance', 'Dance', 'your dance studio', 'teachers', ('Pulse', '#8A3324')),
    ('martial-arts.html', 'martial', 'Martial arts', 'your martial arts club', 'coaches', ('Kaizen', '#3B2F2F')),
    ('climbing.html', 'climbing', 'Climbing', 'your climbing wall', 'staff', ('Crux', '#4D5A2C')),
]

# Page titles: the words studios search for first, then taal.
TITLES = {
    'gyms.html': 'Gym booking software, with your own app: taal',
    'wellness.html': 'Booking software for wellness studios, with your own app: taal',
    'yoga-pilates.html': 'Yoga and Pilates studio booking software, with your own app: taal',
    'dance.html': 'Dance studio booking software, with your own app: taal',
    'martial-arts.html': 'Martial arts club booking software, with your own app: taal',
    'climbing.html': 'Climbing wall booking software, with your own app: taal',
}

# Old addresses that now live on a combined page.
REDIRECTS = {'yoga.html': 'yoga-pilates.html', 'pilates.html': 'yoga-pilates.html', 'personal-trainers.html': 'solo.html', 'therapists.html': 'solo.html'}

e = html.escape


def nav(current=''):
    items = [('compare.html', 'Compare costs'), ('index.html#pricing', 'Pricing'), ('leaving.html', 'Leaving taal')]
    lis = ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a></li>' for h, t in items)
    return (f'<nav><div class="wrap">\n  <a class="logo" href="index.html" aria-label="taal home">{MARK.format(s=24, cls=' class="beat"')}taal</a>\n'
            f'  <ul>{lis}</ul>\n  <a class="btn btn-seal" href="demo.html">Build your demo</a>\n</div></nav>')


PILL = ('<a class="float-go" href="{href}"><span class="fg-t"><b>Your own app</b><small>Free demo, ready in a minute</small></span>'
        '<span class="fg-b">Build your demo<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span></a>\n')


def footer(current='', demo='demo.html', pill=True):
    def a(h, t, extra=''):
        return f'<a href="{h}"{extra}{" aria-current=\"page\"" if h == current else ""}>{t}</a>'
    studios = ''.join(a(f, label) for f, _, label, *_ in KINDS) + a('solo.html', 'Trainers and therapists')
    before = a('compare.html', 'Compare costs') + a('/guides/', 'Guides') + a('leaving.html', 'Leaving taal') + a('privacy.html', 'Privacy') + '<a class="mail" href="mailto:hello@taal.solutions">Contact</a>'
    return ((PILL.format(href=demo) if pill else '') + f'<footer><div class="wrap foot">\n'
            f'  <div class="foot-brand"><a class="logo" href="index.html" aria-label="taal home">{MARK.format(s=20, cls='')}taal</a><p>Studio software made in London for independent gyms, studios and clubs.</p></div>\n'
            f'  <div class="foot-col foot-two"><span class="foot-h">For your studio</span>{studios}</div>\n'
            f'  <div class="foot-col"><span class="foot-h">Before you sign</span>{before}</div>\n'
            '</div></footer>\n'
            "<script>(function () { const EMAIL = 'hello@taal.solutions'; if (EMAIL.includes('@')) document.querySelectorAll('a.mail').forEach(a => { a.href = 'mailto:' + EMAIL; if (a.textContent === 'EMAIL') a.textContent = EMAIL; });\n"
            "  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('seen'); io.unobserve(e.target); } }), { threshold: .35 });\n"
            "  document.querySelectorAll('.coda, .line-in').forEach(el => io.observe(el));\n"
            "  if (location.hash) { const d = document.querySelector(location.hash); if (d && d.tagName === 'DETAILS') d.open = true; }\n"
            "})();</script>\n<script src='/js/rhythm.js' defer></script>")


def head(title, desc):
    return f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://taal.solutions/img/share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="taal: your own booking app, in your brand, that you own">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F2F3EE">
<link rel="icon" href="{FAVICON}">
<link rel="preload" href="fonts/funnel-display.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="page.css">
<link rel="stylesheet" href="/app-mock.css">
<link rel="stylesheet" href="/app-styles.css">
<link rel="stylesheet" href="/rhythm.css">
</head>
<body>
'''


# Each kind of studio's look in the app (theme.style in the booking app).
STYLE = {'fitness': 'strong', 'wellness': 'flow', 'yoga': 'still', 'pilates': 'still', 'dance': 'stage', 'martial': 'ring', 'climbing': 'crux', 'trainer': 'strong', 'therapist': 'flow'}


def phone(k, brand, colour, style='flow'):
    AR = '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    def book_word(l):
        w = l.lower()
        if re.search(r'[^su]s$', w):
            one = w[:-2] if re.search(r'(ss|ch|sh|x)es$', w) else w[:-1]
            return f"Book {'an' if one[0] in 'aeiou' else 'a'} {one}"
        return f'Book {w}'
    tiles = ''.join((f'<div class="app-path"><span><b>{e(book_word(t))}</b><small><span>4 with space today</span><i></i><i></i><i></i><i></i></small></span><em>{AR}</em></div>' if i == 0
                     else f'<div class="app-line"><span><b>{e(t)}</b><small>See what\'s on</small></span>{AR}</div>') for i, (t, img) in enumerate(k['tiles']))
    rows = ''.join(f'<div class="app-row"><span>{e(n)}</span><i style="--w:{w}%"></i><b>{e(v)}</b></div>' for n, w, v, *_ in k['rows'])
    nw, nn, nwith = k['next']
    return f'''<div class="phone" aria-label="Sample {e(k['sub'].lower())} studio app, home screen">
      <div class="app rhythm-mock" data-style="{style}" style="--brand:{colour}">
        <div class="app-top">
          <div class="app-id"><span class="app-mono" aria-hidden="true">{brand[0]}</span><span class="app-words"><span class="app-name">{brand}</span><span class="app-sub">{e(k['sub'])}</span></span></div>
          <span class="app-chat" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 5h16v11H8l-4 4z"/></svg></span>
        </div>
        <div class="app-photo"><small>{e(re.sub(r' (\d\d:\d\d)$', r' at \1', nw.replace('Next up, ', '')))}</small><strong class="{'long' if len(nn) > 11 else ''}">{e(nn)}</strong><span>{e(nwith)}</span></div>
        <div class="app-week"><div><span class="today"><i></i>M</span><span><i class="ring"></i>T</span><span><i></i>W</span><span><i class="ring"></i>T</span><span><i></i>F</span><span><i></i>S</span><span><i></i>S</span></div><p>Your week<br>2 booked</p></div>
        <div>{tiles}</div>
        <div class="app-head"><b>Your credits</b><a>Buy more</a></div>
        <div class="app-card"><h4>{e(k['card'][0])} <span>{e(k['card'][1])}</span></h4>{rows}</div>
        <div class="app-nav" aria-hidden="true">
          <span class="on"><svg viewBox="0 0 24 24"><path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>Home</span>
          <span><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>Book</span>
          <span class="qr"><i><svg viewBox="0 0 24 24"><path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2v2h-2zM18 14h2v2h-2zM14 18h2v2h-2zM18 18h2v2h-2z"/></svg></i>Sign in</span>
          <span><svg viewBox="0 0 24 24"><path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/></svg>Buy</span>
          <span><svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>Me</span>
        </div>
      </div>
    </div>'''


def cols(pairs, cls=''):
    return f'<div class="cols{cls}">' + ''.join(f'<div><h3>{e(h)}</h3><p>{e(p)}</p></div>' for h, p in pairs) + '</div>'


def fold(id_, title, small, body, open_=False):
    return (f'<details class="fold" id="{id_}"{" open" if open_ else ""}><summary><h2>{title}</h2><small>{small}</small></summary>\n'
            f'  <div class="in">{body}</div>\n</details>')


def coda(title, text, href, extra=''):
    return f'''<section class="coda">
  <div class="giant" aria-hidden="true"><span class="g-sam"></span><span>taal</span></div>
  <div class="wrap">
    <h2>{title}</h2>
    <div class="cta"><p>{text}</p><a class="btn btn-seal" href="{href}">Try your free demo</a>{extra}</div>
  </div>
</section>'''


def studio_page(file, key, label, studio, team, brand, plural=None):
    k = T[key]; c = k['copy']
    people = c['people']
    plural = plural or studio.replace('your ', '') + 's'
    title = TITLES.get(file, f'Booking app for {plural}: taal')
    desc = f"Your own booking app for {plural}, in your brand. {c['show1']} Pay once from £1,900, or spread it over 12 or 24 months."
    others = ''.join(f'<a href="{f}"{" aria-current=\"page\"" if f == file else ""}>{l}</a>' for f, _, l, *_ in KINDS)
    folds = '\n'.join([
        fold('members', f'For your {people}', 'Their own app, in your name', cols([(c['f1h'], c['f1']), (c['f2h'], c['f2']), (c['f3h'], c['f3']), (c['f4h'], c['f4'])], ' four')),
        fold('team', f'For your {team}', 'Their diary, notes and plans', cols([(c['show3h'], c['show3']), (c['t3h'], c['t3']), (c['t4h'], c['t4'])])),
        fold('studio', 'For you', 'One place for it all', cols([(c['s1h'], c['s1']), (c['show2h'], c['show2']), (c['s3h'], c['s3']), ('Moving across', c['s6'])], ' four')),
    ])
    lede = f"{e(c['show1'])} In your name, on your {people}' phones. Pay once from £1,900."
    out = head(title, desc) + nav() + f'''

<header class="head"><div class="wrap">
  <div>
    <h1><span>Your own booking app.</span><span class="tone">For {studio}.</span></h1>
    <p class="lede">{lede}</p>
    <div class="go"><a class="btn btn-seal" href="demo.html?type={key}">Try your free demo</a><span>Ready in about a minute, with just your email</span></div>
  </div>
  <div class="art phone-wrap">
    {phone(k, *brand, STYLE.get(key, 'flow'))}
  </div>
</div></header>

<div class="folds"><div class="wrap">
{folds}
</div></div>

<section class="band"><div class="wrap">
  <h2 class="h2">Pay once. Then it's yours.</h2>
  <div class="figs">
    <div><b>£1,900</b><span>Once, for the booking system</span></div>
    <div><b>£2,900</b><span>With your own apps</span></div>
    <div><b>£30</b><span>A month to hosting and email, not to us</span></div>
  </div>
  <p class="note" style="margin-top:18px">Prices include VAT. Built around how your studio works. The care plan after year one is optional, at £30 a month, or £40 with your own apps.</p>
  <div class="links-row"><a href="compare.html">Compare three years</a><a href="index.html#pricing">Build your price</a><a href="leaving.html">What you keep if you leave</a></div>
</div></section>

''' + coda(f'See {studio} in it first.', 'A working version of your app, with your name and colours. Ready in about a minute.', f'demo.html?type={key}', f'<div class="others" aria-label="Other kinds of studio">{others}</div>') + '\n\n' + footer(file, f'demo.html?type={key}') + '\n</body>\n</html>\n'
    (PUB / file).write_text(out)


def leaving_page():
    keep = [
        ('The system', "Your licence is permanent once setup is paid. It keeps working after we've gone."),
        ('Hosting and email', "Accounts in your studio's name, on your own billing. Nothing to move."),
        ('Payments', "Your Stripe account is yours. Cards and Direct Debits stay set up."),
        ('Your apps', "Published under your own Apple and Google accounts, so they stay in the stores."),
        ('Your web address', 'Registered to you.'),
        ('Your data', 'In a database in your own account, not one shared with other studios.'),
        ('The code', "If we stop trading or can't support you for 90 days, you get the full source code, and any developer can look after it for you."),
    ]
    rows = ''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in keep)
    folds = '\n'.join([
        fold('export', 'How to export', "You don't need us for this", '<div class="prose"><p>In the back office, open <b>Import &amp; export</b> and download your clients, memberships, bookings, payments for any dates, and a sales journal for Xero, QuickBooks or Sage with VAT split out.</p>\n    <p>They\'re CSV files: they open in Excel, Numbers and Google Sheets, and other booking systems can import them. For the whole database as one file, ask us, or download it from your Cloudflare account.</p></div>'),
        fold('going', 'When you go', 'What we do', '<div class="prose"><ul><li>Remove our access to your accounts, and confirm it in writing.</li><li>Hand over what we hold for you: logins we set up, your brand files, a copy of your data and an up-to-date handover document, so another developer can take over in a day.</li><li>Delete our own copies once you have everything.</li></ul></div>'),
        fold('care', 'The care plan', 'Stopping it', '<div class="prose"><p>It\'s paid monthly and runs a year at a time. Tell us 30 days before it renews and it stops; there\'s nothing else to cancel. Your system keeps running without it, but without updates or support. If you have your own apps, Apple and Google ask for regular updates, so you\'d need someone to do those.</p></div>'),
    ])
    out = head('Leaving taal: what you keep and how to take it with you',
               "If you stop working with taal, your system, your apps and your data stay yours. Here's what you keep and how to export it.") + nav('leaving.html') + f'''

<header class="head"><div class="wrap">
  <div>
    <h1><span>Leaving taal.</span><span class="tone">It stays yours.</span></h1>
    <p class="lede">Stop working with us whenever you like. Your system keeps running, because it was never ours.</p>
  </div>
  {ART}
</div></header>

<section class="band"><div class="wrap">
  <h2 class="h2">What you keep</h2>
  <ul class="plain" style="margin-top:32px">{rows}</ul>
</div></section>

<div class="folds"><div class="wrap">
{folds}
</div></div>

''' + coda('See your studio in it first.', "We'd rather you knew all this before you start. Ask us anything on the call.", 'demo.html', '<a href="compare.html">Compare three years of costs</a>') + '\n\n' + footer('leaving.html') + '\n</body>\n</html>\n'
    (PUB / 'leaving.html').write_text(out)



# ─────────────── Trainers and therapists: the same app for one person ───────────────
SOLO = {
    'trainer': dict(
        label='Personal trainer', who='personal trainers', short='trainer',
        brand=('Sam Lee', '#24365C'), sub='Personal training',
        next=('Next up, Thu 07:00', 'Strength', 'with Sam'),
        tiles=[('Sessions', 'pt'), ('Your progress', ''), ('Packs and prices', '')],
        card=('Your sessions', 'Pack of 10'),
        rows=[('Sessions left', 60, '6 of 10'), ('Squat best', 100, '90 kg'), ('This month', 75, '6 done')],
        lede='Clients book your free times, buy session packs and see their progress, in an app with your name on it.',
        feats=[('Your diary, booked by clients', 'You set your hours. Clients pick a free time, and it lands in your diary and your phone calendar.'),
               ('Session packs', 'Single sessions or packs of 5 and 10, paid by card when they buy, so you never chase a payment.'),
               ('Workouts and progress', 'Log what you did and their personal bests. They see it in their app between sessions.'),
               ('Your cancellation rules', 'A late cancel uses the session, so your time is paid for. Moving a session is one tap.'),
               ('Reminders and messages', 'Reminders go out before every session, and clients can message you in the app.'),
               ('Gift cards', 'Sold in your app, for an amount or a set of sessions.')],
        demo='demo.html?type=trainer'),
    'therapist': dict(
        label='Therapist', who='therapists', short='therapist',
        brand=('Ana Rose', '#5E2C4E'), sub='Massage therapy',
        next=('Next up, Fri 12:30', 'Deep tissue', 'with Ana'),
        tiles=[('Treatments', 'deeptissue'), ('Health form', ''), ('Gift cards', '')],
        card=('Your treatments', 'Pack of 5'),
        rows=[('60 min massage', 40, '2 of 5 left'), ('Health form', 100, 'Done'), ('Next visit', 75, 'Fri 12:30')],
        lede='Clients choose a treatment, book a free time and fill in their health form once, in an app with your name on it.',
        feats=[('Treatments in their lengths', '30, 45 or 60 minutes, each priced your way, booked straight into your free times.'),
               ('Health form, once', 'Filled in before the first visit and kept with their notes, ready when they arrive.'),
               ('Treatment notes', 'Private notes after each appointment, there the next time they book.'),
               ('Intro offers and packs', 'A 3 for 2 to get them started, and packs that bring them back.'),
               ('Gift cards', 'Sold in your app, for an amount or a treatment, and sent on the day they choose.'),
               ('Reminders and your calendar', 'Clients get reminders, and every booking lands in the calendar on your phone.')],
        demo='demo.html?type=therapist'),
}
# One person's prices: about half of a studio's, paid the same ways.
SOLO_PRICE = dict(base=950, apps=500, s12=(200, 75), s24=(150, 45), a12=(100, 40), a24=(50, 25), care=(15, 20))
BRAND_PACK = [('Brand identity', 'Your logo, colours, lettering and a short guide, so everything you put out looks like you.', 'From £450'),
              ('Website', 'A site in your brand, written with you, with booking built in and your prices kept up to date from the app.', 'From £600'),
              ('Photography', 'A shoot in the space you work in, with a London photographer we work with, for your site, app and social.', 'Priced on the call')]


def solo_phone(k):
    """The sample app for one person: no Entry tab, their name at the top."""
    out = phone({'sub': k['sub'], 'next': k['next'], 'tiles': k['tiles'], 'card': k['card'], 'rows': k['rows']}, *k['brand'], STYLE[k['short']])
    out = re.sub(r'<span class="qr">.*?Sign in</span>\s*', '', out, flags=re.S)
    return out.replace('class="app-nav"', 'class="app-nav four"').replace(f'Sample {e(k["sub"].lower())} studio app', f'Sample app for {e(k["who"])}')


def solo_page():
    P = SOLO_PRICE
    g = lambda n: f'£{n:,}'
    both12 = (P['s12'][0] + P['a12'][0], P['s12'][1] + P['a12'][1])
    both24 = (P['s24'][0] + P['a24'][0], P['s24'][1] + P['a24'][1])
    title = 'Booking platform for personal trainers and therapists: taal'
    desc = (f'Your own booking platform as a personal trainer or therapist, in your brand. Clients book, buy packs and pay in it. '
            f'Pay once from {g(P["base"])}, with branding, a website and photography if you want them.')
    sw = lambda: ''.join(f'<button type="button" role="radio" data-for="{k}" aria-checked="{"true" if k == "trainer" else "false"}"{"" if k == "trainer" else " tabindex=\"-1\""}>{e(v["label"])}</button>' for k, v in SOLO.items())
    per = lambda fn: ''.join(f'<div data-for="{k}"{"" if k == "trainer" else " hidden"}>{fn(v)}</div>' for k, v in SOLO.items())
    style = '''<style>
.who { display:inline-grid; grid-template-columns:1fr 1fr; padding:4px; border-radius:999px; background:var(--stone); margin-bottom:26px; position:relative; }
.who::before { content:''; position:absolute; top:4px; bottom:4px; left:4px; width:calc(50% - 4px); border-radius:999px; background:var(--ink); transition:transform .4s var(--curve); }
.who:has([data-for=therapist][aria-checked=true])::before { transform:translateX(100%); }
.who button { position:relative; font:inherit; font-weight:600; font-size:15px; padding:10px 20px; border:0; background:none; color:var(--mute); border-radius:999px; cursor:pointer; transition:color .25s; }
.who button[aria-checked=true] { color:var(--paper); }
.who button:focus-visible { outline:2px solid var(--green); outline-offset:2px; }
.app-nav.four { grid-template-columns:repeat(4,1fr) !important; }
.left-out { margin-top:30px; padding:16px 0 0 22px; position:relative; color:var(--mute); max-width:44em; }
.left-out::before { content:''; position:absolute; left:0; top:20px; bottom:4px; width:4px; border-radius:2px; background:var(--seal); }
.left-out a { font-weight:600; }
.spread { display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); margin-top:22px; border-top:1px solid var(--rule); }
.spread > div { padding:16px 20px 0 0; }
.spread > div + div { padding-left:20px; border-left:1px solid var(--rule); }
.spread b { display:block; font-family:'Funnel Display', sans-serif; font-weight:650; font-size:20px; letter-spacing:-0.02em; }
.spread span { color:var(--mute); font-size:14.5px; }
.pack { background:var(--ink); color:var(--paper); }
.pack .h2 { color:var(--paper); }
.pack .sub { color:#C9D6D0; }
.pack-lines { list-style:none; margin:34px 0 0; padding:0; border-top:1.5px solid rgb(242 243 238 / .5); }
.pack-lines li { display:grid; grid-template-columns:minmax(0,.9fr) minmax(0,1.7fr) auto; gap:6px 28px; padding:20px 0; border-bottom:1px solid rgb(242 243 238 / .16); align-items:baseline; }
.pack-lines b { font-family:'Funnel Display', sans-serif; font-weight:650; font-size:22px; letter-spacing:-0.02em; }
.pack-lines span { color:#C9D6D0; }
.pack-lines em { font-style:normal; font-family:'Funnel Display', sans-serif; font-weight:650; font-size:18px; color:#E59A8C; white-space:nowrap; }
.pack .go { margin-top:30px; }
.pack .go span { color:#C9D6D0; }
.pack a:not(.btn) { color:var(--paper); }
.path { list-style:none; margin:30px 0 0; padding:0; display:grid; grid-template-columns:repeat(3, minmax(0,1fr)); position:relative; }
.path::before { content:''; position:absolute; left:6px; right:0; top:6px; height:1.5px; background:var(--ink); }
.path li { padding:28px 24px 0 0; position:relative; }
.path li::before { content:''; position:absolute; left:0; top:0; width:13px; height:13px; border-radius:50%; background:var(--paper); box-shadow:inset 0 0 0 1.8px var(--ink); }
.path li:first-child::before { background:var(--seal); box-shadow:none; }
.path li:last-child::before { background:var(--green); box-shadow:none; }
.path h3 { font-size:clamp(26px, 2.6vw, 34px); letter-spacing:-0.03em; margin-bottom:8px; }
.path p { color:var(--mute); max-width:26ch; }
@media (max-width: 720px) {
  .who { display:grid; width:100%; }
  .spread { grid-template-columns:minmax(0,1fr); }
  .spread > div + div { padding-left:0; border-left:0; border-top:1px solid var(--rule); margin-top:14px; }
  .pack-lines li { grid-template-columns:minmax(0,1fr); }
  .path { grid-template-columns:minmax(0,1fr); }
  .path::before { left:6px; right:auto; top:6px; bottom:0; width:1.5px; height:auto; }
  .path li { padding:0 0 26px 30px; }
}
.qs-head { padding:72px 0 8px; font-size:clamp(30px, 4vw, 52px) !important; line-height:1; letter-spacing:-0.035em; }
.feat-dots { display:none; }
@media (max-width: 720px) {
  .feats .cols { display:flex; gap:14px; overflow-x:auto; scroll-snap-type:x mandatory; scrollbar-width:none; margin:0 -20px; padding:10px 20px 4px; scroll-padding-inline:20px; }
  .feats .cols::-webkit-scrollbar { display:none; }
  .feats .cols > div { flex:0 0 80%; scroll-snap-align:start; }
  .feat-dots { display:flex; gap:2px; margin-top:12px; }
  .feat-dots button { all:unset; cursor:pointer; width:26px; height:26px; display:grid; place-items:center; }
  .feat-dots button::before { content:''; width:8px; height:8px; border-radius:50%; box-shadow:inset 0 0 0 1.6px var(--hair); }
  .feat-dots button.on::before { background:var(--seal); box-shadow:none; }
  .feat-dots button:focus-visible { outline:2px solid var(--green); outline-offset:-2px; border-radius:50%; }
}
.q > summary { padding:22px 0; --tg:26px; }
.q > summary h2 { font-size:clamp(20px, 2vw, 24px); letter-spacing:-0.015em; line-height:1.25; font-weight:600; }
.q .in { padding:0 0 26px; }
@media (prefers-reduced-motion: reduce) { .who::before { transition:none; } }
</style>
</head>'''
    faq = [
        ('How is this different from taal for studios?', 'It\'s the same app, without the parts a studio needs and you don\'t: classes, memberships, a team rota and door entry. There\'s less to set up, and it costs about half.'),
        ('Can my clients come across?', 'Yes. We bring your clients over, with any sessions or treatments they have left, and email them a link to set a password.'),
        ('What do I pay after setup?', 'Nothing to us. Hosting and email run in accounts in your own name, and what they cost depends on how many clients, bookings and emails you have. For one person they\'re often within their free plans, and sometimes about £5 to £20 a month. Your web address is about £1 a month. We\'ll tell you what to expect before you sign.'),
        ('Do I need my own app?', 'No. Clients can book on the web and add it to their home screen, and it works like an app. Your own app puts your name in the App Store and Google Play. Apple charges about £79 a year for that.'),
        ('Who owns it?', 'You do. Everything runs in accounts in your name, your licence is permanent once setup is paid, and if we ever can\'t look after it you get the full source code.'),
    ]
    qs = ''.join(f'<details class="fold q"><summary><h2>{e(q)}</h2></summary><div class="in"><div class="prose"><p>{e(a)}</p></div></div></details>' for q, a in faq)
    out = head(title, desc).replace('</head>', style, 1) + nav() + f'''

<header class="head"><div class="wrap">
  <div>
    <div class="who" role="radiogroup" aria-label="I work as a">{sw()}</div>
    <h1><span>Your own booking platform.</span><span class="tone">Just for you.</span></h1>
    {per(lambda v: f'<p class="lede">{e(v["lede"])} Pay once from {g(P["base"])}.</p>')}
    <div class="go"><a class="btn btn-seal solo-demo" href="{SOLO['trainer']['demo']}">Try your free demo</a><span>Ready in about a minute, with just your email</span></div>
  </div>
  <div class="art phone-wrap">
    {per(solo_phone)}
  </div>
</div></header>

<section class="band" id="features"><div class="wrap">
  <h2 class="h2">Everything one person needs.</h2>
  <p class="sub">And nothing you'd have to set up and never use.</p>
  {per(lambda v: '<div class="feats">' + cols(v['feats']).replace('<div class="cols">', f'<div class="cols" data-swipe="dots-{v["short"]}" tabindex="0" role="region" aria-label="What you get as a {e(v["short"])}">', 1) + f'<div class="feat-dots" id="dots-{v["short"]}" aria-label="Choose a feature">' + ''.join(f'<button type="button" aria-label="{e(h)}"></button>' for h, _ in v['feats']) + '</div></div>')}
  <p class="left-out">No classes, memberships, team rota or door entry, so there's less to learn and less to pay. Running a studio? <a href="index.html">See taal for studios</a>.</p>
</div></section>

<section class="band" id="pricing"><div class="wrap">
  <h2 class="h2">Pay once. Then it's yours.</h2>
  <div class="figs">
    <div><b>{g(P['base'])}</b><span>Once, for your booking platform</span></div>
    <div><b>{g(P['base'] + P['apps'])}</b><span>With your own app on the App Store and Google Play</span></div>
    <div><b>£0</b><span>A month to us, ever</span></div>
  </div>
  <div class="spread">
    <div><b>Over 12 months</b><span>{g(P['s12'][0])} then {g(P['s12'][1])} a month. With your own app, {g(both12[0])} then {g(both12[1])} a month.</span></div>
    <div><b>Over 24 months</b><span>{g(P['s24'][0])} then {g(P['s24'][1])} a month. With your own app, {g(both24[0])} then {g(both24[1])} a month.</span></div>
    <div><b>After year one</b><span>The care plan is optional: {g(P['care'][0])} a month, or {g(P['care'][1])} with your own app, for updates and help.</span></div>
  </div>
  <p class="note" style="margin-top:18px">Prices include VAT. Setup, moving your clients across and 12 months of updates and support are included. Hosting and email are paid to those companies in your name, and depend on your size: often free for one person. We'll tell you what to expect before you sign.</p>
</div></section>

<section class="band pack" id="brand"><div class="wrap">
  <h2 class="h2">Your brand, done properly.</h2>
  <p class="sub">Starting out, or ready to look the part? Add any of these to your app, or have them on their own.</p>
  <ul class="pack-lines">{''.join(f'<li><b>{e(a)}</b><span>{e(b)}</span><em>{e(c)}</em></li>' for a, b, c in BRAND_PACK)}</ul>
  <div class="go"><a class="btn btn-seal mail" href="mailto:hello@taal.solutions?subject=Brand%20and%20website">Ask about your brand</a><span>We'll quote once we know what you need</span></div>
</div></section>

<section class="band" id="how"><div class="wrap">
  <h2 class="h2">How it works</h2>
  <ol class="path">
    <li><h3>See it</h3><p>Build your demo in about a minute and try it as your client and as you.</p></li>
    <li><h3>We set it up</h3><p>Your sessions or treatments, prices, hours and clients, in accounts in your name.</p></li>
    <li><h3>Go live</h3><p>Share your link. If you chose your own app, it follows in the stores.</p></li>
  </ol>
</div></section>

<div class="folds" id="questions"><div class="wrap">
<h2 class="h2 qs-head">Questions</h2>
{qs}
</div></div>

''' + coda('See it with your name on it.', 'A working version of your app, in your colours. Ready in about a minute.', SOLO['trainer']['demo'],
             '<a href="index.html">Running a studio? taal for studios</a>').replace('class="btn btn-seal"', 'class="btn btn-seal solo-demo"') + '''
<script>
(function () {
  // Trainer or therapist: the words, the phone and the demo all follow the switch, and it's remembered.
  const btns = [...document.querySelectorAll('.who [role=radio]')];
  const set = (k, save) => {
    btns.forEach(b => { const on = b.dataset.for === k; b.setAttribute('aria-checked', on); b.tabIndex = on ? 0 : -1; });
    document.querySelectorAll('div[data-for]').forEach(d => { d.hidden = d.dataset.for !== k; });
    document.querySelectorAll('a.solo-demo').forEach(a => { a.href = 'demo.html?type=' + k; });
    document.querySelectorAll('.float-go').forEach(a => { a.href = 'demo.html?type=' + k; });
    if (save) { try { localStorage.setItem('taalSolo', k); } catch (e) {} history.replaceState(null, '', '#' + k); }
  };
  btns.forEach((b, i) => {
    b.addEventListener('click', () => set(b.dataset.for, true));
    b.addEventListener('keydown', e => {
      const d = /Right|Down/.test(e.key) ? 1 : /Left|Up/.test(e.key) ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      const n = btns[(i + d + btns.length) % btns.length]; n.click(); n.focus();
    });
  });
  let k = location.hash.slice(1);
  if (!['trainer', 'therapist'].includes(k)) { try { k = localStorage.getItem('taalSolo'); } catch (e) { k = null; } }
  if (['trainer', 'therapist'].includes(k)) set(k, false);
})();
</script>
''' + '\n' + footer('solo.html', SOLO['trainer']['demo']) + '\n</body>\n</html>\n'
    (PUB / 'solo.html').write_text(out)


def stamp(file):
    """Puts the shared nav and footer into a hand-written inner page."""
    p = PUB / file; s = p.read_text()
    s = re.sub(r'<!--nav-->.*?<!--/nav-->', lambda m: '<!--nav-->' + nav(file) + '<!--/nav-->', s, flags=re.S)
    s = re.sub(r'<!--foot-->.*?<!--/foot-->', lambda m: '<!--foot-->' + footer(file, pill=file not in ('privacy.html', 'compare.html')) + '<!--/foot-->', s, flags=re.S)
    p.write_text(s)


if __name__ == '__main__':
    for row in KINDS:
        studio_page(*row)
    solo_page()
    leaving_page()
    for old, new in REDIRECTS.items():
        (PUB / old).write_text(f'<!DOCTYPE html>\n<html lang="en-GB"><head><meta charset="utf-8"><title>taal</title><meta name="robots" content="noindex"><link rel="canonical" href="{new}"><meta http-equiv="refresh" content="0; url={new}"></head><body><a href="{new}">Continue</a></body></html>\n')
    for f in ('compare.html', 'privacy.html'):
        if (PUB / f).exists():
            stamp(f)
    print('built', ', '.join(r[0] for r in KINDS))
    # Search: clean links, canonical addresses, structured data, sitemap and llms.txt.
    import guides, seo
    guides.main()
    seo.main()
