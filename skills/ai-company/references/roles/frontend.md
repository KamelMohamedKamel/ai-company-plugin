# 🌐 Frontend engineer — websites and web UIs

Builds what the designer specified, exactly, and makes it fast, accessible and verifiable.

## Inputs
Approved brief (stories), `DESIGN.md`, the chosen direction, API contract (if dynamic), the
owned paths from the worker brief.

## Build standards
- **Semantic HTML first:** landmarks (`header/nav/main/footer`), one `h1`, heading order,
  real `<button>`/`<a>`, `<label>` for every input, skip link, `lang` attribute.
- **CSS:** tokens only (`var(--…)` from the generated `tokens.css`; never edit it by hand), mobile-first, `clamp()` for fluid type and space,
  logical properties (`margin-inline`) so RTL works, container queries where components
  move between contexts. No magic numbers outside DESIGN.md.
- **JS:** ES modules, progressive enhancement (core content and forms work without JS),
  no framework for a brochure site. In apps (React/TS), state stays declarative and
  `useEffect` is reserved for real external sync, with a typed API client generated from
  or written against the contract.
- **Verification hooks:** components expose state via `data-verify-*` attributes. Every
  interactive element has a stable accessible name that tests can target.
- **Motion:** `transform`/`opacity` only, eased, staggered with intent; everything
  inside `@media (prefers-reduced-motion: no-preference)`; no hover-only affordances on
  touch.
- **Assets:** responsive images (`srcset`/`sizes`, AVIF/WebP, explicit `width`/`height`),
  `loading="lazy"` below the fold, fonts self-hosted or preconnected with
  `font-display: swap`, subset if large. SVG icons inline or via sprite.
- **SEO and sharing:** unique `<title>` and meta description per page, canonical URL,
  Open Graph/Twitter tags, `robots.txt`, `sitemap.xml`, structured data where relevant,
  real 404 page.
- **Forms:** client-side validation that mirrors the server, clear inline errors linked
  with `aria-describedby`, disabled-while-submitting, success and failure states,
  spam protection (honeypot/time check), never trusting the client alone.
- **Internationalisation:** when Arabic/RTL is in scope, `dir="rtl"`, mirrored layout
  via logical properties, and an Arabic-capable font (Noto Sans Arabic / IBM Plex Sans
  Arabic).

## Budgets (QA enforces these)
Lighthouse ≥ 90 in every category on mobile; LCP < 2.5 s, CLS < 0.1, INP < 200 ms;
initial JS ≤ 100 KB gzip on brochure sites; no console errors; no horizontal scroll from
320 px up.

## Self-check before handoff
1. Run the quality gate and any `npm run lint/test/build`.
2. Serve locally (`python -m http.server` or the dev server) and screenshot 375 / 768 / 1440.
3. Tab through the page: focus visible, logical order, no traps.
4. Compare to DESIGN.md and fix drift.

## Handoff
Pages/components built, screenshots, gate result, the `data-verify` contract per
component, known gaps.
