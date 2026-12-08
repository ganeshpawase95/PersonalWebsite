"""Validate the final Netlify artifact using only Python's standard library."""
from collections import defaultdict
from html.parser import HTMLParser
import json
from pathlib import Path
import struct
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

from seo import HOME, IMAGE, ORIGIN, SITEMAP_NS


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = defaultdict(list)
        self.meta = defaultdict(list)
        self.links = []
        self.ids = set()
        self.title = ""
        self.schemas = []
        self.capture = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags[tag].append(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])
        for candidate in attrs.get("srcset", "").split(","):
            if candidate.strip():
                self.links.append(candidate.split()[0])
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            self.meta[key].append(attrs.get("content", ""))
        if tag == "title" or (tag == "script" and attrs.get("type") == "application/ld+json"):
            self.capture = tag

    def handle_endtag(self, tag):
        if tag == self.capture:
            self.capture = None

    def handle_data(self, data):
        if self.capture == "title":
            self.title += data
        elif self.capture == "script":
            self.schemas.append(json.loads(data))


def validate(output, preview=False):
    def require(ok, message):
        if not ok:
            raise ValueError(message)

    documents = {}
    for path in sorted(output.rglob("index.html")):
        route = "/" + path.relative_to(output).as_posix().removesuffix("index.html")
        documents[route] = Document(path)
    documents["/404.html"] = Document(output / "404.html")
    titles, descriptions, urls = set(), set(), set()
    for route, doc in documents.items():
        def check(ok, message):
            require(ok, f"{route} {message}")

        error = route == "/404.html"
        check(len(doc.tags["title"]) == 1 and doc.title and doc.title not in titles, "invalid or duplicate title")
        titles.add(doc.title)
        desc = doc.meta["description"]
        check(len(desc) == 1 and desc[0] and desc[0] not in descriptions, "invalid or duplicate description")
        descriptions.add(desc[0])
        check(len(doc.tags["h1"]) == 1 and doc.tags["html"][0].get("lang") == "en", "check H1 and language")
        check(not doc.meta["keywords"], "obsolete keywords")
        expected = "noindex, follow" if preview or error else "index, follow, max-image-preview:large"
        check(doc.meta["robots"] == [expected], "unexpected robots directive")
        if not error:
            url = ORIGIN + route
            urls.add(url)
            canonicals = [a.get("href") for a in doc.tags["link"] if a.get("rel") == "canonical"]
            check(canonicals == [url] and doc.meta["og:url"] == [url], "canonical mismatch")
            for key in ("og:title", "og:description", "twitter:title", "twitter:description"):
                check(len(doc.meta[key]) == 1 and doc.meta[key][0], f"missing or duplicate {key}")
            check(doc.meta["og:image"] == doc.meta["twitter:image"] == [IMAGE], "social image mismatch")
            types = {node["@type"] for data in doc.schemas for node in data["@graph"]}
            check(types == ({"ProfilePage", "WebSite"} if route == "/" else {"WebPage", "BreadcrumbList"}),
                  "unexpected structured data")
        for img in doc.tags["img"]:
            check(all(key in img for key in ("alt", "width", "height")), f"image attributes {img.get('src')}")
        for link in doc.links:
            target = urlsplit(urljoin(ORIGIN + route, link))
            if target.netloc != urlsplit(HOME).netloc:
                continue
            dest = unquote(target.path)
            if dest in documents:
                check(not target.fragment or unquote(target.fragment) in documents[dest].ids,
                      f"missing anchor {link}")
            else:
                check(not dest.endswith("/index.html"), f"link to redirect {link}")
                check((output / dest.lstrip("/")).is_file(), f"missing file {link}")

    sitemap = ET.parse(output / "sitemap.xml").getroot()
    require(sitemap.tag == f"{{{SITEMAP_NS}}}urlset", "sitemap namespace")
    locations = sitemap.findall(f"{{{SITEMAP_NS}}}url/{{{SITEMAP_NS}}}loc")
    require(len(locations) == len(urls) and {e.text for e in locations} == urls, "sitemap coverage")
    rules = (output / "_redirects").read_text().splitlines()
    require({tuple(line.split()) for line in rules} ==
            {(route + "index.html", route, "301!") for route in documents if route != "/404.html"},
            "index.html redirect coverage")
    require((output / "robots.txt").read_text().splitlines() ==
            ["User-agent: *", "Allow: /", "", f"Sitemap: {HOME}sitemap.xml"], "robots.txt mismatch")
    headers = (output / "_headers").read_text()
    require(("/*\n  X-Robots-Tag: noindex" in headers) == preview, "wrong context headers")
    png = (output / urlsplit(IMAGE).path[1:]).read_bytes()
    require(png.startswith(b"\x89PNG\r\n\x1a\n") and struct.unpack(">II", png[16:24]) == (1200, 630),
            "invalid sharing image")
    print(f"Validated {len(urls)} canonical routes, custom 404, metadata, schema, local links, images and crawl files.")
