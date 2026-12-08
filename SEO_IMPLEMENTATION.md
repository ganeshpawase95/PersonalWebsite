# Ganesh Pawase portfolio SEO implementation

Local branch `feature/portfolio-seo` · 8 December 2026 · starting commit `a8417d7`

The release covers the homepage, three listings and eleven existing project details. Netlify builds the public artifact in `dist/`. The live URLs checked during the audit still serve the previous release.

## Starting audit

| Area | Repository and live findings before changes |
| --- | --- |
| Architecture | Dependency-free Python generator, HTML templates and JSON records. Generated documents already contain the headings, project cards, career history and blog summaries. CSS and vanilla JavaScript implement the themes, menu, filters and animations. No SPA router, package build, configured tests, linter or CI workflow was present. |
| Search metadata | The 15 content pages had titles and descriptions, keywords tags, partial social metadata and zero JSON-LD blocks. The generator defaulted to the former hostname and accepted the build environment’s URL. The live homepage also advertised the former hostname as its canonical. The project and experience listings skipped from H1 to H3. |
| Hosting | No checked-in Netlify config, headers or redirects. Production returned 200 for all 15 directory routes and also for `/index.html` and `/projects/index.html`. Requests to `/portfolio/home.html` and `/portfolio/layout.html` returned 200 and exposed template content. HTTP redirected permanently to HTTPS. `/projects` redirected permanently to `/projects/`. |
| Crawl controls | Production returned 404 for `/robots.txt`, `/sitemap.xml`, the requested sharing PNG and an invented path. The existing custom 404 had a noindex meta tag. The production homepage response had no X-Robots-Tag. The Google HTML verification file returned 200. |
| Links and media | The baseline crawl resolved the internal HTML links, image references and fragments of all 16 rendered documents including the error page. Canonical and sharing URLs referenced the obsolete origin. Several screenshot images lacked dimensions. The existing hero had used the genuine portrait in `assets/images/hero.jpg`, which still returned 200. The current homepage hero is a CSS illustration. |
| Content overlap | The homepage summarizes projects, experience and external writing with links to the listings. About, Skills and Contact are homepage sections. Two project records already identify case studies in preparation. The implementation keeps those descriptions and all original routes. |

### Profile verification and discrepancies

- The live GitHub API lists **Neptron Technologies**, Navi Mumbai, Software Developer and the current portfolio URL. The portfolio’s role record lists **Junior Software Engineer**, January 2025–present. The homepage already claims 2+ years of development experience. The site uses the supplied **Full-Stack Software Developer** as the professional description and retains the employment title in the timeline. [GitHub profile data](https://api.github.com/users/ganeshpawase95)
- The repository’s résumé PDF spells the employer **Neptron Technology**, gives the title **Junior Software Developer** and links to the former portfolio URL. It agrees on the email address and GitHub handle. Updating the PDF requires the owner’s preferred résumé wording.
- The live DEV API links the correct portfolio and GitHub handle. Its bio describes an entry-level DevOps engineer. Both the profile and linked Three.js article returned 200. The repository’s JavaScript article has a pending URL. [DEV profile data](https://dev.to/api/users/by_username?url=ganeshpawase95) · [Published Three.js article](https://dev.to/ganeshpawase95/threejs-1b9i)
- The LinkedIn URL matches the repository and GitHub profile link. LinkedIn returned HTTP 999 to automated access, so its current professional details require a signed-in manual check. The location uses the owner-supplied state of Maharashtra. [LinkedIn profile](https://www.linkedin.com/in/ganeshpawase/)
- The skills in the Person record come directly from the visible toolkit. Linux and Nginx in the proposed example have no matching entry in that toolkit.

## Implementation and changed files

| Files | Purpose |
| --- | --- |
| `portfolio/build.py`, `portfolio/seo.py` | Render route-specific HTML, verification, social tags, schema and crawl controls. Build the Netlify publish directory, copy public assets and verification files, then validate. |
| `portfolio/layout.html`, `portfolio/home.html`, `portfolio/verification.html` | Shared head, profile links, homepage introduction, canonical internal links, search verification insertion point and optional analytics control. |
| `projects/projects.json` | Five descriptive search titles and the intrinsic dimensions of five original screenshots. Existing project text and tags are preserved. |
| `index.html`, `projects/index.html`, `experience/index.html`, `blogs/index.html`, the eleven `projects/<slug>/index.html` files listed below, and `404.html` | Updated generated pages. The error page uses absolute navigational and resource paths for nested missing URLs. |
| `netlify.toml`, `_redirects`, `_headers`, `robots.txt`, `sitemap.xml`, `.gitignore` | Explicit build and publish settings, directory index redirects, context-specific indexing and generated-output exclusions. |
| `assets/css/portfolio.css`, `assets/images/previews/*-480.webp` | Responsive WebP candidates for hotel, mentalapp, mentalhealthweb, portfolio-v1 and votingsystem. Original JPEGs continue to serve large slots. Cards reserve their image space, and listing/detail headings retain their visual styling. |
| `assets/images/og-image.png`, `assets/images/gp-32.png`, `assets/images/gp-180.png` | 1200 × 630 branded portrait card, 32px favicon and 180px Apple touch icon, alongside the existing SVG brand. |
| `assets/js/analytics.js`, `portfolio/validate_seo.py`, `SEO_IMPLEMENTATION.md` | Optional consent-based GA4 integration, build validation and release record. |

The default page load uses local assets and self-hosted WOFF2 fonts with swap. The small theme initializer runs inline before paint. The interaction script is deferred. The homepage hero and detail artwork load without lazy loading. The projects listing loads its first two artworks eagerly. Below-the-fold thumbnails use responsive sources and lazy loading. The five 480px WebPs total 52,190 bytes, compared with 430,934 bytes for the five original JPEGs. Actual transfer depends on viewport and pixel density. The existing reduced-motion styles and keyboard controls remain available.

### Structured data

The homepage publishes a `WebSite` with ID `/#website` and a `ProfilePage` with ID `/#profile`. Its main entity is the `Person` at `/#person`, with the portrait, current employer, three public profiles and visible skills. All identifiers resolve against the fixed production origin. Each listing and project detail has a `WebPage` referring to the same website and person, plus an ordered `BreadcrumbList`. Project details include the Projects collection as their parent. The blog listing links to external writing, so the graph contains no hosted article or publication-date claims.

## Page metadata and sitemap inventory

Each path below resolves against `https://ganesh-pawase.netlify.app` and appears once in the sitemap. Each page has one title, description and canonical, plus Open Graph and Twitter metadata. The homepage uses the supplied social copy. Other pages use their own title and description for both cards. Only the 15 canonical content URLs appear in the sitemap. Dates were omitted because the repository does not maintain meaningful per-page modification dates.

| Canonical path | Title | Description |
| --- | --- | --- |
| `/blogs/` | Technical Blogs & Articles \| Ganesh Pawase | Read Ganesh Pawase’s beginner notes on JavaScript fundamentals and creating 3D browser graphics with Three.js scenes, cameras and meshes. |
| `/experience/` | Professional Experience \| Ganesh Pawase | Follow Ganesh Pawase’s career from web development internships and full-stack development at Nebula Technology to software engineering at Neptron Technologies. |
| `/` | Ganesh Pawase \| Full-Stack Developer, ERP & AI Automation | Ganesh Pawase is a Full-Stack Software Developer with 2+ years of experience in Angular, ASP.NET Core, ERPNext, Frappe, Python and AI automation. |
| `/projects/ai-item-classification/` | AI-Based Item Classification \| Ganesh Pawase | This machine learning project uses two physical features, size and shape, to classify items into groups. |
| `/projects/browser-calling-chat/` | WebRTC Browser Calling & Chat Application \| Ganesh Pawase | Make voice calls and exchange text messages in the same browser application, with WebRTC handling real-time voice communication. |
| `/projects/company-research-automation/` | Company Research Automation Tool \| Ganesh Pawase | An Excel automation workflow takes a list of companies, researches each one through browser searches and returns the findings in a structured spreadsheet. |
| `/projects/election-fulcrum/` | Election Fulcrum – Online Election Management System \| Ganesh Pawase | An online election system for candidate registration, document verification and election administration. |
| `/projects/erpnext-frappe-solutions/` | ERPNext & Frappe Application Development \| Ganesh Pawase | An upcoming case study on ERPNext implementation and customization, with a focus on how Frappe applications support business workflows. |
| `/projects/hotel-management/` | Hotel Management System \| Ganesh Pawase | A hotel management system that connects guest check-in, check-out and room assignments at the front desk with room-status updates for housekeeping. |
| `/projects/` | Software & AI Projects \| Ganesh Pawase | Browse Ganesh Pawase’s software portfolio, including a WebRTC calling app, Excel research automation, ERPNext and Frappe work, and election management software. |
| `/projects/mental-health-app/` | Children’s Mental Health Application \| Ganesh Pawase | A children’s mental health web application that organizes self-reported questionnaire responses about anxiety, depression and stress by topic. |
| `/projects/mental-health-awareness/` | Children’s Mental Health Website \| Ganesh Pawase | An educational website about children’s mental health that brings introductory reading, yoga tips and wellbeing videos together in one place. |
| `/projects/naukri-resume-automation/` | Naukri Resume Download Automation \| Ganesh Pawase | A browser automation project for recruiters who use Naukri to retrieve résumés through their authorized accounts. |
| `/projects/personal-portfolio/` | Personal Portfolio \| Ganesh Pawase | An earlier version of my developer portfolio built with HTML, CSS and JavaScript to showcase project previews, technical skills and career experience. |
| `/projects/real-estate-crm/` | Real Estate CRM \| Ganesh Pawase | A planned case study exploring customer relationship management in real estate, with a focus on CRM workflows and integrations. |

## Search Console verification

1. Add the URL-prefix property `https://ganesh-pawase.netlify.app/` in Search Console. Select the HTML tag method and copy the full tag Google issues.
2. Paste it beneath the comment in `portfolio/verification.html`. The generator includes this fragment only inside the homepage head. Keep existing ownership tags in this file across rebuilds. Google’s existing verification document, `google200fda22dc5dbffa.html`, is copied byte-for-byte.
3. Regenerate and review the homepage source. After the approved release, confirm the tag in the live source, click **Verify**, submit `sitemap.xml` and use URL Inspection on the homepage and a project. [Google ownership verification](https://support.google.com/webmasters/answer/9008080)

## Build and Netlify release

Run from the repository root with Python 3.10 or newer. The Netlify config selects Python 3.12.

```sh
python portfolio/build.py
python portfolio/build.py --publish
python -m http.server 8000 --directory dist
```

The first command refreshes checked-in pages and production crawl files. The second builds and validates the publish directory. Use a clean generated `dist/` for a release. Netlify’s build command is `python portfolio/build.py --publish`, base is the repository root and publish directory is `dist`. Assets, the résumé, ownership documents and legacy data files are copied. Source templates, build scripts, review screenshots and this report are outside the publish directory.

Netlify serves static directory indexes and its custom 404. Generated forced 301 rules handle every actual `index.html` alias. Pretty URLs handles directory slash normalization on the CDN. The generator fixes the canonical origin to HTTPS independently of build or preview hostnames. Production applies noindex headers only to the verification document and direct error page. Non-production build contexts apply site-wide noindex headers and page-level noindex. Crawlers can fetch assets and read those directives. [Netlify redirect options](https://docs.netlify.com/manage/routing/redirects/redirect-options/) · [Netlify deploy contexts](https://docs.netlify.com/deploy/deploy-overview/)

After approval, review the branch, publish to the existing **ganesh-pawase** site and verify these actual CDN responses before submitting the sitemap.

| Request | Expected production response |
| --- | --- |
| `http://ganesh-pawase.netlify.app/` | Permanent HTTPS redirect |
| `/projects`, `/projects/index.html` | Permanent redirect to `/projects/` |
| `/projects/` and every sitemap URL | 200 HTML, correct self-canonical, indexable robots and headers |
| `/sitemap.xml`, `/robots.txt`, `/assets/images/og-image.png` | 200 XML, plain text and PNG respectively |
| `/google200fda22dc5dbffa.html` | 200 with the original verification text |
| An unknown HTML or resource path, `/portfolio/layout.html` | HTTP 404 |
| A preview homepage | Noindex response header and HTML directive |

### Former domain

The former homepage returned HTTP 404. Public responses do not establish account ownership. If the owner confirms control of a separate **ganeshpawaseportfolio** site and approves migration, deploy the following rule **on that old site only**. Preserve direct mappings for any old pages whose paths changed by putting those rules first.

```text
/*  https://ganesh-pawase.netlify.app/:splat  301!
```

Check representative old paths and query strings, verify both properties in Search Console and use Change of Address where eligible. Keep permanent redirects available for at least a year. The branch contains no active old-domain forwarding rule. [Google site move guidance](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes)

## Optional Google Analytics 4

GA4 is off by default. Once the owner supplies a real web-stream measurement ID, set `GA4_MEASUREMENT_ID` in the Netlify **production build environment** and rebuild. Only configured production pages load the small local analytics script. A visitor can opt in using **Allow Google Analytics** in the footer. Only then does the script fetch Google’s tag and initialize page views. **Turn off Google Analytics** revokes the local preference and reloads the page. Preview builds suppress the integration.

Before enabling it, publish a privacy notice explaining the purpose, Google as recipient, cookie use, retention and withdrawal. Review the GA property’s retention and regional consent settings. Withdrawal stops future collection by this integration. Previously collected events and existing Google cookies have their own retention periods. Measurement receipt in GA DebugView requires a real stream and an opted-in test visit.

## Validation results

- Both generator entry points succeeded. Production, Deploy Preview and branch-deploy builds passed the static validator. It checks all canonical URLs, titles, descriptions, social image, JSON-LD syntax and types, robots, sitemap membership, redirect rules, image dimensions/alt attributes, resource paths and local fragments.
- Offline Netlify Dev 27.23.1 returned 200 for all 15 canonical URLs, 301 with the expected destination for all 15 explicit index aliases, and the custom HTML with status 404 for missing page and asset requests. Sitemap, robots, PNG and verification bytes were served with their proper types. The local CLI answered bare `/projects` with 200. The production CDN baseline redirected it to `/projects/` with 301. Recheck CDN normalization after release.
- Playwright Chromium loaded all 15 pages at 320, 390 and 1440 CSS pixels without horizontal overflow or observed request/script errors. Both themes and persistence, mobile menu and Escape, and project filters passed. With JavaScript off, all eleven project overviews and all eleven homepage project cards were visible.
- The original eleven project records, five experience records, toolkit and two blog records retain their previous content. The verification file matches its source bytes. The previous staging area contained a single whitespace edit in the Election Fulcrum page.
- Python compilation and Node syntax checks passed for the generator/validator and active scripts. An isolated script test also exercised analytics opt-in, withdrawal and preference storage without a network request. The starting repository had no standalone test or lint command.

### Lighthouse mobile

Local Lighthouse 13.6.0, default simulated mobile throttling, Chrome, a static HTTP server over loopback and the final production artifact. Each row is one run for that route.

| Route | SEO | Performance | LCP | CLS | Total blocking time |
| --- | ---: | ---: | ---: | ---: | ---: |
| `/` | 100 | 98 | 0.9 s | 0 | 160 ms |
| `/projects/` | 100 | 99 | 2.0 s | 0 | 0 ms |
| `/projects/election-fulcrum/` | 100 | 100 | 1.7 s | 0.018 | 0 ms |

Field INP and production 75th-percentile Core Web Vitals remain unmeasured. After release, use Search Console or CrUX when traffic is sufficient. The live CDN, social scraper caches, Google’s selected canonical and indexing status also require post-release checks.

## Outstanding owner decisions

Approve the production release, provide the Search Console tag, and supply a GA4 measurement ID only if analytics is wanted. Confirm the résumé’s employer/title and website, review the DEV bio, verify LinkedIn manually and supply the missing JavaScript article URL when published. Old-domain control and any migration require separate confirmation.
