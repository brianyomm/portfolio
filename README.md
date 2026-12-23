# Brian Yom - Portfolio

A multi-disciplinary designer's portfolio showcasing unforgettable digital experiences that blend creativity with functionality.

## About

Over the past decade, I've embarked on a mission to craft work that solves problems and ignites emotions. This journey has been marked by collaboration, continuous learning, and partnerships with global brands. Through thousands of pixels and a relentless pursuit of transcendent design, I strive to transform ideas into unforgettable digital experiences.

## Featured Work

### Floward
**Tags:** Founder, Branding, UI/UX, Full stack, AI
Founding an AI studio for local service businesses: brand, marketing site, the Floward Desk app and an outreach engine.

### Best Home Fashion
**Tags:** E-commerce, Shopify, UI/UX, Ops tooling
Shopify storefront, the EZ Daze single-product store, and a Telegram warehouse bot.

### Window Designs by Powers
**Tags:** Web design, UI/UX, Front end, SEO
Website for a family-owned drapery showroom in Northvale, NJ.

### Buildsheet
**Tags:** Product, 3D/WebGL, Front end, Data
A sourced, shareable car build visualizer.

### PPC Decision Engine
**Tags:** Data product, Dashboard, Automation
A daily, human-approved decision engine for an Amazon seller (client anonymized, demo data only).

### Ping Station
**Tags:** UI/UX, Branding, Interior Design
A comprehensive design project covering digital experience and physical space.

### Bogeys
**Tags:** UI/UX, Creative Direction, Digital Painting
Creative direction and digital artistry combined with user experience design.

### Patron Arts
**Tags:** UI/UX, Project Management
Full-scale platform design and project leadership for the arts community.

### Next Retail
**Tags:** UI/UX, Branding, Front End
Complete digital retail experience from brand identity to implementation.

### Imperfect
**Tags:** Fashion, Branding, Graphic Design
A clothing brand by a recovering perfectionist.

### SoJo Spa Club
**Tags:** Web design, WordPress, Azure
Two websites for a 140,000 sq ft Korean spa.

### Orobos
**Tags:** Fashion, Branding, Tech packs
A performance outerwear brand built around the ouroboros.

### Passion Projects
**Tags:** 3D, Graphic Design
Personal explorations in 3D modeling, graphic design, and visual storytelling.

## Editing the newer case studies

`work-floward.html`, `work-bhf.html`, `work-powers.html`, `work-buildsheet.html`, `work-ppc-engine.html`,
`work-imperfect.html`, `work-sojo.html` and `work-orobos.html` are generated. Edit the content in `tools/build_case_studies.py`, then run:

```
python3 tools/build_case_studies.py
```

They reuse the head, navbar and footer of `work-nextretail.html`, add `css/case-study.css`,
and use images from `images/cs/` (WebP, 800w + 1600w).

## Technology Stack

Plain static files with no framework and no third-party requests.

- `css/site.css`: site styles. `css/case-study.css`: the newer case studies.
- `js/site.js`: scroll reveals, marquees, looping videos, lightbox. No dependencies.
- `js/mosaic.js`: the hover-to-grow poster mosaic on the passion page.
- `js/hero.js`: the 3D heroes (three.js), built from `src/hero.js`. Scene data and posters are in `heroes/`.
- `fonts/`: self-hosted WOFF2. `videos/`: AV1 with an H.264 fallback.

After editing `src/hero.js` or `tools/build_case_studies.py`:

```
npm install
npm run build
```

## Design Philosophy

Rooted in New Utilitarian design with a systematic approach to design. Built on reason and principle, mixing modern artistry with hints of personal touch.

## Color Palette

Primary: `#f85303` (Orange)

## Typography

- **Serif:** OT Brut
- **San-Serif:** Technotype 34
- **Accent:** Libre Barcode 39

## Contact

**Email:** b@brianyom.com

## Social Links

- [LinkedIn](https://www.linkedin.com/in/brianyom/)
- [Instagram](https://www.instagram.com/yom.labs/)
- [Pinterest](https://pin.it/6MR4JYabd)

## License

© 2026 Brian Yom. All rights reserved.
