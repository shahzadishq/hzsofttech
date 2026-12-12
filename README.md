# HZ Soft Tech — Website

Homepage for **HZ Soft Tech**: websites and local SEO for Australian plumbers.

Static site, no build step: HTML, CSS and vanilla JS, with GSAP + ScrollTrigger and Lenis included locally in `assets/vendor/`.

## Structure

```
index.html            Homepage (copy from hzsofttech-home-about-contact-final.md)
assets/css/style.css  Styles. Brand colours are at the top (navy #1D2651, flame #FB4C2F)
assets/js/main.js     Animations and interactions. WhatsApp number goes in the CONFIG block
assets/img/           Logo (light and dark background versions), favicon
assets/vendor/        gsap, ScrollTrigger, lenis
```

## Before going live

- [ ] Add your WhatsApp number in `assets/js/main.js` → `WHATSAPP_NUMBER` (digits only, e.g. `923001234567`)
- [ ] Packages section uses the **no-price fallback** copy. Swap in the priced block once Decision 1 is approved
- [ ] Inner pages (`/plumber-website-design/`, `/local-seo-for-plumbers/`, `/portfolio/`, `/about/`, `/contact/`) are linked but not built yet
- [ ] Logo is built from a 200px PNG. Drop in an SVG or high-res logo to keep it sharp on retina screens

## Preview locally

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

## Deploy (GitHub Pages)

Settings → Pages → Source: *Deploy from a branch* → `main` / root.

## Images

| File | Used in | Source |
|---|---|---|
| `assets/img/services/plumber-website-design-australia.jpg` | Plumber Website Design card | Supplied by HZ Soft Tech |
| `assets/img/services/local-seo-for-plumbers-australia.jpg` | Local SEO card banner | Supplied by HZ Soft Tech |
| `assets/img/services/website-care-plan-plumbers-australia.jpg` | Care Plan card banner | Supplied by HZ Soft Tech |
| `assets/img/plumber-google-maps-search-australia.jpg` | Final CTA background (under a navy overlay) | Supplied by HZ Soft Tech |
| `assets/img/about-workspace.jpg` | About photo, until Rao's real photo is added | Unsplash, unsplash.com/photos/JO_S6ewBqAk |

All images are re-encoded JPEGs with metadata removed. Alt text mentions Australia for local SEO.

**Rao's photo:** add `assets/img/rao.jpg` (portrait 4:5). It replaces the workspace photo automatically. Don't use a stock photo of a person here: visitors would take it as Rao.

To swap a photo, replace the file with the same name. Keep each under ~250 KB.

## Testimonials

The case-studies section has three **Sample testimonial** cards (clearly tagged). Replace them in `index.html` with real client quotes (with the client's OK) before launch and remove the tags.
