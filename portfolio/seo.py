"""Metadata and crawl files for the portfolio's directory routes."""
from html import escape
import json
from xml.etree import ElementTree as ET

ORIGIN = "https://ganesh-pawase.netlify.app"
HOME = ORIGIN + "/"
IMAGE = HOME + "assets/images/og-image.png"
IMAGE_ALT = "Ganesh Pawase — Software Developer Portfolio"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"


def social_meta(url, title, description):
    homepage = url == HOME
    og = {
        "type": "website", "site_name": "Ganesh Pawase", "locale": "en_IN",
        "title": "Ganesh Pawase | Full-Stack Software Developer" if homepage else title,
        "description": ("Explore my software development, ERPNext, Frappe, AI and automation projects."
                        if homepage else description),
        "url": url, "image": IMAGE, "image:type": "image/png",
        "image:width": "1200", "image:height": "630", "image:alt": IMAGE_ALT,
    }
    twitter = {
        "card": "summary_large_image",
        "title": "Ganesh Pawase | Software Developer" if homepage else title,
        "description": ("Full-Stack Development, ERPNext, Frappe, AI and Automation."
                        if homepage else description),
        "image": IMAGE, "image:alt": IMAGE_ALT,
    }
    tags = [f'<link rel="canonical" href="{escape(url)}">']
    tags.extend(f'<meta property="og:{key}" content="{escape(value)}">' for key, value in og.items())
    tags.extend(f'<meta name="twitter:{key}" content="{escape(value)}">' for key, value in twitter.items())
    return "\n  ".join(tags)


def _skill_names(skills):
    """Flatten either categorized skill objects or legacy tuples into unique names."""
    names = []
    for entry in skills:
        if isinstance(entry, dict) and "items" in entry:
            for item in entry["items"]:
                if item["name"] not in names:
                    names.append(item["name"])
        elif isinstance(entry, (list, tuple)) and len(entry) >= 2:
            if entry[1] not in names:
                names.append(entry[1])
    return names


def schema(url, title, skills):
    site_id, person_id = HOME + "#website", HOME + "#person"
    if url == HOME:
        person = {
            "@type": "Person", "@id": person_id, "name": "Ganesh Pawase", "url": HOME,
            "jobTitle": "Full-Stack Software Developer", "image": HOME + "assets/images/hero.jpg",
            "description": "Software developer specializing in full-stack development, ERPNext, Frappe, Python, AI and business process automation.",
            "worksFor": {"@type": "Organization", "name": "Neptron Technologies"},
            "sameAs": ["https://github.com/ganeshpawase95", "https://www.linkedin.com/in/ganeshpawase/",
                       "https://dev.to/ganeshpawase95"],
            "knowsAbout": _skill_names(skills),
        }
        graph = [
            {"@type": "WebSite", "@id": site_id, "url": HOME, "name": "Ganesh Pawase",
             "alternateName": IMAGE_ALT, "publisher": {"@id": person_id}},
            {"@type": "ProfilePage", "@id": HOME + "#profile", "url": HOME,
             "name": IMAGE_ALT, "isPartOf": {"@id": site_id}, "mainEntity": person},
        ]
    else:
        trail = [("Home", HOME)]
        if url.startswith(HOME + "projects/") and url != HOME + "projects/":
            trail.append(("Projects", HOME + "projects/"))
        trail.append((title.split(" | ")[0], url))
        graph = [
            {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title,
             "isPartOf": {"@id": site_id}, "author": {"@id": person_id}, "breadcrumb": {"@id": url + "#breadcrumbs"}},
            {"@type": "BreadcrumbList", "@id": url + "#breadcrumbs", "itemListElement": [
                {"@type": "ListItem", "position": i, "name": name, "item": link}
                for i, (name, link) in enumerate(trail, 1)]},
        ]
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return '<script type="application/ld+json">' + data.replace("<", "\\u003c") + "</script>"


def crawl_files(output, paths, preview):
    ET.register_namespace("", SITEMAP_NS)
    root = ET.Element(f"{{{SITEMAP_NS}}}urlset")
    redirects = []
    for path in paths:
        route = "/" + path.removesuffix("index.html")
        entry = ET.SubElement(root, f"{{{SITEMAP_NS}}}url")
        ET.SubElement(entry, f"{{{SITEMAP_NS}}}loc").text = ORIGIN + route
        redirects.append(f"/{path}  {route}  301!")
    ET.indent(root)
    ET.ElementTree(root).write(output / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    (output / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {HOME}sitemap.xml\n", encoding="utf-8")
    (output / "_redirects").write_text("\n".join(redirects) + "\n", encoding="utf-8")
    rules = ["/*"] if preview else ["/404.html", *("/" + f.name for f in sorted(output.glob("google*.html")))]
    (output / "_headers").write_text("".join(path + "\n  X-Robots-Tag: noindex\n" for path in rules), encoding="utf-8")
