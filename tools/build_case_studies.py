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


def rolodex(pg):
    """The project card on a rolodex, with the other cards that have one stacked behind it."""
    deck = [x for x in PAGES if x.get("card")]
    at = deck.index(pg)
    cards = ""
    for k in range(len(deck)):  # k = how far back the card sits
        i = (at + k) % len(deck)
        x = deck[i]
        turn = "prev" if k == len(deck) - 1 else "next"
        tab = (f'<span class="rolo-tab">{x["title"]}</span>' if k == 0 else
               f'<a class="rolo-tab" href="{x["file"]}" data-turn="{turn}">{x["title"]}</a>')
        cards += (f'<div class="rolo-card{" is-front" if k == 0 else ""}" data-page="{x["file"]}" '
                  f'style="--k:{k};--slot:{i}">{tab}{id_card(x, front=k == 0)}</div>')
    prev, nxt = deck[at - 1], deck[(at + 1) % len(deck)]
    ring = ('<svg class="rolo-ring" style="--at:{}" viewBox="0 0 34 66" aria-hidden="true">'
            '<rect x="12" y="7" width="10" height="51" rx="5" fill="none" stroke="#000" stroke-width="8"/>'
            '<rect x="12" y="7" width="10" height="51" rx="5" fill="none" stroke="#c9c9c9" stroke-width="5"/>'
            '<path d="M11 50V13a5 5 0 0 1 5-6" fill="none" stroke="#fff" stroke-width="1.5"/></svg>')
    return (
        f'<div class="rolo-wrap"><div class="rolo"><div class="rolo-deck">{cards}</div>'
        f'<nav class="rolo-axle" aria-label="Turn the rolodex">'
        f'<a class="rolo-knob" href="{prev["file"]}" data-turn="prev" aria-label="Previous card: {prev["title"].title()}"><span>←</span></a>'
        f'<span class="rolo-rod"></span>'
        f'<a class="rolo-knob" href="{nxt["file"]}" data-turn="next" aria-label="Next card: {nxt["title"].title()}"><span>→</span></a>'
        f'{ring.format(".26")}{ring.format(".74")}</nav></div></div>')


def id_card(pg, front=True):
    """The site's project card: paper, orange title bar, logo box, specs, chips and barcode."""
    c = pg["card"]
    w, h = dims(c["logo"])
    facts = dict(pg["facts"])
    role = facts.pop("Role")
    facts.pop("Timeline")  # already in the title bar
    tags = "".join(f"<li>{t}</li>" for t in pg["tags"])
    specs = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts.items())
    chips = "".join(f'<i style="background:{x}"></i>' for x in c["colors"])
    return (
        f'<{"header" if front else "div aria-hidden=" + chr(34) + "true" + chr(34)} class="cs-card">'
        f'<div class="cs-card-bar">{f"<h1>{pg['title']}</h1>" if front else f"<p class='cs-card-title'>{pg['title']}</p>"}<p>{pg["years"]}</p></div>'
        f'<div class="cs-card-logo"><img src="{c["logo"]}" width="{w}" height="{h}" alt="{html.escape(c["alt"])}"/></div>'
        f'<p class="cs-card-role"><b>Role</b>: {role}</p>'
        f'<ul class="cs-card-tags">{tags}</ul>'
        f'<p class="cs-card-copy">{pg["lede"]}</p>'
        f'<dl class="cs-card-specs">{specs}</dl>'
        f'<div class="cs-card-foot" aria-hidden="true"><span class="cs-card-chips">{chips}</span>'
        f'<img src="images/icon_centermark.svg" width="20" height="20" alt=""/>'
        # Code 39 needs capitals and a * at each end to be readable by a scanner
        f'<span class="cs-card-code">*{pg["barcode"].upper()}*</span></div>'
        f'</{"header" if front else "div"}>')


def note(text):
    return f'<p class="cs-note cs-wrap">{text}</p>'


def grid(items, cap="", cols=3):
    """Grid of images/cs/<name>.webp, cropped to one shape."""
    imgs = ""
    for name, alt in items:
        w, h = dims(f"images/cs/{name}.webp")
        imgs += (f'<img src="images/cs/{name}.webp" width="{w}" height="{h}" loading="lazy" '
                 f'decoding="async" alt="{html.escape(alt)}"/>')
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return f'<figure class="cs-figure cs-wrap"><div class="cs-grid cs-grid-{cols}">{imgs}</div>{c}</figure>'


def pair(a, b, cap="", cls=""):
    """Two images/cs/<name>.webp side by side, uncropped."""
    imgs = ""
    for name, alt in (a, b):
        w, h = dims(f"images/cs/{name}.webp")
        imgs += (f'<img src="images/cs/{name}.webp" width="{w}" height="{h}" loading="lazy" '
                 f'decoding="async" alt="{html.escape(alt)}"/>')
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return f'<figure class="cs-figure cs-wrap"><div class="cs-duo {cls}">{imgs}</div>{c}</figure>'


def scrollers(items, cap=""):
    """Full-page screenshots in fixed-height windows the reader can scroll."""
    out = ""
    for name, label, alt in items:
        w, h = dims(f"images/cs/{name}.webp")
        out += (f'<div><p class="cs-kicker">{label}</p><div class="cs-scroll" tabindex="0" role="region" '
                f'aria-label="{html.escape(label)}, scrollable screenshot"><img src="images/cs/{name}.webp" width="{w}" '
                f'height="{h}" loading="lazy" decoding="async" alt="{html.escape(alt)}"/></div></div>')
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return f'<figure class="cs-figure cs-wrap"><div class="cs-duo">{out}</div>{c}</figure>'


def video(name, poster, w, h, label, cap=""):
    """Looping clip; js/site.js plays it only while it is on screen."""
    c = f"<figcaption>{cap}</figcaption>" if cap else ""
    return (f'<figure class="cs-figure cs-wrap"><video data-loop muted loop playsinline preload="none" '
            f'poster="{poster}" width="{w}" height="{h}" aria-label="{html.escape(label)}">'
            f'<source src="videos/{name}.mp4" type="video/mp4"></video>{c}</figure>')


def part(title, sub):
    return f'<div class="cs-part cs-wrap"><h2>{title}</h2><p>{sub}</p></div>'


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

PAGES.append(dict(
    file="work-imperfect.html", title="IMPERFECT", barcode="imperfect",
    meta_title="Imperfect — Case Study · Brian Yom",
    desc="Imperfect: a clothing brand by a recovering perfectionist. Identity, garments, posters and street campaign built around one line: imperfect is okay.",
    og="images/cs/og-imperfect.jpg", hero="imperfect",
    card=dict(logo="heroes/imperfect-logo.webp", alt="Imperfect logo", colors=["#000dff", "#000dff", "#0b0b0d", "#d8d8d8"]),
    kicker="Personal brand", years="2022 → 2023",
    lede="A clothing brand from a struggling perfectionist. Imperfect is a reminder, to me first, that being imperfect is perfectly okay.",
    tags=["FASHION", "BRANDING", "GRAPHIC DESIGN", "ART DIRECTION"],
    facts=[("Role", "Founder &amp; creative"), ("Timeline", "2022 – 2023"),
           ("Scope", "Identity, garments, posters, social"), ("The line", "“Imperfect is okay”")],
    cover=("imperfect-wall", "Six blue and white Imperfect posters pasted on a street wall as someone walks past"),
    body=lambda: "".join([
        block("01", "Why I made it", p(
            "I've struggled with perfectionism for as long as I can remember. The fear of failing was so numbing that it kept me from moving forward. Something had to change.",
            "So I made a brand about it. Imperfect started as a way to cope, and as a reminder for anyone else stuck in the same loop: <strong>creativity starts when you let go of the standards you think you have to meet.</strong>")),
        block("02", "The “perfect” logo", p(
            "Designing the perfect logo for a brand called Imperfect is a funny brief. One minute it's great. The next day it's “what was I thinking?!”",
            "I kept coming back to boxes. We're told to be like this and look like this, each of us a perfect little box stacked against the next. So I took the box apart. I let go of the straight lines and let them flow, until the shape felt natural yet strangely artificial.")),
        pair(("imperfect-logo", "Imperfect logo: a white lowercase i on a warped blue square"),
             ("imperfect-blue", "Poster titled Reasons Why, Blue?, explaining the brand color #000DFF"),
             "The mark, and a “Reasons why” poster explaining the color.", "cs-even"),
        block("03", "Why blue", p(
            "Blue reminds us of the sky and the sea, which feel open and free. I wanted the brand to have that calm: a space where we can talk about our imperfections without judgment.",
            "One color does nearly all the work, <strong>#000DFF</strong>. Look closely and you'll find it all over this site too.")),
        palette([("Imperfect blue", "#000DFF"), ("Black", "#0B0B0D"), ("White", "#FFFFFF")]),
        block("04", "Wear the reminder", p(
            "The collection is simple: hoodies, a crewneck, a tee, a cap and a tote. The wordmark sits small on the chest, so the reminder is mostly for the person wearing it. The back of the “Pursuit of Imperfection” hoodie says it louder, with a row of squares that slowly lose their shape.")),
        grid([("imperfect-hoodie", "White Imperfect hoodie worn on a staircase, with blue scribbles drawn over the photo"),
              ("imperfect-hoodie-back", "Back of the black Pursuit of Imperfection hoodie in a taped-up instant photo"),
              ("imperfect-crewneck", "Black Imperfect crewneck in front of a blue brush stroke"),
              ("imperfect-tee", "White Imperfect tee on a poster ringed with the words imperfect is okay"),
              ("imperfect-cap", "Black Imperfect cap, with brand posters on the shelf behind"),
              ("imperfect-tote", "Canvas Imperfect tote bag held up against deep blue")]),
        block("05", "Out in the world", p(
            "The art direction follows the same rule as the logo: start clean, then mess it up. Photos get scribbled on, posters get torn and taped, and type wanders off the grid.",
            "The flyer goes furthest. It crosses out its own headline, corrects its own spelling, and has tear-off tabs so you can take the reminder with you.")),
        grid([("imperfect-busstop", "Imperfect is okay ad in a bus stop"),
              ("imperfect-flyer", "Handwritten Imperfect is okay flyer with tear-off tabs stapled to a pole"),
              ("imperfect-poster-couch", "Imperfect is okay poster of a woman in a white hoodie on a blue couch"),
              ("imperfect-posters", "Stacks of printed Imperfect posters on the floor")],
             "Bus stop, telephone pole and poster concepts.", cols=4),
        block("", "The reminder", p(
            "There is beauty in imperfection, and perfection simply does not exist. I made this brand to remind myself of that, and hopefully a few other people too. <strong>Everyone is imperfect, and that's okay.</strong>")),
    ]),
))

PAGES.append(dict(
    file="work-sojo.html", title="SOJO SPA CLUB", barcode="sojo",
    meta_title="SoJo Spa Club — Case Study · Brian Yom",
    desc="Two websites for SoJo Spa Club, a 140,000 sq ft Korean spa facing Manhattan: a 25-page site designed and built in two weeks, then a WordPress rebuild on Azure.",
    og="images/cs/og-sojo.jpg", hero="sojo",
    card=dict(logo="heroes/sojo-logo.webp", alt="SoJo Spa Club logo", colors=["#0ab0e0", "#0671b1", "#d5b79b", "#c6d31e"]),
    kicker="Client work · two sites", years="2017 → 2018",
    lede="SoJo is a 140,000 sq ft Korean spa in Edgewater, NJ, looking out over Manhattan. I was the only designer and developer on its website, twice: a temporary site for the grand opening, then the WordPress site that replaced it.",
    tags=["WEB DESIGN", "UIUX", "FRONT END", "WORDPRESS", "AZURE"],
    facts=[("Role", "Sole designer &amp; developer"), ("Timeline", "2017 – 2018"),
           ("Stack", "Bootstrap, then WordPress on Microsoft Azure with Akamai CDN"), ("Scope", "Design, build, hosting, launch")],
    cover=("sojo-devices", "SoJo Spa Club website on a desktop, laptop, tablet and phone"),
    body=lambda: "".join([
        block("", "Fake it till you make it", p(
            "Let me be clear: I wasn't a developer by trade. I'd built personal projects with Bootstrap and knew the basics. Then a luxury spa needed a full website before its grand opening, and I jumped in.")),
        part("Part I", "Two weeks to opening day"),
        stats([("25", "pages, designed and built in two weeks"),
               ("222", "hours of work, fueled by 4 gallons of coffee"),
               ("500+", "daily visitors once it was live")]),
        block("01", "The challenge", ul(
            "<strong>Environment.</strong> The site had to run on a custom CMS from a local payment company. Files went up to an Azure server by FTP, and code was published through the CMS.",
            "<strong>Time.</strong> Fourteen days, minus one for final review, left about two pages a day.",
            "<strong>Assets.</strong> The photos were mediocre at best, so retouching and cropping had to fit in the schedule too.",
            "<strong>Audience.</strong> Many visitors knew little or nothing about Korean bathhouses. The site had to explain how it works and still feel like a luxury spa.")),
        block("02", "Process", p(
            "I pulled references from four years of saved Pinterest boards, narrowed them to a few directions, and used the client's feedback to shape low-fidelity mockups. A fellow RISD alum had designed the spa's signs and print, which gave me a strong foundation to build on.",
            "The structure was simple: every page explains an amenity or admission, then points to booking or more detail.")),
        pair(("sojo-research", "Pinterest board of website references"),
             ("sojo-sitemap", "SoJo sitemap showing seven main sections and the footer links"),
             "References and the sitemap."),
        block("03", "The secret weapon", p(
            "What made the deadline possible was a CSS library I'd built up over years of personal projects. I already knew every class I needed, so I could put the structure up first and style it after. It's the only reason I said yes.",
            "After 222 hours and 134 emails, the site was live. Time to sleep.")),
        part("Part II", "Doing it properly"),
        stats([("26", "pages on WordPress"),
               ("450+", "hours over three months"),
               ("0", "prior experience with WordPress or Azure")]),
        block("04", "Why rebuild", p(
            "A year in, the CMS was slowing everyone down. Fixing one sentence meant copying code out of a tiny input box, editing it somewhere else and pasting it back. The team needed a site they could update without a developer.",
            "WordPress fit: it runs on Azure, it scales, and it has a plugin for nearly everything. I'd never used it, so I set up a local copy and learned.")),
        block("05", "Building blocks for the team", p(
            "I started from a theme close to the first site instead of writing one from scratch in PHP. Then I built reusable modules in WPBakery, such as pricing cards, content rows and image blocks, with custom HTML and CSS where the presets fell short. Anyone on the team could put a page together from them.")),
        video("sojo-wpbakery", "images/cs/sojo-wpbakery-poster.webp", 1280, 660,
              "Screen recording of building a page in WPBakery",
              "Four elements in under a minute."),
        block("06", "Hosting and speed", p(
            "Moving from my laptop to Azure meant learning servers, databases, DNS and SSL as I went. The dashboard was a lot.")),
        single("images/cs/sojo-azure.webp", "Azure traffic charts, captioned pretty intimidating with a sweating emoji", maxw=626),
        block("", "From 15-second page loads", p(
            "Early on, pages took an agonizing 15 seconds to load. Getting that down took three things:") + ul(
            "<strong>Caching</strong> with Comet Cache, so pages aren't rebuilt for every visit.",
            "<strong>A CDN.</strong> After some trial and error, Akamai through Azure worked best.",
            "<strong>Smaller files:</strong> compressed images, and combined, minified CSS and JavaScript.")),
        scrollers([("sojo-temp", "Part I · temporary site", "Full homepage of the temporary SoJo site"),
                   ("sojo-wordpress", "Part II · WordPress", "Full homepage of the SoJo WordPress site")],
                  "Both homepages, top to bottom. Scroll inside each frame."),
        block("", "What I learned", ul(
            "Being both designer and developer isn't easier. I kept designing things I then had to build, and learned to get the structure working before polishing.",
            "What happens behind the site matters as much as the page. Hosting, caching and image sizes are part of the experience.",
            "A website is never finished. The best thing I could leave the team was a site they could change themselves.")),
    ]),
))

PAGES.append(dict(
    file="work-orobos.html", title="OROBOS", barcode="orobos",
    meta_title="Orobos — Case Study · Brian Yom",
    desc="Orobos: a performance outerwear brand built around the ouroboros. Identity, business plan, tech packs and a six-piece Fall/Winter 2015 line.",
    og="images/cs/og-orobos.jpg", hero="orobos",
    card=dict(logo="heroes/orobos-logo.webp", alt="Orobos logo", colors=["#959292", "#48485f", "#1c140e", "#d8d8d8"]),
    kicker="Fashion startup", years="2014 → 2015",
    lede="An athleisure and outerwear brand built around the ouroboros, the snake that eats its own tail. I took it from a symbol to a business plan, tech packs and a finished Fall/Winter line.",
    tags=["CREATIVE DIRECTION", "FASHION", "BRANDING", "TECH PACKS"],
    facts=[("Role", "Creative director &amp; designer"), ("Timeline", "2014 – 2015"),
           ("Scope", "Brand, business plan, tech packs, outerwear"), ("Collection", "Fall/Winter 2015")],
    cover=("orobos-lookbook", "Orobos FW 2015 lookbook page showing a navy hooded parka"),
    body=lambda: "".join([
        block("01", "The beginning &amp; the end", p(
            "After college, I was lost. I went looking for an image that matched how I felt, and somewhere down a Pinterest rabbit hole I found this snake.",
            "I was born in the year of the snake, so it had my attention. It's the ouroboros, or “tail eater,” an ancient Egyptian and Greek symbol of an endless cycle: creation out of destruction, life out of death.",
            "<strong>If there is a beginning, there is an end. If there is an end, there is a beginning.</strong> Failure is part of the loop. You learn from it, pick up the pieces and start again. That idea became a clothing brand.")),
        pair(("orobos-snake", "Engraving of an ouroboros, a snake eating its tail"),
             ("orobos-logo", "Orobos logo: a ring formed by a simplified snake above the wordmark"),
             "From the ouroboros to the Orobos mark.", "cs-marks"),
        block("02", "From phone cases to clothing", p(
            "I was working at an e-commerce company that sold phone cases. My boss came from the textile industry, and there were garments and samples everywhere. When I asked about them, he told me he wanted to start a clothing line.",
            "I pitched a performance brand made with technical fabrics, and he invested. My father worked in textiles too, so I'd always been curious about apparel. We scrapped the phone cases and started a clothing company.",
            "The idea was modern, functional clothing for men and women: <strong>classics reinvented in technical fabrics, made to last beyond the season.</strong> We'd start online, then grow into pop-ups and trade shows.")),
        block("03", "Inspiration", p(
            "I watched a lot of interviews with established designers. Alexander Wang stood out. Athleisure was taking off, and he was turning basketball shoes into handbags and cutting one-piece dresses from highly technical fabrics.")),
        pair(("orobos-insp-bag", "A handbag built like a basketball shoe, shown above the shoe"),
             ("orobos-insp-runway", "Collage of runway looks in mesh, neoprene and bonded fabrics"),
             "Reference images, not Orobos work.", "cs-even"),
        block("04", "Learning the business", p(
            "The business plan was the biggest hurdle. I leaned on Google, a few friends in apparel, and my boss, who had sold garments to retailers like Macy's and Costco.")),
        block("05", "Tech packs", p(
            "A tech pack tells the factory exactly how to make a garment: every seam, stitch, zipper and label. Speccing all of it was slow work, but years in Illustrator helped. This one is for a men's softshell jacket.")),
        fig("orobos-techpack", "Five tech pack pages for the M15005 softshell jacket, with measurements and stitch callouts",
            "Softshell jacket M15005: front, details, back, lining and trims."),
        block("06", "Materials", p(
            "In industrial design, the material matters as much as the form. Clothing is the same. Every fabric has its own touch, drape and way of catching light, and the only way to learn them is to handle a lot of them. Luckily, I had racks of swatches to go through.",
            "For performance wear, the choice came down to heat retention, sweat wicking and weatherproofing. We mostly used nylon, elastic and cotton blends, and neoprene.")),
        block("07", "Fall/Winter 2015", p(
            "We produced six outerwear pieces, four for men and two for women.")),
        fig("orobos-parka", "Men's navy hooded parka, three views"),
        fig("orobos-puffer", "Men's black quilted puffer jacket, three views"),
        fig("orobos-leather", "Men's black field jacket with contrast shoulders, front and back"),
        fig("orobos-arctic", "Men's black fur-trimmed parka, four views"),
        single("images/cs/orobos-womens-short.webp", "Women's taupe cropped puffer jacket, front and back"),
        fig("orobos-womens-long", "Women's grey fitted parka with fur-trimmed hood", "Pages from the FW 2015 lookbook."),
    ]),
))

ORDER = ["work-floward.html", "work-bhf.html", "work-powers.html", "work-buildsheet.html", "work-ppc-engine.html"]
NEXT = {f: ORDER[i + 1] for i, f in enumerate(ORDER[:-1])}
NEXT[ORDER[-1]] = "work-pingstation.html"
NEXT.update({"work-imperfect.html": "work-sojo.html", "work-sojo.html": "work-orobos.html",
             "work-orobos.html": "work-floward.html"})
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
    if pg.get("card"):
        h += '<link rel="stylesheet" href="css/rolodex.css"/><script src="js/rolodex.js" defer></script>'
        h += "".join(f'<link rel="prefetch" href="{x["file"]}"/>' for x in PAGES if x.get("card") and x is not pg)
    hero = ""
    if pg.get("hero"):  # rotating 3D scene from heroes/<name>.bin, drawn by js/hero.js
        h += '<script src="js/hero.js" type="module"></script>'
        hero = (f'<section class="section-hero"><div class="hero-scene"><img class="hero-poster" '
                f'src="heroes/{pg["hero"]}-poster.webp" width="1000" height="780" alt="" fetchpriority="high"/>'
                f'<canvas data-hero="{pg["hero"]}" aria-hidden="true"></canvas></div></section>')
    h = h.replace("<!DOCTYPE html>", "<!DOCTYPE html><!-- Generated by tools/build_case_studies.py: edit content there, not here. -->", 1)

    tags = "".join(f'<div class="chip-sm"><div class="text-14">{t}</div></div>' for t in pg["tags"])
    facts = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in pg["facts"])
    cname, calt = pg["cover"]
    w, hh = dims(f"images/cs/{cname}-1600.webp")
    cover = (f'<img class="cs-cover" src="images/cs/{cname}-1600.webp" srcset="images/cs/{cname}-800.webp 800w, '
             f'images/cs/{cname}-1600.webp 1600w" sizes="(max-width: 1128px) calc(100vw - 74px), 1054px" '
             f'width="{w}" height="{hh}" fetchpriority="high" alt="{html.escape(calt)}"/>')
    nxt = NEXT[pg["file"]]
    if pg.get("card"):
        intro = f'{rolodex(pg)}<figure class="cs-figure cs-wrap">{cover}</figure>'
    else:
        intro = (
            f'<header class="cs-hero"><div class="cs-hero-frame">'
            f'<div class="cs-hero-top"><p class="cs-kicker">{pg["kicker"]}</p><p class="cs-years">{pg["years"]}</p></div>'
            f'<h1 class="cs-title">{pg["title"]}</h1><p class="cs-lede">{pg["lede"]}</p>'
            f'<div class="cs-tags">{tags}</div>{cover}<p class="cs-barcode" aria-hidden="true">{pg["barcode"]}</p>'
            f'</div></header>'
            f'<div class="cs-wrap"><dl class="cs-facts">{facts}</dl></div>'
        )
    body = (
        f'<body class="body">{navbar}<main class="cs-page{" has-3d" if hero else ""}">{hero}'
        f'{intro}'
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
