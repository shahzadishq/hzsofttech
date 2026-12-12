#!/usr/bin/env python3
"""Builds the inner pages (about/, plumber-website-design/, local-seo-for-plumbers/).
Header, footer and WhatsApp button are copied from index.html, so edit those there, then run:
    python3 tools/build_pages.py
"""
import re, json, html, os  # noqa
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx=open(f'{ROOT}/index.html').read()
DOMAIN='https://hzsofttech.com'

def rel(fragment):
    """Rewrite root-relative links for a page one folder deep."""
    f=fragment
    f=re.sub(r'(href|src)="(?!https?:|mailto:|#|\.\./)([^"]*)"', lambda m: f'{m.group(1)}="../{m.group(2)}"', f)
    f=f.replace('href=".././"','href="../"')
    return f

header=idx[idx.index('  <header class="nav" id="top">'):idx.index('</header>')+len('</header>')]
footer=idx[idx.index('  <footer class="footer">'):idx.index('</footer>')+len('</footer>')]
wa=idx[idx.index('  <a href="#" class="wa-float'):idx.index('</a>',idx.index('  <a href="#" class="wa-float'))+4]

def nav_for(active):
    h=rel(header)
    for path in ('about/','plumber-website-design/','local-seo-for-plumbers/'):
        if path==active:
            h=h.replace(f'href="../{path}"', f'href="../{path}" aria-current="page"',1)
    return h

def faq_html(items):
    out=[]
    for q,a in items:
        out.append(f'''          <details class="qa reveal-up">
            <summary>{q}<span class="qa__icon"></span></summary>
            <div class="qa__body"><p>{a}</p></div>
          </details>''')
    return '\n'.join(out)

def faq_schema(items):
    strip=lambda t: re.sub('<[^>]+>','',t).replace('&amp;','&').replace('&nbsp;',' ')
    return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":strip(q),"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in items]}

def crumbs_schema(name, path):
    return {"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Home","item":f"{DOMAIN}/"},
        {"@type":"ListItem","position":2,"name":name,"item":f"{DOMAIN}/{path}"}]}

BUSINESS={"@type":"ProfessionalService","@id":f"{DOMAIN}/#business","name":"HZ Soft Tech","url":f"{DOMAIN}/",
          "email":"info@hzsofttech.com","areaServed":{"@type":"Country","name":"Australia"}}

def page(path, title, desc, og_img, og_alt, schema_graph, body, active):
    graph=json.dumps({"@context":"https://schema.org","@graph":[BUSINESS]+schema_graph}, indent=2, ensure_ascii=False)
    return f'''<!DOCTYPE html>
<html lang="en-AU" data-root="../">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <link rel="canonical" href="{DOMAIN}/{path}" />
  <link rel="alternate" hreflang="en-AU" href="{DOMAIN}/{path}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="geo.region" content="AU" />
  <meta name="theme-color" content="#070A1C" />
  <link rel="icon" type="image/png" href="../assets/img/favicon.png" />
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="en_AU" />
  <meta property="og:site_name" content="HZ Soft Tech" />
  <meta property="og:url" content="{DOMAIN}/{path}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:image" content="{DOMAIN}/{og_img}" />
  <meta property="og:image:alt" content="{og_alt}" />
  <meta name="twitter:card" content="summary_large_image" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,700;12..96,800&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../assets/vendor/lenis.css" />
  <link rel="stylesheet" href="../assets/css/style.css" />
  <script>document.documentElement.classList.add('js');</script>
  <script type="application/ld+json">
{graph}
  </script>
</head>
<body class="inner">
  <a class="skip" href="#main">Skip to content</a>
  <div class="cursor-glow" aria-hidden="true"></div>
  <div class="cursor" aria-hidden="true"><span class="cursor__dot"></span><span class="cursor__ring"><em>View</em></span></div>
  <div class="scroll-progress" aria-hidden="true"><span></span></div>

{nav_for(active)}

  <main id="main">
{body}
  </main>

{rel(footer)}

{rel(wa)}

  <script src="../assets/vendor/gsap.min.js" defer></script>
  <script src="../assets/vendor/ScrollTrigger.min.js" defer></script>
  <script src="../assets/vendor/lenis.min.js" defer></script>
  <script src="../assets/js/config.js" defer></script>
  <script src="../assets/js/main.js" defer></script>
</body>
</html>
'''

def page_hero(crumb, eyebrow, h1, sub, ctas, img, alt, chip, w, h):
    return f'''    <section class="page-hero dark">
      <div class="hero__grid" aria-hidden="true"></div>
      <div class="hero__orb hero__orb--a" aria-hidden="true"></div>
      <div class="container page-hero__inner">
        <div class="page-hero__copy">
          <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a><span aria-hidden="true">/</span><span aria-current="page">{crumb}</span></nav>
          <p class="eyebrow"><span class="dot"></span> {eyebrow}</p>
          <h1 class="page-hero__title split">{h1}</h1>
          <p class="page-hero__sub">{sub}</p>
          <div class="v-ctas">{ctas}</div>
        </div>
        <figure class="page-hero__media">
          {img_tag(img, alt, w, h, eager=True)}
          <figcaption class="page-hero__chip">{chip}</figcaption>
        </figure>
      </div>
    </section>
'''

def img_tag(src, alt, w, h, eager=False, extra=''):
    load='fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="../{src}" alt="{alt}" width="{w}" height="{h}" {load} decoding="async"{extra} />'

CTA_BTNS='<a class="btn btn--flame btn--lg magnetic" href="../contact/">Get a free audit <span class="btn__arrow">→</span></a>'

def feat(icon, title, text, cls=''):
    return f'''          <article class="feat {cls} reveal-card">
            <span class="feat__ico" aria-hidden="true">{icon}</span>
            <h3>{title}</h3>
            <p>{text}</p>
          </article>'''

I={
 'phone':'<svg viewBox="0 0 24 24" width="24" height="24"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.2c1.1.4 2.3.6 3.6.6a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.3.2 2.5.6 3.6a1 1 0 0 1-.3 1Z"/></svg>',
 'form':'<svg viewBox="0 0 24 24" width="24" height="24"><rect x="4" y="3" width="16" height="18" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 8h8M8 12h8M8 16h5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
 'pages':'<svg viewBox="0 0 24 24" width="24" height="24"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4 2.5-2.5Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
 'pin':'<svg viewBox="0 0 24 24" width="24" height="24"><path d="M12 21s-7-6.7-7-12a7 7 0 0 1 14 0c0 5.3-7 12-7 12Z" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="9" r="2.6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
 'star':'<svg viewBox="0 0 24 24" width="24" height="24"><path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
 'bolt':'<svg viewBox="0 0 24 24" width="24" height="24"><path d="M13 2 4 14h7l-1 8 9-12h-7Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
 'eye':'<svg viewBox="0 0 24 24" width="24" height="24"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
 'key':'<svg viewBox="0 0 24 24" width="24" height="24"><circle cx="8" cy="15" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M11 12l8-8M16 7l2 2M14 9l2 2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
 'store':'<svg viewBox="0 0 24 24" width="24" height="24"><path d="M4 9h16l-1.5-5h-13ZM5 9v11h14V9M9 20v-6h6v6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
 'chart':'<svg viewBox="0 0 24 24" width="24" height="24"><path d="M4 19V5M4 19h16M8 15l4-4 3 3 5-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 'chat':'<svg viewBox="0 0 24 24" width="24" height="24"><path d="M4 5h16v11H9l-5 4Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
}

def steps(items):
    lis='\n'.join(f'''          <li class="step">
            <span class="step__num">{i+1}</span>
            <h3>{t}</h3>
            <p>{d}</p>
          </li>''' for i,(t,d) in enumerate(items))
    return f'''        <ol class="steps">
          <span class="steps__line" aria-hidden="true"><span></span></span>
{lis}
        </ol>'''

PKG='''    <section class="section packages light">
      <div class="container">
        <div class="pkg dark">
          <div class="pkg__glow" aria-hidden="true"></div>
          <p class="eyebrow"><span class="dot"></span> Pricing</p>
          <h2 class="h2">One fixed price. <span class="o">No surprises.</span></h2>
          <p class="pkg__text">Every plumbing business is different, so we quote one fixed price after your free audit — no surprises. Founder pricing is available for our first three clients.</p>
          <ul class="pkg__ticks">
            <li>You own your domain, website and content</li>
            <li>Growth is month-to-month, no lock-in</li>
            <li>Prices quoted in AUD</li>
          </ul>
          <a href="../contact/" class="btn btn--flame btn--lg magnetic">Get my fixed quote <span class="btn__arrow">→</span></a>
        </div>
      </div>
    </section>
'''

def cta(title_html, line):
    return f'''    <section class="cta sheet-dark">
      <div class="cta__bg"><img src="../assets/img/plumber-google-maps-search-australia.jpg" alt="Hand on a tablet showing Google Maps local search, how Australian customers find a nearby plumber" width="1500" height="1001" loading="lazy" /></div>
      <div class="cta__rings" aria-hidden="true"><span></span><span></span><span></span></div>
      <div class="container cta__inner">
        <h2 class="cta__title split">{title_html}</h2>
        <p class="reveal-up">{line}</p>
        <div class="hero__ctas reveal-up">
          <a href="../contact/" class="btn btn--flame btn--lg magnetic">Get my free audit <span class="btn__arrow">→</span></a>
          <a href="#" class="btn btn--ghost btn--lg magnetic" data-whatsapp>WhatsApp us</a>
        </div>
      </div>
    </section>
'''

def related(href, tag, title, text, img, alt):
    return f'''    <section class="section related light">
      <div class="container">
        <p class="eyebrow reveal-up"><span class="dot"></span> Works best together</p>
        <a class="related__card reveal-card" href="../{href}" data-cursor="View">
          <div class="related__media">{img_tag(img, alt, 1400, 933)}</div>
          <div class="related__copy">
            <span class="svc__tag">{tag}</span>
            <h2 class="related__title">{title}</h2>
            <p>{text}</p>
            <span class="svc__link">Learn more <span>→</span></span>
          </div>
        </a>
      </div>
    </section>
'''

AUS_FAQ=('Do you work with plumbers outside Australia?','No. We work only with plumbing businesses in Australia, and we keep Australian (Perth) business hours so your audit video, calls and reports land in your workday.')

# ======================= shared bits for service pages =======================
def pkg(text, ticks):
    lis=''.join(f'<li>{t}</li>' for t in ticks)
    return f'''    <section class="section packages light" id="pricing">
      <div class="container">
        <div class="pkg dark">
          <div class="pkg__glow" aria-hidden="true"></div>
          <p class="eyebrow"><span class="dot"></span> Pricing</p>
          <h2 class="h2">One fixed price. <span class="o">No surprises.</span></h2>
          <p class="pkg__text">{text}</p>
          <ul class="pkg__ticks">{lis}</ul>
          <a href="../contact/" class="btn btn--flame btn--lg magnetic">Get my fixed quote <span class="btn__arrow">→</span></a>
        </div>
      </div>
    </section>
'''

def faq_section(title_html, items):
    return f'''    <section class="section faq light" id="faq">
      <div class="container faq__wrap">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> FAQ</p>
          <h2 class="h2 split">{title_html}</h2>
        </div>
        <div class="faq__list">
{faq_html(items)}
        </div>
      </div>
    </section>
'''

def process(title_html, items, after=''):
    return f'''    <section class="section process light" id="how-it-works">
      <div class="container process__wrap">
        <div class="process__aside">
          <p class="eyebrow reveal-up"><span class="dot"></span> How it works</p>
          <h2 class="h2 split">{title_html}</h2>
          {after}
          <a href="../contact/" class="btn btn--flame magnetic reveal-up">Start with the free audit <span class="btn__arrow">→</span></a>
        </div>
{steps(items)}
      </div>
    </section>
'''

def intro_sec(eyebrow, title_html, paras):
    ps=''.join(f'\n          <p>{p}</p>' for p in paras)
    return f'''    <section class="section prose-sec light">
      <div class="container prose-grid">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> {eyebrow}</p>
          <h2 class="h2 split">{title_html}</h2>
        </div>
        <div class="prose reveal-up">{ps}
        </div>
      </div>
    </section>
'''

HERO_BTNS=CTA_BTNS+'<a class="btn btn--ghost btn--lg magnetic" href="#" data-whatsapp>WhatsApp us</a>'
PRICING_FALLBACK_WEB='Every plumbing business is different, so we quote one fixed price after your free audit — no surprises. Founder pricing is available for our first three clients.'
PRICING_FALLBACK_SEO='Local SEO is priced after your free audit, based on your suburbs and competition — one fixed monthly quote, no surprises. Founder pricing is available for our first three clients.'

# ======================= PLUMBER WEBSITE DESIGN =======================
web_faq=[
 ('How much does a plumber website cost in Australia?', PRICING_FALLBACK_WEB),
 ('I already have a website. Can you rebuild it?','Yes — most of our work is rebuilds. We keep your domain and any content worth keeping, and fix the speed, mobile experience and call paths.'),
 ('Do I need to write the content?','No. One 30-minute call gives us your services, suburbs and pricing approach; we write everything and you approve it.'),
 ('What if I want to leave later?','The site, domain and content are yours. We hand over everything, no hostage situations.'),
 ('Can the website also rank on Google Maps?','The website is half the system. Our Local SEO service handles your Google Business Profile, reviews and suburb rankings — see <a href="../local-seo-for-plumbers/">Local SEO for Plumbers</a>.'),
 AUS_FAQ,
]
web_body=page_hero('Plumber Website Design','Websites for Australian plumbers',
 'Plumber Website Design <span class="o">in Australia</span>',
 'A plumbing website built to make the phone ring.',
 HERO_BTNS,
 'assets/img/services/plumber-website-design-australia.jpg','Mobile-first plumber website design for an Australian plumbing business, shown on desktop and phone','📞 Live in 7–10 days',1400,933)+'\n'+intro_sec('Built for the 9pm burst pipe','The customer doesn’t read. <span class="o">They scan.</span>',[
 'When a pipe bursts at 9pm, your customer doesn’t read websites — they scan one. They look for a phone number they can tap, reviews they can trust, and proof you service their suburb.',
 'We build WordPress websites for Australian plumbers around exactly that moment: fast on mobile, clear on services, and impossible to miss the call button.'])+f'''
    <section class="section features light" id="included">
      <div class="container">
        <div class="section__head">
          <p class="eyebrow reveal-up"><span class="dot"></span> What’s included</p>
          <h2 class="h2 split">Everything your website needs <span class="o">to make the phone ring.</span></h2>
        </div>
        <div class="feat-grid">
{feat(I['phone'],'Mobile-first design','Most “plumber near me” searches happen on a phone, often in a hurry. Every page loads fast and puts click-to-call within thumb reach.','feat--flame')}
{feat(I['pages'],'Service pages that sell','Blocked drains, hot water systems, burst pipes, gas fitting, leak detection: one page per service with pricing guidance, your process, and FAQs.')}
{feat(I['pin'],'Suburb pages','Pages for the suburbs you actually serve, with local content Google can rank: housing types, common faults, response areas.')}
{feat(I['form'],'Quote form that reaches you instantly','Every enquiry lands in your inbox (and WhatsApp if you want it), with the customer’s suburb and job type included.','feat--navy')}
{feat(I['star'],'Reviews section','Your best Google reviews displayed with names and suburbs, where they build trust at the decision moment.')}
{feat(I['eye'],'Trust details done properly','Your licence numbers (in WA, your PL/GF numbers), insurance note, service areas and upfront-pricing message on every page.')}
{feat(I['bolt'],'Basic on-page SEO','Titles, headings, image optimisation, internal links and LocalBusiness schema, so the site starts life ready to rank.')}
{feat(I['key'],'You own everything','Domain, website and content in your name. No lock-in, ever.')}
        </div>
      </div>
    </section>

    <section class="section searchband dark" id="pages">
      <div class="container searchband__inner">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> Site structure</p>
          <h2 class="h2 split">What pages should a <span class="o">plumbing website have?</span></h2>
          <p class="searchband__text reveal-up">Home, one page per money service (blocked drains, hot water, burst pipes, gas, leak detection), suburb pages for your real service area, reviews, about with your licence details, and a contact page with tap-to-call. We build this structure for you — you approve it on staging before anything goes live.</p>
        </div>
        <ol class="sitemap reveal-up" aria-label="Recommended plumbing website pages">
          <li><b>Home</b><span>Click-to-call and quote form</span></li>
          <li><b>Service pages</b><span>Blocked drains · Hot water · Burst pipes · Gas · Leak detection</span></li>
          <li><b>Suburb pages</b><span>Your real service area</span></li>
          <li><b>Reviews</b><span>Names and suburbs</span></li>
          <li><b>About</b><span>Your licence details</span></li>
          <li><b>Contact</b><span>Tap-to-call</span></li>
        </ol>
      </div>
    </section>

{process('From free audit <span class="o">to live in 7–10 days.</span>',[
 ('Free audit first','We check your current site (or your Google profile if you don’t have one) and show you exactly what we’d fix, including a quick check of who AI answers name in your suburb. No obligation.'),
 ('Design on staging','You see the real site privately and approve it before anything goes live.'),
 ('Content with you, not for you','Your services, suburbs, photos and licence details, written in plain Australian English.'),
 ('Live in 7–10 days','From content approval. We test every page on mobile: call buttons, forms, speed.'),
], after='<p class="process__note reveal-up"><b>Timeline:</b> most plumber websites go live in 7–10 days from content approval. Bigger sites (many suburbs/services) take a little longer — we’ll tell you the date before we start, not after.</p>')}
{pkg(PRICING_FALLBACK_WEB,['You own your domain, website and content','Live in 7–10 days from content approval','Prices quoted in AUD'])}
{faq_section('Plumber website <span class="o">questions.</span>', web_faq)}
{related('local-seo-for-plumbers/','Be found first in your suburbs','Local SEO for Plumbers','The website is half the system. Local SEO handles your Google Business Profile, reviews and suburb rankings, so Google Maps sends people to a site built to turn them into calls.','assets/img/services/local-seo-for-plumbers-australia.jpg','Plumber showing in Google Maps local search results in Australia')}
{cta('Not sure your current website is <span class="o">costing you calls?</span>','Get a free audit — we’ll show you, on video, the three fixes that matter most.')}'''

web_schema=[
 {"@type":"Service","@id":f"{DOMAIN}/plumber-website-design/#service","name":"Plumber Website Design","serviceType":"Website design for plumbers",
  "description":"Fast, mobile-first WordPress websites for Australian plumbers with click-to-call on every page, service and suburb pages, quote forms and reviews. Live in 7–10 days from content approval.",
  "provider":{"@id":f"{DOMAIN}/#business"},"areaServed":{"@type":"Country","name":"Australia"},"audience":{"@type":"BusinessAudience","name":"Plumbing businesses in Australia"},
  "url":f"{DOMAIN}/plumber-website-design/"},
 crumbs_schema('Plumber Website Design','plumber-website-design/'),
 faq_schema(web_faq)]

# ======================= LOCAL SEO =======================
seo_faq=[
 ('How much does SEO for plumbers cost in Australia?', PRICING_FALLBACK_SEO),
 ('I get work from hipages. Why do I need this?','Keep hipages if it works — but every hipages lead is shared with competitors and paid for every time. Your Google presence is an asset you own: the calls keep coming without a per-lead fee.'),
 ('How fast will I rank?','Google Maps improvements usually show in 4–8 weeks. Suburb pages build over 3–6 months. We report calls monthly so you can watch it happen.'),
 ('Do you guarantee #1 rankings?','No honest SEO can guarantee a specific rank — Google decides. What we guarantee is the work and the reporting: Growth is month-to-month with no lock-in, so if the calls report doesn’t convince you, you can leave. (Partner’s 6-month minimum exists only because your website build is included in the monthly price.)'),
 ('I don’t have a website yet.','Then start with our <a href="../plumber-website-design/">plumber website design</a> service — Local SEO works best when Maps sends people to a site built to convert them into calls.'),
 AUS_FAQ,
]
seo_body=page_hero('Local SEO for Plumbers','Google Maps &amp; SEO for Australian plumbers',
 'Local SEO for Plumbers <span class="o">in Australia</span>',
 'Be the plumber Google shows first in your suburbs.',
 HERO_BTNS,
 'assets/img/services/local-seo-for-plumbers-australia.jpg','Plumber showing in Google Maps &quot;plumber near me&quot; local search results in Australia','📍 Calls, not vanity rankings',1400,933)+f'''
    <section class="stats dark" aria-label="Local search in numbers">
      <div class="container stats__grid">
        <div class="stat"><div class="stat__num"><span data-count="22">0</span>k–<span data-count="49">0</span>k</div><p>“plumber near me” searches a month in Australia <small>(estimates vary by tool)</small></p></div>
        <div class="stat"><div class="stat__num"><span data-count="3">0</span><small> spots</small></div><p>in the Google Maps pack, which take most of those calls</p></div>
        <div class="stat"><div class="stat__num"><span data-count="4">0</span>–<span data-count="8">0</span><small> wks</small></div><p>When Google Maps improvements usually start to show</p></div>
        <div class="stat"><div class="stat__num">No<small> lock-in</small></div><p>Growth is month-to-month</p></div>
      </div>
    </section>

{intro_sec('Why local SEO','Get into the top three. <span class="o">Stop sharing leads.</span>',[
 '“Plumber near me” is searched roughly 22,000–49,000 times a month in Australia (estimates vary by tool: ~47,500, SE Ranking, Oct 2026; 49,500, Google Keyword Planner, Jul 2026).',
 'The three businesses in the Google Maps pack take most of those calls — everyone else shares what’s left, or pays hipages $30–$80 per shared lead.',
 'Local SEO is how you become one of those three: the right Google profile, pages for every service and suburb, and a review profile that makes choosing you easy.'])}
    <section class="section features light" id="included">
      <div class="container">
        <div class="section__head">
          <p class="eyebrow reveal-up"><span class="dot"></span> What’s included</p>
          <h2 class="h2 split">Local SEO built <span class="o">for plumbing businesses.</span></h2>
        </div>
        <div class="feat-grid feat-grid--3">
{feat(I['store'],'Google Business Profile optimisation','Correct primary category, every service listed, real service areas, fresh photos, posts and Q&amp;A. This profile is your shopfront on Maps; we make it complete and active.','feat--navy')}
{feat(I['pin'],'Service + suburb pages','“[service] [suburb]” pages (blocked drains Joondalup, hot water Baldivis) with genuine local content, added month by month where search demand is highest.')}
{feat(I['star'],'Reviews system','A simple same-day SMS + QR-card process so happy customers actually leave Google reviews, plus replies to every review within 48 hours.','feat--flame')}
{feat(I['form'],'Consistent listings (citations)','Your name, phone and website identical across Google, Apple Maps, Yellow Pages, True Local, Word of Mouth and hipages, so Google trusts your business details everywhere.')}
{feat(I['pages'],'Local authority building','Supplier installer pages, community sponsorships and local mentions that strengthen your prominence suburb by suburb.')}
{feat(I['chart'],'Monthly calls report','One page, plain English: calls from your Google profile, calls from your website, quote forms, review growth, and what we did. Numbers you can check against your own phone.')}
        </div>
      </div>
    </section>

    <section class="section monthly light" id="every-month">
      <div class="container monthly__inner">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> Growth plan</p>
          <h2 class="h2 split">What you get <span class="o">every month.</span></h2>
          <p class="monthly__note reveal-up">AI-answers check: who ChatGPT and Google AI name in your suburbs — check plus content fixes, no ranking promises.</p>
        </div>
        <ul class="monthly__list">
          <li class="reveal-card">New or improved suburb/service pages by demand</li>
          <li class="reveal-card">Review-system follow-up and replies</li>
          <li class="reveal-card">Google profile posts and photo updates</li>
          <li class="reveal-card">Listing checks</li>
          <li class="reveal-card">An AI-answers check for your suburbs</li>
          <li class="reveal-card">Your one-page calls report</li>
        </ul>
      </div>
    </section>

    <section class="section searchband dark" id="perth">
      <div class="container searchband__inner">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> Perth</p>
          <h2 class="h2 split">Serving Perth plumbers <span class="o">(remote-first, Perth hours).</span></h2>
          <p class="searchband__text reveal-up">We work remotely and keep Perth business hours, so your audit video, calls and reports land in your workday — not overnight. For Perth clients we build suburb pages around real corridors and display WA plumbing and gas licence numbers the way WA customers expect. No fake Perth office — just plumber-only depth, in your timezone.</p>
        </div>
        <div class="corridors reveal-up">
          <div class="corridor"><span class="corridor__dir">North</span><div class="chips"><span>Joondalup</span><span>Clarkson</span><span>Yanchep</span></div></div>
          <div class="corridor"><span class="corridor__dir">South</span><div class="chips"><span>Baldivis</span><span>Rockingham</span><span>Mandurah</span></div></div>
        </div>
      </div>
    </section>

{process('From audit <span class="o">to more calls.</span>',[
 ('Free audit','We check your Maps visibility for your main services and suburbs and record a short video of the gaps. No obligation.'),
 ('Month 1: foundations','Profile fixed, listings cleaned, review system live, first suburb pages published.'),
 ('Months 2–4: growth','More suburb pages by demand, steady reviews, local links. Maps movement typically starts showing in 4–8 weeks; suburb rankings build over 3–6 months.'),
 ('Every month: proof','The calls report. If the phone isn’t ringing more, you’ll see it in the same numbers we do.'),
])}
{pkg(PRICING_FALLBACK_SEO,['Growth is month-to-month, no lock-in','One fixed monthly quote','Prices quoted in AUD'])}
{faq_section('Local SEO <span class="o">questions.</span>', seo_faq)}
{related('plumber-website-design/','Live in 7–10 days','Plumber Website Design','Local SEO works best when Maps sends people to a site built to convert them into calls. Fast, mobile-first WordPress with click-to-call on every page.','assets/img/services/plumber-website-design-australia.jpg','Plumber website design for an Australian plumbing business')}
{cta('Want to see where you stand <span class="o">on Google Maps right now?</span>','Get a free audit video — three findings, three fixes, no pressure.')}'''

seo_schema=[
 {"@type":"Service","@id":f"{DOMAIN}/local-seo-for-plumbers/#service","name":"Local SEO for Plumbers","serviceType":"Local SEO for plumbers",
  "description":"Google Business Profile optimisation, service and suburb pages, review systems, consistent listings and monthly calls reporting for plumbing businesses in Australia.",
  "provider":{"@id":f"{DOMAIN}/#business"},"areaServed":{"@type":"Country","name":"Australia"},"audience":{"@type":"BusinessAudience","name":"Plumbing businesses in Australia"},
  "url":f"{DOMAIN}/local-seo-for-plumbers/"},
 crumbs_schema('Local SEO for Plumbers','local-seo-for-plumbers/'),
 faq_schema(seo_faq)]


# ======================= ABOUT =======================
why_tbl=idx[idx.index('        <div class="why__table"'):idx.index('        <div class="why__cta')]
values=idx[idx.index('        <div class="values">'):idx.index('      </div>\n    </section>\n\n    <!-- WHY CHOOSE US')]
tz=idx[idx.index('            <div class="tz reveal-up">'):idx.index('            <div class="v-ctas reveal-up">',idx.index('            <div class="tz reveal-up">'))]
tz=re.sub(r'\s*<p class="tz__text">.*?</p>','',tz,flags=re.S)
about_body=f'''    <section class="page-hero dark">
      <div class="hero__grid" aria-hidden="true"></div>
      <div class="hero__orb hero__orb--a" aria-hidden="true"></div>
      <div class="container page-hero__inner">
        <div class="page-hero__copy">
          <nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a><span aria-hidden="true">/</span><span aria-current="page">About</span></nav>
          <p class="eyebrow"><span class="dot"></span> About HZ Soft Tech</p>
          <h1 class="page-hero__title split">A WordPress developer <span class="o">who speaks “local business.”</span></h1>
          <p class="page-hero__sub">HZ Soft Tech helps plumbing businesses in Australia turn Google searches into booked jobs — with fast WordPress websites and local SEO, reported in calls.</p>
          <div class="v-ctas"><a class="btn btn--flame btn--lg magnetic" href="../contact/">Get a free audit <span class="btn__arrow">→</span></a><a class="btn btn--ghost btn--lg magnetic" href="../portfolio/">See our work →</a></div>
        </div>
        <figure class="page-hero__media page-hero__media--portrait">
          <img src="../assets/img/rao.jpg" alt="Rao, founder of HZ Soft Tech, web designer for Australian plumbers" width="720" height="900" fetchpriority="high" decoding="async" onerror="this.onerror=null;this.alt='HZ Soft Tech workspace where websites for Australian plumbers are built';this.src='../assets/img/about-workspace.jpg'" />
          <figcaption class="page-hero__chip">Rao · Founder, HZ Soft Tech</figcaption>
        </figure>
      </div>
    </section>

    <section class="section prose-sec light">
      <div class="container prose-grid">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> Our story</p>
          <h2 class="h2 split">Plumber-only depth, <span class="o">in your timezone.</span></h2>
        </div>
        <div>
          <div class="prose reveal-up">
            <p>I’m Rao, founder of HZ Soft Tech. I build WordPress websites and completed SEO training with iSkills, where I specialised in local SEO — the kind that puts a plumber in front of customers searching “plumber near me” right now.</p>
            <p>I focus on plumbers because the maths is clear: one extra hot water replacement or a few blocked-drain jobs a month pays for everything we do. My job is to make sure that when someone in your suburb needs a plumber, your business is the one they find — and the easiest one to call.</p>
            <p>We’re based in Pakistan and work Australian business hours (Perth time), so your audit video, calls and reports land in your workday — not overnight. Remote-first, plain-language, no lock-in: you own your domain, website and content, and every month you get a report showing calls in numbers you can check. No fake Australian office — just plumber-only depth, in your timezone.</p>
            <p><strong>We work only with plumbing businesses in Australia</strong> (and the air conditioning and heating companies many of them also run).</p>
          </div>
{tz}        </div>
      </div>
    </section>

    <section class="section about-values light">
      <div class="container">
        <div class="section__head">
          <p class="eyebrow reveal-up"><span class="dot"></span> What we stand for</p>
          <h2 class="h2 split">Four promises <span class="o">we keep.</span></h2>
        </div>
{values.replace('margin-top','margin-top')}      </div>
    </section>

    <section class="section why dark">
      <div class="container">
        <div class="why__head">
          <div>
            <p class="eyebrow reveal-up"><span class="dot"></span> Why choose us</p>
            <h2 class="h2 split">How we work, <span class="o">side by side.</span></h2>
          </div>
          <p class="why__intro reveal-up">How we work, compared with what many agencies offer.</p>
        </div>
{rel(why_tbl)}      </div>
    </section>

    <section class="section related light">
      <div class="container">
        <div class="section__head">
          <p class="eyebrow reveal-up"><span class="dot"></span> What we do</p>
          <h2 class="h2 split">Two services, <span class="o">one goal: more calls.</span></h2>
        </div>
        <div class="related__pair">
          <a class="related__card related__card--sm reveal-card" href="../plumber-website-design/" data-cursor="View">
            <div class="related__media">{img_tag('assets/img/services/plumber-website-design-australia.jpg','Plumber website design for an Australian plumbing business',1400,933)}</div>
            <div class="related__copy"><span class="svc__tag">Live in 7–10 days</span><h3 class="related__title">Plumber Website Design</h3><p>Fast, mobile-first WordPress with click-to-call on every page.</p><span class="svc__link">Learn more <span>→</span></span></div>
          </a>
          <a class="related__card related__card--sm reveal-card" href="../local-seo-for-plumbers/" data-cursor="View">
            <div class="related__media">{img_tag('assets/img/services/local-seo-for-plumbers-australia.jpg','Plumber showing in Google Maps local search results in Australia',1400,933)}</div>
            <div class="related__copy"><span class="svc__tag">Calls, not vanity rankings</span><h3 class="related__title">Local SEO for Plumbers</h3><p>Google Maps visibility, suburb pages, reviews and a monthly calls report.</p><span class="svc__link">Learn more <span>→</span></span></div>
          </a>
        </div>
      </div>
    </section>

{cta('Let’s get your phone <span class="o">ringing.</span>','Get your free audit — delivered within 2 business days.')}'''
about_schema=[
 {"@type":"AboutPage","@id":f"{DOMAIN}/about/#page","url":f"{DOMAIN}/about/","name":"About HZ Soft Tech","inLanguage":"en-AU","about":{"@id":f"{DOMAIN}/#business"}},
 {"@type":"Person","@id":f"{DOMAIN}/about/#rao","name":"Rao","jobTitle":"Founder","worksFor":{"@id":f"{DOMAIN}/#business"},"knowsAbout":["WordPress","Local SEO","Website design for plumbers"]},
 crumbs_schema('About','about/')]

pages=[
 ('plumber-website-design/','Plumber Website Design Australia | Websites for Plumbers | HZ Soft Tech',
  'Plumber website design in Australia: fast, mobile-first WordPress websites with click-to-call on every page, service and suburb pages, quote forms and reviews. Live in 7–10 days.',
  'assets/img/services/plumber-website-design-australia.jpg','Plumber website design for an Australian plumbing business',web_schema,web_body),
 ('local-seo-for-plumbers/','SEO for Plumbers in Australia | Local SEO &amp; Google Maps | HZ Soft Tech',
  'SEO for plumbers in Australia: Google Business Profile optimisation, service and suburb pages, review systems and monthly calls reporting. More calls, fewer shared hipages leads.',
  'assets/img/services/local-seo-for-plumbers-australia.jpg','Plumber in Google Maps local search results in Australia',seo_schema,seo_body),
 ('about/','About HZ Soft Tech — WordPress &amp; Local SEO for Plumbers | HZ Soft Tech',
  'HZ Soft Tech is led by Rao, a WordPress developer with iSkills SEO training, helping Australian plumbers turn Google searches into booked jobs.',
  'assets/img/about-workspace.jpg','HZ Soft Tech workspace where websites for Australian plumbers are built',about_schema,about_body),
]
for path,title,desc,og,ogalt,sch,body in pages:
    os.makedirs(f'{ROOT}/{path}',exist_ok=True)
    # JSON-LD needs plain text titles
    for item in sch:
        pass
    open(f'{ROOT}/{path}index.html','w').write(page(path,title,desc,og,ogalt,sch,body,path))
    print('wrote',path)
