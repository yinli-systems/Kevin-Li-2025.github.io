# Yin Li — research engineering portfolio

[![Site checks](https://github.com/yinli-systems/Kevin-Li-2025.github.io/actions/workflows/site.yml/badge.svg)](https://github.com/yinli-systems/Kevin-Li-2025.github.io/actions/workflows/site.yml)

Source for Yin Li's static research-engineering portfolio, published at
[yinli-systems.github.io/Kevin-Li-2025.github.io](https://yinli-systems.github.io/Kevin-Li-2025.github.io/).
The site connects LLM systems, executable evaluation, post-training, retrieval,
and upstream open-source work to concrete repositories and evidence.

## What is here

The portfolio is deliberately dependency-free and has no generated output:

| Path | Role |
| --- | --- |
| `index.html` | Semantic page structure, project summaries, evidence links, and metadata. |
| `styles.css` | Responsive layout and visual system. |
| `scripts/check_site.py` | Deterministic structural, accessibility, JSON-LD, and local-link checks. |
| `.github/workflows/site.yml` | Runs the same site check for every push and pull request. |

## Local preview

```bash
python3 -m http.server 8080
```

Then open <http://localhost:8080>. Because the site uses only relative static
assets, opening `index.html` directly also works.

## Verification

Run the repository's dependency-free check before publishing:

```bash
python3 scripts/check_site.py
git diff --check
```

The checker verifies that local assets exist, fragment links resolve to unique
IDs, images have alternative text, the document has one `<h1>`, core metadata
is present, and embedded JSON-LD parses. External URLs are intentionally not
fetched, so CI stays deterministic; their destinations still need manual review
when portfolio evidence changes.

## Publishing workflow

GitHub Pages serves the `main` branch. A content update should:

1. link each claim to a repository, pull request, issue, or committed artifact;
2. keep project names and the `yinli-systems` account URL current;
3. run `python3 scripts/check_site.py` and preview desktop/mobile layouts;
4. merge only after the site check passes.

## Evidence boundary

This repository is a navigation and presentation layer, not the source of the
benchmark results it describes. A linked project's own artifacts and protocol
define what a result supports. Wording should distinguish model results from
system-level gains, local reproductions from official leaderboards, and merged
upstream work from open reports.

## Roadmap

- Add a scheduled external-link audit with rate limiting and redirect reporting.
- Add a lightweight browser accessibility pass without introducing a build step.
- Keep the project matrix generated only if a checked, human-readable source of
  truth is introduced; until then, explicit HTML makes review straightforward.

## License

MIT. See [LICENSE](LICENSE).
