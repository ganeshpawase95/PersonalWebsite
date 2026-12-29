"""Generate the redesigned static portfolio. Run `python portfolio/build.py --publish` to build and validate dist/."""
import argparse
from functools import partial
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
from string import Template

from seo import HOME, crawl_files, schema, social_meta

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
LAYOUT = Template((SOURCE / "layout.html").read_text(encoding="utf-8"))
SYMBOLS = (ROOT / "assets/images/icons.svg").read_text(encoding="utf-8").replace(
    "<svg ", '<svg width="0" height="0" style="position:absolute" aria-hidden="true" ', 1
)
NAV = ["Home", "About", "Skills", "Experience", "Projects", "Blogs", "Contact"]

PRELOADER_HTML = """<div class="preloader" aria-hidden="true">
  <div class="preloader-inner">
    <svg class="preloader-logo" viewBox="0 0 64 64" fill="none">
      <defs>
        <linearGradient id="pl-grad" x1="6" y1="6" x2="58" y2="58" gradientUnits="userSpaceOnUse">
          <stop stop-color="#8B5CF6"/><stop offset=".5" stop-color="#6366F1"/><stop offset="1" stop-color="#22D3EE"/>
        </linearGradient>
      </defs>
      <rect x="4" y="4" width="56" height="56" rx="16" stroke="url(#pl-grad)" stroke-width="2.5"/>
      <path d="M29 22h-9a6 6 0 0 0-6 6v8a6 6 0 0 0 6 6h9v-9h-6" stroke="url(#pl-grad)" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M36 42V22h8.5a5.5 5.5 0 0 1 0 11H36" stroke="#F5F5FF" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    <div class="preloader-bar"><span></span></div>
    <span class="preloader-label">Ganesh Pawase</span>
  </div>
</div>"""


def records(name):
    return json.loads((SOURCE / f"{name}.json").read_text(encoding="utf-8"))


def icon(name):
    return f'<svg class="icon i-{name}" aria-hidden="true"><use href="#{name}"/></svg>'


def tech_img(path, size=22, mono=False, invert_soft=False, base="", loading="lazy"):
    cls = []
    if mono:
        cls.append("tech-mono")
    if invert_soft:
        cls.append("tech-aws")
    class_attr = f' class="{" ".join(cls)}"' if cls else ""
    return f'<img src="{base}{escape(path)}" width="{size}" height="{size}" alt="" loading="{loading}"{class_attr}>'


def render_marquee(skills_cats, base=""):
    items = []
    for cat in skills_cats:
        for item in cat["items"]:
            img = tech_img(item["icon"], 20, item.get("mono", False), item.get("invert_soft", False), base)
            wrap = f'<span class="badge-wrap">{img}</span>' if item.get("badge") else img
            items.append(f'<span class="marquee-item">{wrap}{escape(item["name"])}</span>')
    mid = max(1, len(items) // 2)
    row1 = "".join(items[:mid]) * 2
    row2 = "".join(items[mid:]) * 2
    return (
        f'<div class="marquee" aria-hidden="true"><div class="marquee-track">{row1}</div></div>'
        f'<div class="marquee marquee-reverse" style="margin-top:0.25rem;" aria-hidden="true"><div class="marquee-track">{row2}</div></div>'
    )


def render_skills_bento(skills_cats, base=""):
    cards = []
    for cat in skills_cats:
        span_cls = f"span-{cat.get('span', 'normal')}"
        accent_cls = f"accent-{cat.get('accent', 'violet')}"
        tiles = []
        for item in cat["items"]:
            img = tech_img(item["icon"], 22, item.get("mono", False), item.get("invert_soft", False), base)
            badge_cls = " has-badge" if item.get("badge") else ""
            tiles.append(
                f'<div class="tech-tile" title="{escape(item["name"])} — {escape(item["note"])}">'
                f'<div class="tech-logo-wrap{badge_cls}">{img}</div>'
                f'<div class="tech-meta"><strong>{escape(item["name"])}</strong><small>{escape(item["note"])}</small></div>'
                f'</div>'
            )
        cards.append(
            f'<article class="glass-card skill-cat-card {span_cls} {accent_cls}">'
            f'<div class="skill-cat-head"><div><h3>{escape(cat["title"])}</h3><p>{escape(cat["description"])}</p></div>'
            f'<span class="skill-accent-dot" aria-hidden="true"></span></div>'
            f'<div class="tech-grid">{"".join(tiles)}</div></article>'
        )
    return "".join(cards)


def render_architecture(diagrams, base=""):
    tabs = []
    panels = []
    for idx, diag in enumerate(diagrams):
        active = idx == 0
        tabs.append(
            f'<button class="arch-tab" type="button" role="tab" id="arch-tab-{diag["id"]}" '
            f'aria-controls="arch-panel-{diag["id"]}" aria-selected="{str(active).lower()}">'
            f'{escape(diag["title"])}</button>'
        )
        nodes = []
        for nidx, layer in enumerate(diag["layers"]):
            node_active = " is-active" if nidx == 0 else ""
            badge_cls = " has-badge" if layer.get("badge") else ""
            img = tech_img(layer["icon"], 24, layer.get("mono", False), False, base)
            nodes.append(
                f'<button type="button" class="arch-node{node_active}" '
                f'data-node-title="{escape(layer["step"] + " · " + layer["name"])}" '
                f'data-node-detail="{escape(layer["detail"])}">'
                f'<span class="arch-step">{escape(layer["step"])}</span>'
                f'<div class="arch-node-icon{badge_cls}">{img}</div>'
                f'<strong>{escape(layer["name"])}</strong>'
                f'<small>{escape(layer["role"])}</small></button>'
            )
        first = diag["layers"][0]
        panels.append(
            f'<div class="glass-card arch-panel" role="tabpanel" id="arch-panel-{diag["id"]}" '
            f'aria-labelledby="arch-tab-{diag["id"]}"{"" if active else " hidden"}>'
            f'<p style="color:var(--text-secondary);font-size:.92rem;margin-bottom:1.25rem;">{escape(diag["subtitle"])}</p>'
            f'<div class="arch-flow">{"".join(nodes)}</div>'
            f'<div class="arch-detail-box" aria-live="polite">'
            f'<strong data-arch-title>{escape(first["step"] + " · " + first["name"])}</strong>'
            f'<p data-arch-desc>{escape(first["detail"])}</p></div></div>'
        )
    return (
        f'<div class="arch-tabs" role="tablist" aria-label="Architecture diagrams">{"".join(tabs)}</div>'
        f'{"".join(panels)}'
    )


def project_media(project, base, eager=False, detail=False):
    loading = 'fetchpriority="high"' if detail else ('loading="eager"' if eager else 'loading="lazy"')
    if "illustration" in project:
        src = f'{base}assets/images/concepts/{project["illustration"]}.svg'
        alt = f'{escape(project["name"])} conceptual workflow illustration' if detail else ""
        label = '<span class="media-label">Conceptual visual</span>'
        if detail:
            return f'<div class="detail-media-frame"><img {loading} width="640" height="360" src="{src}" alt="{alt}"></div>'
        return f'<div class="project-media"><img {loading} width="640" height="360" src="{src}" alt="{alt}">{label}<span class="media-group-badge">{escape(project.get("group", "Project"))}</span></div>'
    prefix = f'{base}assets/images/previews/{project["image"]}'
    w, h = project["image_size"]
    sizes = "min(92vw, 1120px)" if detail else "(max-width: 720px) 92vw, min(42vw, 560px)"
    img = (f'<img {loading} width="{w}" height="{h}" sizes="{sizes}" '
           f'srcset="{prefix}-480.webp 480w, {prefix}.jpg {w}w" '
           f'src="{prefix}.jpg" alt="{escape(project["name"])} interface">')
    if detail:
        return f'<div class="detail-media-frame">{img}</div>'
    return f'<div class="project-media is-screenshot">{img}<span class="media-group-badge">{escape(project.get("group", "Project"))}</span></div>'


def project_card(project, base, heading, eager=False, size_cls=""):
    slug = project["slug"]
    tech_icons = []
    for t in project.get("tech_icons", [])[:4]:
        badge_cls = " has-badge" if t.get("badge") else ""
        img = tech_img(t["icon"], 18, t.get("mono", False), False, base)
        tech_icons.append(f'<span class="project-tech-icon{badge_cls}" title="{escape(t["name"])}">{img}</span>')
    workflow_html = ""
    if project.get("workflow") and project.get("featured"):
        parts = [f'<span>{escape(step)}</span>' for step in project["workflow"]]
        workflow_html = '<div class="workflow-strip" aria-label="Workflow">' + '<span class="wf-arrow">→</span>'.join(parts) + '</div>'
    return (
        f'<article class="glass-card project-card {size_cls}" data-tilt data-category="{escape(project.get("group", "Academic Projects"))}">'
        f'<a class="project-card-link" href="{base}projects/{slug}/" aria-label="View case study: {escape(project["name"])}"></a>'
        f'{project_media(project, base, eager=eager)}'
        f'<div class="project-body">'
        f'<span class="project-cat">{escape(project["category"])}</span>'
        f'<{heading}>{escape(project["name"])}</{heading}>'
        f'<p>{escape(project["desc"])}</p>'
        f'{workflow_html}'
        f'<div class="project-footer">'
        f'<div class="project-tech-icons">{"".join(tech_icons)}</div>'
        f'<span class="project-cta">Case study <span class="arrow">{icon("arrow-up-right")}</span></span>'
        f'</div></div></article>'
    )


def render_gallery(projects, base, *, listing=False):
    heading = "h2" if listing else "h3"
    groups = ["All", "Full-Stack", "AI", "Automation", "ERP & Frappe", "Academic Projects"]
    buttons = "".join(
        f'<button class="filter-btn" type="button" data-filter="{escape(g)}" aria-pressed="{str(g == "All").lower()}">'
        f'{"All Projects" if g == "All" else escape(g)}</button>'
        for g in groups
    )
    cards = []
    for i, p in enumerate(projects):
        if listing:
            cls = "is-hero-card" if i == 0 else ("is-secondary-card" if i == 1 else ("is-compact" if i >= 6 else ""))
        else:
            if i == 0:
                cls = "is-hero-card"
            elif i == 1:
                cls = "is-secondary-card"
            elif i == 2:
                cls = "is-secondary-card"
            elif i == 3:
                cls = "is-hero-card"
            elif i >= 6:
                cls = "is-compact"
            else:
                cls = ""
        cards.append(project_card(p, base, heading, eager=(listing and i < 2), size_cls=cls))
    return (
        f'<div class="gallery">'
        f'<div class="filter-bar" role="group" aria-label="Filter projects" hidden>{buttons}</div>'
        f'<span class="sr-only" role="status"></span>'
        f'<div class="project-grid" data-reveal-group>{"".join(cards)}</div>'
        f'</div>'
    )


def render_roles(roles, heading="h3"):
    out = []
    for r in roles:
        cur_cls = " is-current" if r.get("current") else ""
        pts = "".join(f'<li>{escape(pt)}</li>' for pt in r.get("highlights", []))
        tags = "".join(f'<span class="chip">{escape(t)}</span>' for t in r.get("tech", []))
        out.append(
            f'<article class="glass-card timeline-item{cur_cls}" data-reveal>'
            f'<span class="timeline-node" aria-hidden="true"></span>'
            f'<div class="timeline-head"><div>'
            f'<{heading}>{escape(r["title"])}</{heading}>'
            f'<p class="timeline-company">{escape(r["company"])} · {escape(r.get("location", ""))}</p></div>'
            f'<span class="chip {"chip-accent" if r.get("current") else ""}">{escape(r["date"])}</span></div>'
            f'<p class="timeline-summary">{escape(r["summary"])}</p>'
            f'{f"<ul class=\"timeline-points\">{pts}</ul>" if pts else ""}'
            f'{f"<div class=\"timeline-tags\">{tags}</div>" if tags else ""}'
            f'</article>'
        )
    return "".join(out)


def render_education(edu_list):
    return "".join(
        f'<article class="glass-card edu-card">'
        f'<div class="edu-icon">{icon("graduation")}</div>'
        f'<span class="chip chip-violet" style="align-self:flex-start;">{escape(e["period"])}</span>'
        f'<h3>{escape(e["degree"])}</h3>'
        f'<p class="edu-inst">{escape(e["institution"])}</p>'
        f'<p class="edu-detail">{escape(e["detail"])}</p></article>'
        for e in edu_list
    )


def render_blogs(articles, base="", heading="h3", searchable=False):
    cards = []
    for a in articles:
        title = escape(a["title"])
        search_txt = f'{a["title"]} {a["topic"]} {a["category"]} {a["summary"]}'
        action = (
            f'<a class="text-link" href="{escape(a["url"])}" target="_blank" rel="noopener noreferrer" aria-label="Read {title} on DEV.to">Read on DEV.to <span class="arrow">{icon("arrow-up-right")}</span></a>'
            if a.get("url")
            else '<span class="blog-pending">Article link pending</span>'
        )
        cards.append(
            f'<article class="glass-card blog-card" data-tilt data-blog-card data-blog-cat="{escape(a["category"])}" data-blog-search-text="{escape(search_txt)}">'
            f'<div class="blog-cover"><img src="{base}{escape(a["cover"])}" width="640" height="320" alt="{title} cover illustration" loading="lazy">'
            f'<span class="media-group-badge">{escape(a["category"])}</span></div>'
            f'<div class="blog-body">'
            f'<span class="chip chip-accent" style="align-self:flex-start;">{escape(a["platform"])} · {escape(a["topic"])}</span>'
            f'<{heading}>{title}</{heading}>'
            f'<p>{escape(a["summary"])}</p>'
            f'<div class="blog-foot">{action}</div></div></article>'
        )
    search_ui = ""
    if searchable:
        cats = ["All", *dict.fromkeys(a["category"] for a in articles)]
        btns = "".join(
            f'<button class="filter-btn" type="button" data-blog-filter="{escape(c)}" aria-pressed="{str(c == "All").lower()}">{escape(c)}</button>'
            for c in cats
        )
        search_ui = (
            f'<div class="blog-search-row">'
            f'<input class="blog-search" type="search" data-blog-search placeholder="Search articles..." aria-label="Search articles">'
            f'<div class="filter-bar" style="margin-top:0;" role="group" aria-label="Filter articles">{btns}</div>'
            f'<span class="sr-only" role="status" data-blog-status></span></div>'
        )
    return search_ui + '<div class="blog-grid" data-reveal-group>' + "".join(cards) + '</div>'


def render_page(output, paths, skills, preview, ga_id, path, title, description, content, active):
    target = output / path
    base = "/" if path == "404.html" else "../" * (len(Path(path).parts) - 1)
    home = "" if path == "index.html" else "/"
    desk_links = []
    mob_links = []
    for idx, name in enumerate(NAV, 1):
        href = f"{home}#{name.lower()}"
        current = ' aria-current="location"' if name == active else ""
        if name == "Blogs" or (home and name in {"Projects", "Experience"}):
            href = f"/{name.lower()}/"
            current = ' aria-current="page"' if path == href.strip("/") + "/index.html" else ""
        desk_links.append(f'<a href="{href}"{current}>{name}</a>')
        mob_links.append(f'<a href="{href}"{current}><span>{name}</span><span class="num">0{idx}</span></a>')

    error = path == "404.html"
    if not error:
        paths.append(path)
    url = HOME + path.removesuffix("index.html")
    robots = "noindex, follow" if error or preview else "index, follow, max-image-preview:large"
    verification = (SOURCE / "verification.html").read_text(encoding="utf-8") if path == "index.html" else ""
    analytics = consent = ""
    if ga_id and not error and not preview:
        analytics = f'<script defer src="/assets/js/analytics.js" data-measurement="{ga_id}"></script>'
        consent = (
            '<section class="shell analytics-settings" aria-label="Analytics preferences" hidden>'
            '<p id="analytics-notice">Allow Google Analytics to use cookies to measure page views '
            'and interactions with projects, résumé, blog and contact links. This is optional. '
            'You can turn it off here at any time.</p>'
            '<button type="button" class="analytics-choice" aria-describedby="analytics-notice">Allow Google Analytics</button></section>'
        )
    head = [] if error else [social_meta(url, title, description), schema(url, title, skills)]
    head.extend(part for part in (verification.strip(), analytics) if part)
    target.parent.mkdir(parents=True, exist_ok=True)
    html = LAYOUT.substitute(
        base=base,
        home=home,
        title=escape(title),
        description=escape(description),
        search_meta=f'<meta name="robots" content="{robots}">',
        theme_script=(ROOT / "assets/js/theme.js").read_text(encoding="utf-8").strip(),
        page_head="\n".join("  " + part for part in head),
        preloader=PRELOADER_HTML if path == "index.html" else "",
        consent=consent,
        content=content,
        navigation="".join(desk_links),
        mobile_navigation="".join(mob_links),
        symbols=SYMBOLS,
        **{
            name.replace("-", "_"): icon(name)
            for name in ("sun", "moon", "mail", "download", "arrow-up", "github", "linkedin", "devto")
        },
    )
    target.write_text(html, encoding="utf-8", newline="\n")


def subpage(label, title, intro, body, back="/", back_label="Home"):
    return (
        f'<section class="subpage-hero bg-grid"><div class="shell">'
        f'<a class="text-link" href="{back}">{icon("arrow-left")} {back_label}</a>'
        f'<p class="eyebrow" style="display:flex;margin-top:1.5rem;"><span class="eyebrow-dot"></span>{label}</p>'
        f'<h1 class="detail-title">{title}<span class="accent-dot">.</span></h1>'
        f'<p class="detail-lead">{intro}</p>'
        f'</div></section>'
        f'<section class="section" style="padding-top:1rem;"><div class="shell">{body}</div></section>'
    )


def render_project_detail(project, prev_p, next_p, related):
    tags_html = "".join(f'<span class="chip">{escape(t)}</span>' for t in project["tags"])
    stack_pills = "".join(
        f'<span class="detail-stack-pill">{tech_img(t["icon"], 20, t.get("mono", False), False, "../../")}{escape(t["name"])}</span>'
        for t in project.get("tech_icons", [])
    )
    notice = f'<div class="detail-notice"><strong>Note:</strong> {escape(project["status_note"])}</div>' if project.get("status_note") else ""
    wf_block = ""
    if project.get("workflow"):
        steps = "".join(
            f'<div class="detail-workflow-step"><span>STEP 0{i}</span><strong>{escape(s)}</strong></div>'
            for i, s in enumerate(project["workflow"], 1)
        )
        wf_block = f'<article class="glass-card detail-block span-full"><h2>System Workflow</h2><div class="detail-workflow">{steps}</div></article>'
    features = ""
    if project.get("features"):
        lis = "".join(f'<li>{escape(f)}</li>' for f in project["features"])
        features = f'<article class="glass-card detail-block"><h2>Key Functionality</h2><ul class="detail-list">{lis}</ul></article>'
    prob = f'<article class="glass-card detail-block"><h2>Problem Statement</h2><p>{escape(project["problem"])}</p></article>' if project.get("problem") else ""
    sol = f'<article class="glass-card detail-block"><h2>Implemented Approach</h2><p>{escape(project["solution"])}</p></article>' if project.get("solution") else ""
    chal = f'<article class="glass-card detail-block"><h2>Challenges &amp; Considerations</h2><p>{escape(project["challenges"])}</p></article>' if project.get("challenges") else ""
    out = f'<article class="glass-card detail-block"><h2>Outcomes</h2><p>{escape(project["outcomes"])}</p></article>' if project.get("outcomes") else ""
    rel_cards = "".join(project_card(r, "../../", "h3", size_cls="is-compact") for r in related)

    return (
        f'<section class="detail-hero bg-grid"><div class="shell">'
        f'<div class="detail-back"><a class="text-link" href="/projects/">{icon("arrow-left")} All projects</a></div>'
        f'<p class="eyebrow"><span class="eyebrow-dot"></span>{escape(project["category"])}</p>'
        f'<h1 class="detail-title">{escape(project["name"])}<span class="accent-dot">.</span></h1>'
        f'<p class="detail-lead">{escape(project["desc"])}</p>'
        f'<div class="detail-meta-row"><span class="chip chip-accent">{escape(project.get("group", "Project"))}</span>{tags_html}</div>'
        f'{notice}'
        f'{project_media(project, "../../", detail=True)}'
        f'</div></section>'
        f'<section class="section" style="padding-top:1.5rem;"><div class="shell">'
        f'<div class="detail-grid">'
        f'<article class="glass-card detail-block span-full"><h2>Project Overview</h2><p>{escape(project["overview"])}</p>'
        f'{f"<div class=\"detail-stack-list\">{stack_pills}</div>" if stack_pills else ""}</article>'
        f'{prob}{sol}{wf_block}{features}{chal}{out}'
        f'</div>'
        f'<nav class="detail-nav" aria-label="Project navigation">'
        f'<a class="glass-card detail-nav-card" href="../../projects/{prev_p["slug"]}/"><small>← Previous</small><strong>{escape(prev_p["name"])}</strong></a>'
        f'<a class="glass-card detail-nav-card is-next" href="../../projects/{next_p["slug"]}/"><small>Next →</small><strong>{escape(next_p["name"])}</strong></a>'
        f'</nav>'
        f'<div class="related-section"><h2 class="section-title" style="font-size:clamp(1.6rem,2.6vw,2.2rem);">Related <span class="gradient-text">projects.</span></h2>'
        f'<div class="project-grid">{rel_cards}</div></div>'
        f'</div></section>'
    )


def build(output, preview=False, ga_id=""):
    paths = []
    projects = json.loads((ROOT / "projects/projects.json").read_text(encoding="utf-8"))
    skills = records("skills")
    roles = records("roles")
    education = records("education")
    articles = records("blogs")
    architecture = records("architecture")
    page = partial(render_page, output, paths, skills, preview, ga_id)

    home_icons = {
        name.replace("-", "_"): icon(name)
        for name in (
            "grid", "arrow-right", "download", "github", "linkedin", "devto", "mail", "pin",
            "briefcase", "layers", "box", "sparkles", "code", "server", "send",
        )
    }
    home_content = Template((SOURCE / "home.html").read_text(encoding="utf-8")).substitute(
        project_count=len(projects),
        marquee=render_marquee(skills, ""),
        skills=render_skills_bento(skills, ""),
        architecture=render_architecture(architecture, ""),
        gallery=render_gallery(projects, ""),
        roles=render_roles(roles),
        education=render_education(education),
        blogs=render_blogs(articles, ""),
        **home_icons,
    )
    page(
        "index.html",
        "Ganesh Pawase | Full-Stack Developer, ERP & AI Automation",
        "Ganesh Pawase is a Full-Stack Software Developer with 2+ years of experience in Angular, ASP.NET Core, ERPNext, Frappe, Python and AI automation.",
        home_content,
        "Home",
    )

    page(
        "projects/index.html",
        "Software & AI Projects | Ganesh Pawase",
        "Browse Ganesh Pawase’s software portfolio, including a WebRTC calling app, Excel research automation, ERPNext and Frappe work, and election management software.",
        subpage(
            "Portfolio",
            "Software development projects",
            "Explore real-time communication apps, AI classification, browser automation, ERPNext & Frappe work, and full-stack software projects.",
            render_gallery(projects, "../", listing=True),
        ),
        "Projects",
    )

    for idx, project in enumerate(projects):
        prev_p = projects[(idx - 1) % len(projects)]
        next_p = projects[(idx + 1) % len(projects)]
        related = [p for p in projects if p["slug"] != project["slug"] and p.get("group") == project.get("group")]
        if len(related) < 3:
            related.extend(p for p in projects if p["slug"] != project["slug"] and p not in related)
        page(
            f'projects/{project["slug"]}/index.html',
            f'{project.get("search_title", project["name"])} | Ganesh Pawase',
            project["desc"],
            render_project_detail(project, prev_p, next_p, related[:3]),
            "Projects",
        )

    page(
        "blogs/index.html",
        "Technical Blogs & Articles | Ganesh Pawase",
        "Read Ganesh Pawase’s beginner notes on JavaScript fundamentals and creating 3D browser graphics with Three.js scenes, cameras and meshes.",
        subpage(
            "Writing",
            "Technical blogs & notes",
            "Practical articles and beginner-friendly notes on JavaScript fundamentals and browser 3D graphics with Three.js.",
            render_blogs(articles, "../", "h2", searchable=True),
        ),
        "Blogs",
    )

    page(
        "experience/index.html",
        "Professional Experience | Ganesh Pawase",
        "Follow Ganesh Pawase’s career from web development internships and full-stack development at Nebula Technology to software engineering at Neptron Technologies.",
        subpage(
            "Experience",
            "Software engineering experience",
            "From foundational web development internships to full-stack enterprise software, ERPNext implementation, and automation engineering at Neptron Technologies.",
            '<div class="timeline-wrap"><div class="timeline-track" aria-hidden="true"><div class="timeline-progress"></div></div>'
            + render_roles(roles, "h2")
            + "</div>",
        ),
        "Experience",
    )

    page(
        "404.html",
        "Page not found | Ganesh Pawase",
        "Return to Ganesh Pawase’s portfolio.",
        subpage(
            "404",
            "Page not found",
            "The page you requested doesn't exist or has moved. You can explore my work from the homepage.",
            '<a class="btn btn-primary" href="/">Return Home</a>',
            "/",
            "Return home",
        ),
        "",
    )

    crawl_files(output, paths, preview)


def copy_active_assets(output):
    """Copy only active public assets into dist/ so legacy multi-MB files stay out of production."""
    target_assets = output / "assets"
    if target_assets.exists():
        shutil.rmtree(target_assets)

    active_dirs = [
        "assets/css/tokens.css",
        "assets/css/base.css",
        "assets/css/components.css",
        "assets/css/sections.css",
        "assets/js/theme.js",
        "assets/js/motion.js",
        "assets/js/hero-scene.js",
        "assets/js/portfolio.js",
        "assets/js/analytics.js",
        "assets/vendor",
        "assets/fonts",
        "assets/images/icons.svg",
        "assets/images/icons",
        "assets/images/brands",
        "assets/images/concepts",
        "assets/images/blogs",
        "assets/images/previews",
        "assets/images/gp.svg",
        "assets/images/gp-32.png",
        "assets/images/gp-180.png",
        "assets/images/favicon.png",
        "assets/images/ganesh-pawase.png",
        "assets/images/hero.jpg",
        "assets/images/og-image.png",
        "assets/images/Ganesh Pawase Full-Stack Dev Resume.pdf",
    ]
    for rel in active_dirs:
        src = ROOT / rel
        if not src.exists():
            continue
        dst = output / rel
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)


def publish():
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    copy_active_assets(output)
    for source in [*ROOT.glob("google*.html"), ROOT / "skills.json", ROOT / "projects/projects.json"]:
        target = output / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    preview = os.environ.get("CONTEXT", "production") != "production"
    ga_id = ""
    if os.environ.get("CONTEXT") == "production":
        ga_id = os.environ.get("GA4_MEASUREMENT_ID", "G-Z86ESBP28P").strip()
        if ga_id and not re.fullmatch(r"G-[A-Z0-9]+", ga_id):
            raise ValueError("GA4_MEASUREMENT_ID must be a GA4 web measurement ID")
    build(output, preview, ga_id)
    from validate_seo import validate
    validate(output, preview)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true", help="build and validate Netlify's dist directory")
    if parser.parse_args().publish:
        publish()
    else:
        build(ROOT)
