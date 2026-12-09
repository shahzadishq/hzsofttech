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

## Images to add

Drop these files in and they appear automatically (until then a labelled placeholder shows):

| File | Where | Suggested photo |
|---|---|---|
| `assets/img/services/website.jpg` | Plumber Website Design card | A plumber on a job (landscape, ~1400px wide) |
| `assets/img/services/local-seo.jpg` | Local SEO card (top banner) | Someone searching on a phone / a van in a suburb street |
| `assets/img/services/care-plan.jpg` | Care Plan card (shown as a duotone behind the orange) | Tools laid out / a laptop |
| `assets/img/rao.jpg` | About section | Rao's real photo, portrait 4:5 |

Use your own photos or free-licence stock (e.g. Unsplash, Pexels). Keep each under ~300 KB (JPG, 80% quality).

## Testimonials

The case-studies section has three **Sample testimonial** cards (clearly tagged). Replace them in `index.html` with real client quotes (with the client's OK) before launch and remove the tags.
