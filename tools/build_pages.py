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

# ======================= PLUMBER WEBSITE DESIGN =======================
web_faq=[
 ('How fast can my new website be live?','Your website can be live in 7–10 days. We build it on staging first, and it only goes live once you have approved it.'),
 ('What pages does a plumber website include?','Every page has click-to-call and a quote form. You get service pages for the work you do (blocked drains, hot water, burst pipes, gas fitting), suburb pages for the areas you serve, and a reviews section.'),
 ('Do I own my website?','Yes. Your domain, your website, your content — all in your name. If you ever leave, everything goes with you.'),
 ("I'm not technical. What do you need from me?","Your logo (if you have one), photos of your work, your service list and service area, and one 30-minute call. We handle the rest and explain everything in plain language."),
 ('Do you only work with plumbers?','Plumbers are our focus, and we also build the same system for air conditioning and heating companies — many plumbing companies run both licences, and one website can carry both sets of service pages.'),
 ('What does the free audit include?','A check of your website speed and mobile experience, your Google Business Profile, your visibility for your main services and suburbs, and a short video with fixes ranked by impact. Delivered within 2 business days.'),
 AUS_FAQ,
]
web_body=page_hero('Plumber Website Design','Plumber Website Design · Australia',
 'Plumber website design in Australia, <span class="o">built to bring calls.</span>',
 'Fast, mobile-first WordPress websites for plumbing businesses across Australia — click-to-call on every page, service and suburb pages, quote forms and reviews. Live in 7–10 days.',
 CTA_BTNS+'<a class="btn btn--ghost btn--lg magnetic" href="#included">See what’s included</a>',
 'assets/img/services/plumber-website-design-australia.jpg','Mobile-first plumber website design for an Australian plumbing business, shown on desktop and phone','📞 Click-to-call on every page',1400,933)+f'''
    <section class="section prose-sec light">
      <div class="container prose-grid">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> The problem</p>
          <h2 class="h2 split">Visits are nice. <span class="o">Calls pay the bills.</span></h2>
        </div>
        <div class="prose reveal-up">
          <p>Plenty of plumbing websites get visits while the phone stays quiet. Usually the problem isn’t your work. It’s that Google can’t see you properly, and your website doesn’t make calling easy.</p>
          <p>A plumber website should do one job: turn a “plumber near me” search into a booked job. That means a site that loads fast on a phone, shows the exact service the customer needs, proves you work in their suburb, and puts a call button under their thumb on every page.</p>
          <p>That is what we build for plumbing businesses across Australia — on WordPress, so it is easy to update and fully yours.</p>
        </div>
      </div>
    </section>

    <section class="section features light" id="included">
      <div class="container">
        <div class="section__head">
          <p class="eyebrow reveal-up"><span class="dot"></span> What’s included</p>
          <h2 class="h2 split">Everything a plumber website <span class="o">needs to bring calls.</span></h2>
        </div>
        <div class="feat-grid">
{feat(I['phone'],'Click-to-call on every page','Customers on a phone can call you in one tap, from any page they land on.','feat--flame')}
{feat(I['form'],'A quote form on every page','For jobs that can wait, a short form sends the details straight to you.')}
{feat(I['pages'],'Service pages','Blocked drains, hot water, burst pipes, gas fitting — each service gets its own page.')}
{feat(I['pin'],'Suburb pages','Pages for the suburbs you serve, so you show up when locals search.','feat--navy')}
{feat(I['star'],'A reviews section','Your Google reviews on your site, so new customers see why others chose you.')}
{feat(I['bolt'],'Fast, mobile-first WordPress','Built for phones first, where customers search when something is leaking.')}
{feat(I['eye'],'Built on staging, approved by you','You see the finished site and approve it before it goes live.')}
{feat(I['key'],'You own everything','Your domain, website and content are all in your name. No lock-in.')}
        </div>
      </div>
    </section>

    <section class="section searchband dark">
      <div class="container searchband__inner">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> Service + suburb pages</p>
          <h2 class="h2 split">Pages that match <span class="o">how customers search.</span></h2>
          <p class="searchband__text reveal-up">People don’t search for “plumber website”. They search for the job and the place: “blocked drain plumber” or “hot water repairs” plus their suburb. Separate service and suburb pages give Google a clear page to show for each of those searches.</p>
        </div>
        <div class="chips reveal-up" aria-label="Example service pages">
          <span>Blocked drains</span><span>Hot water</span><span>Burst pipes</span><span>Gas fitting</span><span>Your suburbs</span><span class="chips__alt">Air conditioning &amp; heating (if you hold both licences)</span>
        </div>
      </div>
    </section>

    <section class="section process light">
      <div class="container process__wrap">
        <div class="process__aside">
          <p class="eyebrow reveal-up"><span class="dot"></span> How it works</p>
          <h2 class="h2 split">From free audit <span class="o">to live in 7–10 days.</span></h2>
          <a href="../contact/" class="btn btn--flame magnetic reveal-up">Start with the free audit <span class="btn__arrow">→</span></a>
        </div>
{steps([
 ('Free audit','We check your website and Google profile and send a short video with the fixes that would bring more calls, ranked by impact. Delivered within 2 business days. No obligation.'),
 ('One 30-minute call','You send your logo (if you have one), photos of your work, your service list and service area. We handle the rest, in plain language.'),
 ('Build on staging','We build or rebuild your site on staging. You approve it before it goes live.'),
 ('Live in 7–10 days','Your new website goes live with click-to-call, quote forms, service pages and suburb pages. Add Local SEO to bring more people to it.'),
])}
      </div>
    </section>

{PKG}
    <section class="section faq light">
      <div class="container faq__wrap">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> FAQ</p>
          <h2 class="h2 split">Plumber website <span class="o">questions.</span></h2>
        </div>
        <div class="faq__list">
{faq_html(web_faq)}
        </div>
      </div>
    </section>

{related('local-seo-for-plumbers/','Calls, not vanity rankings','Local SEO for Plumbers','A great website needs people to find it. Local SEO puts you in front of “plumber near me” and suburb searches on Google Maps across your service area.','assets/img/services/local-seo-for-plumbers-australia.jpg','Plumber showing in Google Maps local search results in Australia')}
{cta('Ready for a website that <span class="o">brings calls?</span>','Get your free audit — delivered within 2 business days.')}'''

web_schema=[
 {"@type":"Service","@id":f"{DOMAIN}/plumber-website-design/#service","name":"Plumber Website Design","serviceType":"Website design for plumbers",
  "description":"Fast, mobile-first WordPress websites for Australian plumbing businesses with click-to-call on every page, quote forms, service and suburb pages and a reviews section. Live in 7–10 days.",
  "provider":{"@id":f"{DOMAIN}/#business"},"areaServed":{"@type":"Country","name":"Australia"},"audience":{"@type":"BusinessAudience","name":"Plumbing businesses in Australia"},
  "url":f"{DOMAIN}/plumber-website-design/"},
 crumbs_schema('Plumber Website Design','plumber-website-design/'),
 faq_schema(web_faq)]

# ======================= LOCAL SEO =======================
seo_faq=[
 ('How fast will I see results from local SEO?','Google Maps improvements usually show in 4–8 weeks; suburb rankings build over 3–6 months. We report calls monthly so you can see progress.'),
 ('Do you lock me into a contract?',"No. Growth is month-to-month with no lock-in — we earn the renewal with calls. (Partner’s 6-month minimum exists only because your website build is included in the monthly price.)"),
 ('What do you report on each month?','Calls and quote forms, in numbers you can check — not vanity rankings.'),
 ('What is included in local SEO for plumbers?','Google Business Profile setup and optimisation, service and suburb pages, a simple system to collect more Google reviews, and a monthly calls report.'),
 ('Do you only work with plumbers?','Plumbers are our focus, and we also work with air conditioning and heating companies — many plumbing companies run both licences. The focus means we know how your customers search and what makes them call.'),
 ('What does the free audit include?','A check of your website speed and mobile experience, your Google Business Profile, your visibility for your main services and suburbs, and a short video with fixes ranked by impact. Delivered within 2 business days.'),
 AUS_FAQ,
]
seo_body=page_hero('Local SEO for Plumbers','Local SEO for Plumbers · Australia',
 'Local SEO for plumbers in Australia, <span class="o">measured in calls.</span>',
 'Google Business Profile optimisation, service and suburb pages, a reviews system and a monthly calls report — so more customers find you on Google Maps, and fewer jobs depend on shared hipages leads.',
 CTA_BTNS+'<a class="btn btn--ghost btn--lg magnetic" href="#included">See what’s included</a>',
 'assets/img/services/local-seo-for-plumbers-australia.jpg','Plumber showing in Google Maps &quot;plumber near me&quot; local search results in Australia','📍 Calls, not vanity rankings',1400,933)+f'''
    <section class="stats dark" aria-label="Local search in numbers">
      <div class="container stats__grid">
        <div class="stat"><div class="stat__num"><span data-count="22">0</span>k–<span data-count="49">0</span>k</div><p>“plumber near me” searches a month in Australia <small>(tool estimates vary)</small></p></div>
        <div class="stat"><div class="stat__num"><span data-count="4">0</span>–<span data-count="8">0</span><small> wks</small></div><p>When Google Maps improvements usually start to show</p></div>
        <div class="stat"><div class="stat__num"><span data-count="3">0</span>–<span data-count="6">0</span><small> mths</small></div><p>For suburb rankings to build</p></div>
        <div class="stat"><div class="stat__num">No<small> lock-in</small></div><p>Growth is month-to-month</p></div>
      </div>
    </section>

    <section class="section prose-sec light">
      <div class="container prose-grid">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> Why local SEO</p>
          <h2 class="h2 split">Stop sharing leads. <span class="o">Get the call first.</span></h2>
        </div>
        <div class="prose reveal-up">
          <p>When you pay for leads on hipages, the same job often goes to three other plumbers too. Meanwhile, customers searching “plumber near me” on Google are ready to call someone right now — and the businesses at the top of Google Maps get those calls.</p>
          <p>If a competitor with worse reviews shows above you on Google Maps, it usually isn’t because they do better work. It’s because Google understands their business better: a complete Google Business Profile, pages for each service and suburb, and a steady flow of reviews.</p>
          <p>Local SEO fixes that, for plumbing businesses across Australia. The goal isn’t a ranking screenshot. It’s more calls and quote forms, reported every month in numbers you can check.</p>
        </div>
      </div>
    </section>

    <section class="section features light" id="included">
      <div class="container">
        <div class="section__head">
          <p class="eyebrow reveal-up"><span class="dot"></span> What’s included</p>
          <h2 class="h2 split">Local SEO built <span class="o">for plumbing businesses.</span></h2>
        </div>
        <div class="feat-grid feat-grid--3">
{feat(I['store'],'Google Business Profile setup and optimisation','Your profile set up properly and kept complete, so Google Maps shows the right services, areas and hours.','feat--navy')}
{feat(I['pages'],'Service pages','A page for each job you want more of — blocked drains, hot water, burst pipes, gas fitting.')}
{feat(I['pin'],'Suburb pages','Pages for the suburbs you serve, so you appear in local searches across your service area.')}
{feat(I['star'],'A simple reviews system','An easy way to ask happy customers for a Google review, so your reviews keep growing.','feat--flame')}
{feat(I['chart'],'Monthly calls report','Calls and quote forms each month, in numbers you can check — not vanity rankings.')}
{feat(I['chat'],'Plain-language updates','No jargon. You run jobs; we explain what we did and what it brought in.')}
        </div>
      </div>
    </section>

    <section class="section timeline light">
      <div class="container">
        <div class="section__head">
          <p class="eyebrow reveal-up"><span class="dot"></span> What to expect</p>
          <h2 class="h2 split">Honest timelines, <span class="o">not overnight promises.</span></h2>
        </div>
        <div class="tl">
          <div class="tl__item reveal-card"><span class="tl__when">Within 2 business days</span><h3>Free audit</h3><p>A short video of your website and Google presence, with fixes ranked by impact.</p></div>
          <div class="tl__item reveal-card"><span class="tl__when">7–10 days</span><h3>Website live</h3><p>If you need a new site, it goes live with service and suburb pages built in.</p></div>
          <div class="tl__item tl__item--hl reveal-card"><span class="tl__when">4–8 weeks</span><h3>Google Maps</h3><p>Google Maps improvements usually start to show.</p></div>
          <div class="tl__item reveal-card"><span class="tl__when">3–6 months</span><h3>Suburb rankings</h3><p>Rankings for your services and suburbs build over time.</p></div>
        </div>
      </div>
    </section>

{PKG}
    <section class="section faq light">
      <div class="container faq__wrap">
        <div>
          <p class="eyebrow reveal-up"><span class="dot"></span> FAQ</p>
          <h2 class="h2 split">Local SEO <span class="o">questions.</span></h2>
        </div>
        <div class="faq__list">
{faq_html(seo_faq)}
        </div>
      </div>
    </section>

{related('plumber-website-design/','Live in 7–10 days','Plumber Website Design','Local SEO brings people to your site; your website turns them into calls. Fast, mobile-first WordPress with click-to-call on every page.','assets/img/services/plumber-website-design-australia.jpg','Plumber website design for an Australian plumbing business')}
{cta('Ready for more calls from Google — <span class="o">and fewer shared hipages leads?</span>','Get your free audit.')}'''

seo_schema=[
 {"@type":"Service","@id":f"{DOMAIN}/local-seo-for-plumbers/#service","name":"Local SEO for Plumbers","serviceType":"Local search engine optimisation for plumbers",
  "description":"Google Business Profile optimisation, service and suburb pages, a reviews system and monthly calls reporting for plumbing businesses in Australia.",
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
