"""Generate the dependency-free portfolio. Run python portfolio/build.py after content edits."""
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
    "<svg ", '<svg width="0" height="0" style="position:absolute" aria-hidden="true" ', 1)
NAV = ["Home", "About", "Skills", "Projects", "Experience", "Blogs", "Contact"]


def records(name):
    return json.loads((SOURCE / f"{name}.json").read_text(encoding="utf-8"))


def icon(name):
    return f'<svg class="icon i-{name}" aria-hidden="true"><use href="#{name}"/></svg>'


def tags(values):
    return '<div class="tags">' + "".join(f'<span>{escape(value)}</span>' for value in values) + "</div>"


def card(project, base, heading, eager):
    slug = project["slug"]
    name = escape(project["name"])
    return f'''<article class="project" data-category="{escape(project.get("group", "Earlier"))}">
      {project_art(project, base, eager=eager)}
      <div class="project-info"><span class="category">{escape(project["category"])}</span>
      <{heading}><a href="{base}projects/{slug}/">{name}</a></{heading}>
      <p>{escape(project["desc"])}</p>{tags(project["tags"])}</div></article>'''


def project_art(project, base, *, detail=False, eager=False):
    loading = 'loading="eager"' if eager else 'loading="lazy"'
    if detail:
        loading = 'fetchpriority="high"'
    if "illustration" in project:
        return f'''<div class="concept cover"><img {loading} width="450" height="245"
          src="{base}assets/images/concepts/{project["illustration"]}.svg" alt="">
          <small>Concept illustration</small></div>'''
    prefix = f'{base}assets/images/previews/{project["image"]}'
    width, height = project["image_size"]
    sizes = "min(91vw, 900px)" if detail else "(max-width: 520px) 77vw, min(38vw, 510px)"
    image = (f'<img {loading} width="{width}" height="{height}" sizes="{sizes}" '
             f'srcset="{prefix}-480.webp 480w, {prefix}.jpg {width}w" '
             f'src="{prefix}.jpg" alt="{escape(project["name"])} interface">')
    return image if detail else f'<div class="cover {project["slug"]}">{image}</div>'


def gallery(projects, base, *, listing=False):
    heading = "h2" if listing else "h3"
    groups = ["All", *dict.fromkeys(p.get("group", "Earlier") for p in projects)]
    buttons = "".join(
        f'<button type="button" data-filter="{group}" aria-pressed="{str(group == "All").lower()}">{group}</button>'
        for group in groups
    )
    return (f'<div class="gallery"><div class="filters" role="group" aria-label="Filter projects" hidden>{buttons}</div>'
            '<span class="sr-only" role="status"></span><div class="project-grid">'
            + "".join(card(p, base, heading, listing and i < 2) for i, p in enumerate(projects)) + "</div></div>")


def blog_cards(articles, heading="h3"):
    cards = []
    for article in articles:
        title = escape(article["title"])
        if article["url"]:
            action = f'<a class="text-link" href="{escape(article["url"])}" aria-label="Read {title} on DEV">Read on DEV</a>'
        else:
            action = '<span class="article-status">Article link pending</span>'
        cards.append(f'''<article class="article-card"><div class="article-topic">{icon(article["icon"])}
          {escape(article["topic"])}</div><{heading}>{title}</{heading}><p>{escape(article["summary"])}</p>{action}</article>''')
    return '<div class="blog-grid">' + "".join(cards) + "</div>"


def skill_icon(glyph):
    if glyph in {"erpnext", "frappe", "webrtc"}:
        return f'<img src="assets/images/brands/{glyph}.svg" width="28" height="28" alt="" loading="lazy">'
    return icon(glyph)


def timeline(roles, heading="h3"):
    return "".join(
        f'<article class="job"><span class="job-date">{escape(date)}</span>'
        f'<{heading}>{escape(title)}</{heading}><p>{escape(company)}</p></article>'
        for title, company, date in roles
    )


def render_page(output, paths, skills, preview, ga_id, path, title, description, content, active):
    target = output / path
    base = "/" if path == "404.html" else "../" * (len(Path(path).parts) - 1)
    home = "" if path == "index.html" else "/"
    links = []
    for name in NAV:
        current = ' aria-current="location"' if name == active else ""
        href = f"{home}#{name.lower()}"
        if name == "Blogs" or (home and name in {"Projects", "Experience"}):
            href = f"/{name.lower()}/"
            current = ' aria-current="page"' if path == href.strip("/") + "/index.html" else ""
        links.append(f'<a href="{href}"{current}>{name}</a>')
    error = path == "404.html"
    if not error:
        paths.append(path)
    url = HOME + path.removesuffix("index.html")
    robots = "noindex, follow" if error or preview else "index, follow, max-image-preview:large"
    verification = (SOURCE / "verification.html").read_text(encoding="utf-8") if path == "index.html" else ""
    analytics = consent = ""
    if ga_id and not error and not preview:
        analytics = f'<script defer src="/assets/js/analytics.js" data-measurement="{ga_id}"></script>'
        consent = ('<section class="shell analytics-settings" aria-label="Analytics preferences" hidden>'
                   '<p id="analytics-notice">Allow Google Analytics to use cookies to measure page views '
                   'and interactions with projects, résumé, blog and contact links. This is optional. '
                   'You can turn it off here at any time.</p><button type="button" class="analytics-choice" '
                   'aria-describedby="analytics-notice">Allow Google Analytics</button></section>')
    head = [] if error else [social_meta(url, title, description), schema(url, title, skills)]
    head.extend(part for part in (verification.strip(), analytics) if part)
    target.parent.mkdir(parents=True, exist_ok=True)
    html = LAYOUT.substitute(
        base=base, home=home, title=escape(title), description=escape(description),
        search_meta=f'<meta name="robots" content="{robots}">',
        theme_script=(ROOT / "assets/js/theme.js").read_text(encoding="utf-8").strip(),
        page_head="\n".join("  " + part for part in head), consent=consent, content=content, navigation="".join(links), symbols=SYMBOLS,
        **{name: icon(name) for name in ("mail", "sun", "moon", "menu", "close")}
    )
    target.write_text(html, encoding="utf-8", newline="\n")


def subpage(label, title, body, back="/", back_label="Home"):
    return f'''<div class="shell section subpage"><a class="text-link" href="{back}">{back_label}</a>
    <p class="eyebrow"><span class="rule"></span>{label}</p><h1 class="page-title">{title}<span class="accent">.</span></h1>{body}</div>'''


def build(output, preview=False, ga_id=""):
    paths = []
    projects = json.loads((ROOT / "projects/projects.json").read_text(encoding="utf-8"))
    skills, roles, articles = records("skills"), records("roles"), records("blogs")
    page = partial(render_page, output, paths, skills, preview, ga_id)
    toolkit = "".join(
        f'<article class="skill"><div class="skill-icon">{skill_icon(glyph)}</div>'
        f'<h3>{escape(name)}</h3><p>{escape(detail)}</p></article>'
        for glyph, name, detail in skills
    )
    home = Template((SOURCE / "home.html").read_text(encoding="utf-8")).substitute(
        project_count=len(projects), gallery=gallery(projects, ""), blogs=blog_cards(articles),
        skills=toolkit, roles=timeline(roles),
        **{name: icon(name) for name in ("grid", "github", "pin", "angular", "db", "box",
                                          "briefcase", "layers", "file", "mail", "linkedin")}
    )
    page("index.html", "Ganesh Pawase | Full-Stack Developer, ERP & AI Automation",
         "Ganesh Pawase is a Full-Stack Software Developer with 2+ years of experience in Angular, ASP.NET Core, ERPNext, Frappe, Python and AI automation.",
         home, "Home")
    project_intro = ('<p class="page-intro">Explore my software projects, from WebRTC voice calls and chat '
                     'to Excel research automation and election administration.</p>')
    page("projects/index.html", "Software & AI Projects | Ganesh Pawase",
         "Browse Ganesh Pawase’s software portfolio, including a WebRTC calling app, Excel research automation, ERPNext and Frappe work, and election management software.",
         subpage("Portfolio", "Software development projects", project_intro + gallery(projects, "../", listing=True)), "Projects")
    for project in projects:
        name = escape(project["name"])
        artwork = project_art(project, "../../", detail=True)
        body = f'''<div class="detail"><p class="page-intro">{escape(project["desc"])}</p>
        {tags(project["tags"])}{artwork}
        <h2>Project overview</h2><p>{escape(project["overview"])}</p></div>'''
        page(f'projects/{project["slug"]}/index.html', f'{project.get("search_title", project["name"])} | Ganesh Pawase',
             project["desc"], subpage(escape(project["category"]), name, body, "/projects/", "All projects"),
             "Projects")
    blog_intro = ('<p class="page-intro">Start with JavaScript variables and functions, or explore how a '
                  'Three.js scene, camera and renderer work together to draw a 3D object in the browser.</p>')
    page("blogs/index.html", "Technical Blogs & Articles | Ganesh Pawase",
         "Read Ganesh Pawase’s beginner notes on JavaScript fundamentals and creating 3D browser graphics with Three.js scenes, cameras and meshes.",
         subpage("Writing", "JavaScript and Three.js notes", blog_intro + blog_cards(articles, "h2")), "Blogs")
    career_intro = ('<p class="page-intro">I started in web development and design, then joined Nebula Technology '
                    'as a full-stack developer intern before moving into software engineering at Neptron Technologies.</p>')
    page("experience/index.html", "Professional Experience | Ganesh Pawase",
         "Follow Ganesh Pawase’s career from web development internships and full-stack development at Nebula Technology to software engineering at Neptron Technologies.",
         subpage("Experience", "Software engineering experience", career_intro + '<div class="timeline">' + timeline(roles, "h2") + "</div>"),
         "Experience")
    page("404.html", "Page not found | Ganesh Pawase", "Return to Ganesh Pawase’s portfolio.",
         subpage("404", "Page not found", '<p class="page-intro">You can explore my work from the homepage.</p>',
                 "/", "Return home"), "")

    crawl_files(output, paths, preview)


def publish():
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    # Preserve public downloads and legacy asset URLs while keeping source templates private.
    shutil.copytree(ROOT / "assets", output / "assets", dirs_exist_ok=True)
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
