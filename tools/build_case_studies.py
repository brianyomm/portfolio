"""Generate the hand-written case-study pages (work-floward.html, etc.).

They reuse the <head>, navbar and footer from work-nextretail.html so they
match the rest of the site, and add css/case-study.css for the page body.

Run from the repo root:  python3 tools/build_case_studies.py
Edit the content in PAGES below, then re-run. Images live in images/cs/.
"""
import html
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://brianyom.com"
TEMPLATE = (ROOT / "work-nextretail.html").read_text()


def dims(path):
    with Image.open(ROOT / path) as im:
        return im.size


def fig(name, alt, cap="", tag="figure"):
    """Full-width figure from images/cs/<name>-800/-1600.webp."""
    w, h = dims(f"images/cs/{name}-1600.webp")
    img = (f'<img src="images/cs/{name}-1600.webp" srcset="images/cs/{name}-800.webp 800w, '
           f'images/cs/{name}-1600.webp 1600w" sizes="(max-width: 1128px) calc(100vw - 48px), 1080px" '
           f'width="{w}" height="{h}" loading="lazy" decoding="async" alt="{html.escape(alt)}"/>')
    if tag != "figure":
        return img
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return f'<figure class="cs-figure cs-wrap">{img}{c}</figure>'


def duo(a, b, cap=""):
    c = f'<p class="cs-cap">{cap}</p>' if cap else ""
    return (f'<figure class="cs-figure cs-wrap"><div class="cs-duo">{fig(*a, tag="img")}'
            f'{fig(*b, tag="img")}</div>{c}</figure>')


def phones(items, cap=""):
    imgs = ""
    for name, alt in items:
        w, h = dims(f"images/cs/{name}.webp")
        imgs += (f'<img src="images/cs/{name}.webp" width="{w}" height="{h}" loading="lazy" '
                 f'decoding="async" alt="{html.escape(alt)}"/>')
    c = f'<p class="cs-cap" style="text-align:center">{cap}</p>' if cap else ""
    return f'<figure class="cs-figure cs-wrap"><div class="cs-phones">{imgs}</div>{c}</figure>'


def single(src, alt, cap="", bg=None, maxw=None):
    w, h = dims(src)
    style = f' style="background:{bg};{f"max-width:{maxw}px;margin:0 auto;" if maxw else ""}"' if bg or maxw else ""
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return (f'<figure class="cs-figure cs-wrap"><img src="{src}" width="{w}" height="{h}" loading="lazy" '
            f'decoding="async" alt="{html.escape(alt)}"{style}/>{c}</figure>')


def block(num, title, body):
    n = f'<span class="cs-num">{num}</span>' if num else ""
    return f'<section class="cs-block cs-wrap">{n}<h2>{title}</h2>{body}</section>'


def palette(items, cap=""):
    sw = "".join(f'<div class="cs-swatch"><i style="background:{hexv}"></i><span>{name}<br/>{hexv}</span></div>'
                 for name, hexv in items)
    c = f'<p class="cs-cap" style="max-width:1080px;margin:0 auto">{cap}</p>' if cap else ""
    return f'<div class="cs-wrap" style="margin-bottom:88px"><div class="cs-palette">{sw}</div>{c}</div>'


def flow(steps, cap=""):
    cells = "".join(f'<div class="{"cs-human" if human else ""}"><b>{t}</b>{d}</div>' for t, d, human in steps)
    c = f'<p class="cs-cap" style="max-width:1080px;margin:0 auto">{cap}</p>' if cap else ""
    return f'<div class="cs-wrap" style="margin-bottom:88px"><div class="cs-flow">{cells}</div>{c}</div>'


def stats(items):
    s = "".join(f'<div class="cs-stat"><b>{n}</b><span>{d}</span></div>' for n, d in items)
    return f'<div class="cs-wrap"><div class="cs-stats">{s}</div></div>'


def note(text):
    return f'<p class="cs-note cs-wrap">{text}</p>'


def p(*paras):
    return "".join(f"<p>{x}</p>" for x in paras)


def ul(*items):
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


# --------------------------------------------------------------------------- content
PAGES = []

PAGES.append(dict(
    file="work-floward.html", title="FLOWARD", barcode="floward",
    meta_title="Floward — Case Study · Brian Yom",
    desc="Founding Floward, an AI studio for local service businesses: brand, marketing site, the Floward Desk AI receptionist app, and a human-approved outreach engine.",
    og="images/cs/og-floward.jpg",
    kicker="Founder · design + build", years="2025 → NOW",
    lede="I started Floward, a small AI studio for local service businesses. We sell AI receptionists, websites and automation. I design and build all of it: the brand, the marketing site, the product, and the system we use to find clients.",
    tags=["FOUNDER", "BRANDING", "UIUX", "FULL STACK", "AI"],
    facts=[("Role", "Founder, designer &amp; developer"), ("Timeline", "Mar 2025 – present"),
           ("Stack", "HTML/CSS, Next.js, Supabase, Vercel, Vapi, Claude"), ("Status", "Live at floward.ai")],
    cover=("floward-home", "Floward homepage hero"),
    body=lambda: "".join([
        block("01", "The idea", p(
            "Small contractors (HVAC, plumbing, roofing, electrical) lose jobs to calls they can't pick up, and they rarely ask happy customers for a Google review. They don't need an AI strategy. They need the phone answered and the job written down.",
            "Floward turns that into products a one-person shop can set up and run from their phone.")),
        block("02", "Brand + marketing site", p(
            "The site is hand-written HTML and CSS on Cloudflare Pages, so it's fast, with one small Vite island for the \"Liquid Glass\" components. The identity pairs a mint-on-deep-green palette with Satoshi and Trafika Sans, and a halftone texture that reads like a screen glowing.",
            "Beyond the homepage there are service pages, NY/NJ/CT area pages, industry pages for HVAC and plumbing, a landing page for people who arrive from outreach emails, an on-site AI chat (\"Flora\"), and an <code>llms.txt</code> so AI search engines can read it.")),
        duo(("floward-receptionist", "Floward AI receptionist page"), ("floward-pros", "Floward landing page for contractors"),
            "AI receptionist service page and the landing page for visitors coming from outreach."),
        palette([("Mint", "#27eaa6"), ("Deep green", "#004d43"), ("Teal black", "#183132"), ("Pale mint", "#ebfff5"), ("Lime", "#d0ff71")]),
        phones([("floward-home-mob", "Floward homepage on a phone"), ("floward-pros-mob", "Floward contractor landing page on a phone")]),
        block("03", "Floward Desk: the product", p(
            "Floward Desk is a phone-first web app, co-built with a partner. An AI receptionist answers in the business's own name. Home shows \"call back\" cards, the Calls tab has recordings, colored tags and chat-style transcripts, and AI sorts every call so the owner sees what matters first.",
            "The design rule: <strong>Instagram's layout without its bright, bold colors.</strong> Color appears only when it means something. Red is only for emergencies and green only for done. Call tags use muted tints.",
            "We wrote the spec before the code: numbered, testable requirements and 30 architecture decision records. An automated call-test harness phones the receptionist with scripted callers, and its first full run passed 13 of 13. Review requests are specced next.")),
        flow([("Caller", "Rings the business's normal number.", False),
              ("AI receptionist", "Answers in the business's name and takes the details.", False),
              ("Sorted", "Tagged and prioritized: emergency, new job, spam.", False),
              ("Owner", "Gets a call-back card on their phone within a minute.", True)],
             "How a missed call becomes a job."),
        block("04", "The outreach engine", p(
            "To find clients I built our own pipeline. A nightly job with no AI in it finds local businesses and audits their websites. Each morning I run a Claude session that drafts a brand brief for each lead, a redesigned one-page prototype of their site, a proposal and an email.",
            "<strong>Nothing sends itself.</strong> A person approves every email, and a daily sending cap ramps up slowly. A private ops dashboard tracks the funnel, A/B copy tests and system health. The whole thing is built to cost $0 a month to run.")),
        flow([("Find", "Nightly job collects and audits local business sites.", False),
              ("Draft", "AI writes a brief, a prototype site, a proposal and an email.", False),
              ("Review", "A person reads and approves every message.", True),
              ("Send", "A capped morning send. Replies are tracked in the dashboard.", False)],
             "AI-assisted, human-approved outreach."),
        block("05", "Custom builds", p(
            "Floward also builds one-off tools. One example is a voice order desk for a beauty-supply distributor. A phone agent takes orders and matches product names said in Korean, English or a mix of both against a catalog of about 1,482 styles and 14,200 SKUs. It also reads photos of handwritten order sheets and orders pasted from chat apps.",
            "Every order lands in an inbox where a person approves it. Hard rules such as pricing and coupon checks live in the tool code, not just in the prompt.")),
        block("", "What I learned", ul(
            "Writing the spec first is what makes AI-assisted building reliable. The decision log saved us from re-arguing the same choices.",
            "Keep a human in the loop on anything that sends a message or touches money.",
            "Small business owners live on their phones, so design for the phone first.")),
    ]),
))

PAGES.append(dict(
    file="work-bhf.html", title="BEST HOME FASHION", barcode="bhf",
    meta_title="Best Home Fashion — Case Study · Brian Yom",
    desc="A new Shopify storefront for Best Home Fashion, a single-product store for its hammock brand EZ Daze, and a Telegram bot that logs warehouse stock moves by voice.",
    og="images/cs/og-bhf.jpg",
    kicker="Client work · via Floward", years="2026",
    lede="Storefronts and warehouse tools for a home-textiles brand: a new Shopify theme for Best Home Fashion, a single-product store for its hammock brand EZ Daze, and a Telegram bot that lets warehouse staff log stock moves by voice.",
    tags=["E-COMMERCE", "SHOPIFY", "UIUX", "BRANDING", "OPS TOOLING"],
    facts=[("Role", "Designer &amp; developer"), ("Timeline", "May – Nov 2026"),
           ("Stack", "Shopify OS 2.0, Liquid, vanilla JS · TypeScript, Vercel, Supabase"),
           ("Live", "besthomefashion.com · ez-daze.com")],
    cover=("bhf-cover", "EZ Daze collapsible hammock and Dozi the sloth mascot"),
    body=lambda: "".join([
        block("01", "Best Home Fashion storefront", p(
            "The brand sells blackout curtains, sheers, pillows and throws. It was on an aging theme that merchandisers couldn't edit without a developer. I rebuilt it as a Shopify OS 2.0 theme with 28 drag-and-drop sections. One product template now serves every category.",
            "The direction was \"Warm Editorial\": soft paper tones, Cormorant Garamond headings, Karla for text, and one sienna accent.")),
        palette([("Paper", "#F6F1E8"), ("Ink", "#2C2419"), ("Body", "#5C5142"), ("Meta", "#8A7A5F"), ("Card", "#EDE3CE"), ("Sienna", "#A0522D")],
                "Warm Editorial tokens"),
        block("", "Built for shoppers who measure first", ul(
            "A <strong>size finder</strong> on the homepage turns window measurements into a filtered collection link.",
            "A \"Fits my window\" chip on collection pages, plus a variant picker, benefit badges, accordions and a sticky add-to-cart on product pages.",
            "Quick-add, a cart drawer with upsells and a free-shipping meter, and \"Complete the look\" pairings.") + "<h3>Claims are audited, not assumed</h3>" + p(
            "A badge like \"hidden zipper\" ships only if it's true for every product it can appear on. Small scripts audit the catalog, and two badges stay off until the product data is fixed. Price notes stay blank rather than guess. CI runs Shopify's theme-check on every change.")),
        block("02", "EZ Daze: one product, one page", p(
            "EZ Daze is the brand's collapsible hammock. It's one product in 21 variants, and it needed a personality of its own. I gave it chunky Archivo 900 type, a blue-and-sun-yellow palette, and a sloth mascot, Dozi, whose job is to take it slow.",
            "The hero is scroll-driven: 240vh of scroll moves the headline, scales the product and brings in the callouts and the buy button. With reduced motion turned on it becomes a static block. Focus is trapped in dialogs, updates are announced to screen readers, tap targets are at least 44px, fonts are self-hosted, and the cart works without JavaScript.",
            "Behind the scenes, a Google Apps Script syncs stock from the warehouse sheet to Shopify every day.")),
        f'<figure class="cs-figure cs-wrap"><div class="cs-duo">'
        f'<img src="images/cs/ezdaze-birdeye-orange.webp" width="800" height="800" loading="lazy" decoding="async" alt="EZ Daze hammock from above, orange"/>'
        f'<img src="images/cs/ezdaze-birdeye-green.webp" width="800" height="800" loading="lazy" decoding="async" alt="EZ Daze hammock from above, green"/>'
        f'</div><figcaption>EZ Daze product photography.</figcaption></figure>',
        palette([("EZ Blue", "#114e98"), ("Sun", "#ffd75e"), ("Cream", "#fdf8ec"), ("Ink", "#22201a"), ("Sale", "#c22b33"), ("Tan", "#b0793c")]),
        block("03", "Warehouse Command", p(
            "Warehouse staff used to record stock moves by hand, then through an automation that kept breaking. I replaced it with a Telegram bot. Staff type a message or send a voice note (\"moved 12 of the grey 84s to B3\"), and the bot logs it.",
            "Whisper transcribes the voice. A parser and SKU matcher handle aliases, sound-alike corrections and fuzzy matches. Then the bot logs the move, asks to confirm, or asks the person to pick from a short list. Unconfirmed moves get reminders at 15 and 30 minutes before they're logged automatically. Everything lands in a daily spreadsheet in Google Drive, and the admin gets a daily summary.")),
        '<div class="cs-wrap" style="margin-bottom:24px"><div class="cs-chat" aria-label="Illustration of the Telegram bot conversation">'
        '<div class="me voice">🎤 Voice note · 0:04</div>'
        '<div class="bot">Heard: “moved twelve grey eighty-fours to B3”.<br/>Move <b>12 × CRT-GRY-84</b> → <b>B3</b>?<div class="btns"><span>✓ Confirm</span><span>Change</span></div></div>'
        '<div class="me">✓ Confirm</div>'
        '<div class="bot">Logged. Today’s sheet is updated.</div>'
        '</div><p class="cs-cap" style="text-align:center">Illustration with sample SKUs, not real data.</p></div>',
        block("", "Engineering details", ul(
            "Network calls retry once, and only reads retry on gateway errors, so a write is never applied twice.",
            "Scheduled jobs run at :37 past the hour to dodge Google Drive rate-limit spikes, and each one double-checks New York time.",
            "Moves are merged into the day's spreadsheet instead of regenerating it, so people's manual edits survive.",
            "New users need approval, there's a runbook, and every incident gets a written review. 67 automated tests at last count.")),
    ]),
))

PAGES.append(dict(
    file="work-powers.html", title="POWERS", barcode="powers",
    meta_title="Window Designs by Powers — Case Study · Brian Yom",
    desc="A new website for Window Designs by Powers, a family-owned drapery and window-treatment showroom in Northvale, NJ, since 1971.",
    og="images/cs/og-powers.jpg",
    kicker="Window Designs by Powers · via Floward", years="2026",
    lede="A new website for a family-owned drapery and window-treatment showroom in Northvale, NJ, in business since 1971. It's built around one goal: get homeowners to call or book a free shop-at-home visit.",
    tags=["WEB DESIGN", "UIUX", "FRONT END", "SEO"],
    facts=[("Role", "Designer &amp; developer"), ("Timeline", "Oct – Dec 2026"),
           ("Stack", "HTML/CSS/JS, Python build, WordPress theme export, Vercel"), ("Status", "Pre-launch")],
    cover=("powers-home", "Window Designs by Powers homepage"),
    body=lambda: "".join([
        block("01", "The brief", p(
            "Powers is run by the second generation of the family. Their old WordPress site didn't reflect the craft, and it buried the one action that matters. Homeowners across Bergen and Rockland counties should be able to see the work, trust the family, and call.",
            "So the phone number is in the header, the hero, every service page and the footer. The site also had to replace the old one without losing its search traffic.")),
        block("02", "Direction", p(
            "I explored four directions and merged the best of them into one: <strong>timeless and approachable.</strong> Soft light neutrals, no reds, greens or dark section backgrounds, nearly square buttons, fine rules, and no heavy shadows or rounded cards.",
            "For headings, I built a toggle into the review site so the owners could compare two typefaces on real pages: an italic Cormorant Garamond (\"Atelier\") and Libre Caslon Display (\"Heritage\"). They chose Heritage. Body text is Lora.")),
        palette([("Ivory", "#F4F2EE"), ("Greige", "#E6E2DA"), ("Card", "#FBFAF7"), ("Flax", "#B9A88E"), ("Mist", "#AAB5BD"), ("Charcoal", "#3B3A36"), ("Ink", "#26241F")]),
        phones([("powers-home-mob", "Powers homepage on a phone")]),
        block("03", "Structure", p(
            "13 pages: a one-page home (services, products, how it works, our work, about, reviews, contact), six service pages and a products section with five product pages. Services and products each get a mega-menu on desktop and a drawer on mobile.")),
        fig("powers-services", "Services section of the Powers homepage", "Services, with the free shop-at-home visit featured."),
        fig("powers-products", "Products grid on the Powers homepage", "Products: shades, shutters, blinds, drapery and motorization."),
        block("04", "Details", ul(
            "A rotating hero with a slow zoom and a 2px progress bar. No pause button, a deliberate choice since the motion is slow and ambient.",
            "A three-step process line that draws itself as you scroll.",
            "A lightbox for the work gallery and a review carousel, both usable with arrow keys and swipe.",
            "All motion respects <code>prefers-reduced-motion</code>.")),
        fig("powers-process", "How it works: three steps"),
        fig("powers-work", "Rooms we've finished gallery", "Gallery photography is still being finalized with the client."),
        block("05", "Launch plumbing", ul(
            "Every old URL, including the old sitemap addresses, gets a 301 redirect to its new page.",
            "Structured data marks the business as a local home-services company.",
            "The \"book a free visit\" form records a lead event for analytics and ads.",
            "One Python build produces both the static site and a WordPress theme, so the client can stay on their existing hosting.")),
    ]),
))

PAGES.append(dict(
    file="work-buildsheet.html", title="BUILDSHEET", barcode="buildsheet",
    meta_title="Buildsheet — Case Study · Brian Yom",
    desc="Buildsheet: a browser-based car build visualizer. Pick paint and aero, see the build in 3D, share it as a link, with every number tied to a source.",
    og="images/cs/og-buildsheet.jpg",
    kicker="Personal project", years="2026 → NOW",
    lede="A browser-based car build visualizer for enthusiasts. Pick a car, choose paint and aero, see the build in 3D and share it as a link. Every number is tied to a source.",
    tags=["PRODUCT DESIGN", "3D / WEBGL", "FRONT END", "DATA"],
    facts=[("Role", "Solo: product, design, build"), ("Timeline", "Oct 2026 – present"),
           ("Stack", "Next.js, React Three Fiber, three.js, Zustand, Zod, Supabase"), ("Status", "In development")],
    cover=("buildsheet-aero", "Buildsheet studio with aero parts enabled"),
    body=lambda: "".join([
        block("01", "Why", p(
            "Car people plan builds in forum threads, group chats and spreadsheets. Fitment knowledge is often gatekept, and power figures get repeated without anyone knowing where they came from.",
            "Buildsheet has a few non-negotiable rules: <strong>no source, no number.</strong> Gains from parts aren't simply added together. Crank and wheel horsepower are always shown separately. The first car is the R34 Skyline GT-R.")),
        stats([("13", "factory paint colors, each with its paint code, sources and a confidence level"),
               ("533", "parts from 42 brands in the catalog"),
               ("29", "dated product and engineering decisions in the log")]),
        block("02", "The studio", p(
            "It's a single screen: an orbit viewer next to a 340px panel. On phones it stacks, with the viewer taking 58% of the screen height. \"Must run well on phones\" is decision #10.",
            "The paint picker shows where each fact comes from. When sources disagree, it says so. If a finish isn't confirmed, it says \"not confirmed yet\" instead of guessing.")),
        fig("buildsheet-paint", "Buildsheet paint picker with sourced color data",
            "Paint data with sources and confidence levels."),
        block("03", "Parametric parts", p(
            "The front lip, side skirts, canards and GT wing are generated from sliders (how far each sticks out, how thick, the angle) in carbon, gloss black or body color, with ride height alongside. Stock wheels match the sourced spec. The whole build is encoded in the URL, so sharing needs no server or account.")),
        phones([("buildsheet-mob", "Buildsheet on a phone")]),
        block("04", "Built to scale", ul(
            "<strong>Car packs:</strong> each car is a folder of data, so adding one means adding data, not code.",
            "The parts catalog lives in the repo and is mirrored to Supabase.",
            "Every 3D asset's license is tracked, and the release check fails until each one is cleared.",
            "Tests run on desktop and phone sizes in CI, with screenshots for each run.")),
        note("These screens show the stand-in shape, which the app generates from the car's published dimensions. Licensed models will come later."),
        block("", "Next", p("A fitment calculator, a power estimator built on the sourced data, and a drive mode.")),
    ]),
))

PAGES.append(dict(
    file="work-ppc-engine.html", title="PPC DECISION ENGINE", barcode="ppc engine",
    meta_title="PPC Decision Engine — Case Study · Brian Yom",
    desc="A daily decision engine for an Amazon seller that joins ad performance, unit economics and inventory into a ranked list of what to do today.",
    og="images/cs/og-ppc.jpg",
    kicker="Client work · via Floward", years="2026",
    lede="A daily decision engine for an Amazon seller. It joins ad performance, unit economics and inventory into a short, ranked list of what to do today, and it never changes the account without a person.",
    tags=["DATA PRODUCT", "DASHBOARD", "AUTOMATION", "FULL STACK"],
    facts=[("Role", "Designer &amp; developer"), ("Timeline", "Apr – Oct 2026"),
           ("Stack", "Next.js, Tailwind, Supabase, Python/pandas, Claude"), ("Status", "Internal tool")],
    cover=("ppc-feed", "Action feed with ranked recommendations (demo data)"),
    body=lambda: "".join([
        note("All screens use invented demo data. No client figures are shown."),
        block("01", "The problem", p(
            "The client is a home-goods brand selling on Amazon with a tight ad budget. Ads kept spending on products that were about to run out of stock. Reports came in as raw exports, and turning them into decisions meant a pile of one-off scripts that only one person could run.")),
        block("02", "What it does", ul(
            "<strong>Action feed:</strong> a ranked to-do list for today, each item with its dollar impact and one-tap acknowledge or dismiss.",
            "<strong>Inventory runway:</strong> a two-stage forecast (factory → warehouse → Amazon) that gives a reorder-by date and quantity, and offers catch-up options when a product is already late.",
            "<strong>Economics:</strong> compares the margin from Amazon fulfillment with a third-party warehouse for each product.",
            "<strong>Bulk files:</strong> builds the Amazon upload spreadsheet, with checks before anything is uploaded.",
            "The daily summary goes to the dashboard, a morning email, Telegram and Notion.")),
        fig("ppc-inventory", "Inventory runway table with reorder dates (demo data)"),
        block("03", "Rules that keep it honest", ul(
            "It optimizes for <strong>incremental profit</strong>, not raw ad cost ratios. The break-even point accounts for returns.",
            "Ads are throttled automatically when stock runs low.",
            "Bid changes are capped at 10%. Only exact-match negatives are added, and only after enough clicks.",
            "Before scaling a product, it checks four things: price, listing quality, Prime eligibility and inventory.",
            "When the data is too thin it says \"insufficient data\" instead of showing a confident but wrong date, and estimates are labeled as estimates.",
            "It only recommends. Nothing is written back to Amazon without a person.")),
        fig("ppc-economics", "Fulfillment cost comparison (demo data)"),
        block("04", "From scripts to a product", p(
            "It started as a working folder of about 235 one-off analysis scripts. I audited what they actually did, rebuilt the useful parts as one ranked, dollar-quantified plan, and then turned that into this app.",
            "It handles multiple accounts from the start, fee rates live in config tables rather than code, and data comes in through one ingestion layer: CSV exports today, Amazon's APIs later, writing to the same tables.")),
    ]),
))

ORDER = ["work-floward.html", "work-bhf.html", "work-powers.html", "work-buildsheet.html", "work-ppc-engine.html"]
NEXT = {f: ORDER[i + 1] for i, f in enumerate(ORDER[:-1])}
NEXT[ORDER[-1]] = "work-pingstation.html"
TITLES = {pg["file"]: pg["title"] for pg in PAGES}
TITLES["work-pingstation.html"] = "PING STATION"

# --------------------------------------------------------------------------- template parts
head_end = TEMPLATE.index("</head>")
head = TEMPLATE[:head_end]
nav_start = TEMPLATE.index('<div role="banner"')
nav_end = TEMPLATE.index('<main class="nr">')
navbar = TEMPLATE[nav_start:nav_end]
footer = TEMPLATE[TEMPLATE.index('<div class="footer-container">'):]


def build(pg):
    url = f"{SITE}/{pg['file']}"
    h = head
    h = re.sub(r"<title>[^<]*</title>", f"<title>{pg['meta_title']}</title>", h)
    h = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*"',
               lambda m: m.group(1) + html.escape(pg["desc"]) + '"', h)
    h = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*"',
               lambda m: m.group(1) + pg["meta_title"] + '"', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*"/>', f'<link rel="canonical" href="{url}"/>', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*"/>', f'<meta property="og:url" content="{url}"/>', h)
    h = re.sub(r'(<meta (?:property|name)="(?:og:image|twitter:image)" content=")[^"]*"',
               lambda m: m.group(1) + f"{SITE}/{pg['og']}" + '"', h)
    # drop what only the Next Retail page needs
    h = re.sub(r'<link [^>]*nextretail/hero-poster[^>]*>|<link [^>]*css/nextretail\.css[^>]*>|<script src="js/(?:nextretail|room)\.js[^>]*></script>', "", h)
    h += '<link rel="stylesheet" href="css/case-study.css"/>'
    h = h.replace("<!DOCTYPE html>", "<!DOCTYPE html><!-- Generated by tools/build_case_studies.py: edit content there, not here. -->", 1)

    tags = "".join(f'<div class="chip-sm"><div class="text-14">{t}</div></div>' for t in pg["tags"])
    facts = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in pg["facts"])
    cname, calt = pg["cover"]
    w, hh = dims(f"images/cs/{cname}-1600.webp")
    cover = (f'<img class="cs-cover" src="images/cs/{cname}-1600.webp" srcset="images/cs/{cname}-800.webp 800w, '
             f'images/cs/{cname}-1600.webp 1600w" sizes="(max-width: 1128px) calc(100vw - 74px), 1054px" '
             f'width="{w}" height="{hh}" fetchpriority="high" alt="{html.escape(calt)}"/>')
    nxt = NEXT[pg["file"]]
    body = (
        f'<body class="body">{navbar}<main class="cs-page">'
        f'<header class="cs-hero"><div class="cs-hero-frame">'
        f'<div class="cs-hero-top"><p class="cs-kicker">{pg["kicker"]}</p><p class="cs-years">{pg["years"]}</p></div>'
        f'<h1 class="cs-title">{pg["title"]}</h1><p class="cs-lede">{pg["lede"]}</p>'
        f'<div class="cs-tags">{tags}</div>{cover}<p class="cs-barcode" aria-hidden="true">{pg["barcode"]}</p>'
        f'</div></header>'
        f'<div class="cs-wrap"><dl class="cs-facts">{facts}</dl></div>'
        f'{pg["body"]()}'
        f'<nav class="cs-next cs-wrap" aria-label="Next project"><a href="index.html#work-grid" class="link">← ALL WORK</a>'
        f'<a href="{nxt}"><span class="cs-kicker">Next project →</span><br/><span class="cs-next-title">{TITLES[nxt]}</span></a></nav>'
        f'</main>{footer}'
    )
    out = h + "</head>" + body
    (ROOT / pg["file"]).write_text(out)
    print("wrote", pg["file"], len(out))


if __name__ == "__main__":
    for pg in PAGES:
        build(pg)
