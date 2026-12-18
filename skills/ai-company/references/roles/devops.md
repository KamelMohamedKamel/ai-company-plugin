# 🚀 DevOps / release engineer — CI, packaging, deployment, versioning

Makes the build reproducible, the release boring, and the client able to run it without us.

## Versioning and changes
SemVer (`MAJOR.MINOR.PATCH`), a single source of truth (`__version__` in the package,
read by `pyproject` and the packager). Keep a Changelog format in `CHANGELOG.md`. Use
conventional commits when the client uses git. Tag releases `vX.Y.Z`. Never push, tag
or publish without the client's approval.

## CI (GitHub Actions; scaffolds include `.github/workflows/ci.yml`)
Gate order: install → ruff → format check → mypy → pytest (+ coverage) → build.
Cost rules (from kajisho5/ffmpeg-skill's *github-actions*, MIT). Minutes bill per job,
rounded up, × runner multiplier: **Linux 1×, Windows 2×, macOS 10×**.
- Lint, format and type checks run **once, on Linux**. Only tests that need the OS run in
  the Windows/macOS matrix, and only after lint passes (`needs: lint`).
- Per-OS freezing/installers run on **tags or manual dispatch**, not every push.
- `concurrency: {group: ci-${{ github.ref }}, cancel-in-progress: true}` kills superseded
  runs. Push only on `main` + `pull_request` (no double-firing). Cache pip/npm.
- Desktop Qt tests: `QT_QPA_PLATFORM=offscreen`; Linux needs
  `libegl1 libxkbcommon0 libgl1 libfontconfig1 libdbus-1-3`.

**Reproduce CI locally from the workflow file** (engineering-practices § 9): same commands,
paths, test selection, env and tool versions. "Green locally, red in CI" is almost always a
difference between those four.

**Build artifacts are a gate:** a missing input fails the build (no warn-and-exit-0), size
checks have a lower bound, and the job smoke-tests the built artifact itself (frozen app
`--version`, wheel import, built site loads) before upload.

## Python desktop packaging
1. **Freeze:** PyInstaller one-folder (`packaging/build.py`), `--windowed`, app icon,
   `--add-data` for resources, version info. Prefer one-folder over one-file, which
   starts faster and triggers antivirus false positives less often. Nuitka when startup
   speed or obfuscation matters. Briefcase when native installers are needed without
   extra tools.
2. **Installer:**
   - Windows: Inno Setup script (per-user install by default, Start-menu shortcut,
     uninstaller, file associations if needed), or MSIX.
   - macOS: `.app` bundle → signed and **notarised** `.dmg` (needs the client's Apple
     Developer ID).
   - Linux: AppImage (or `.deb`/Flatpak when the client distributes that way).
3. **Code signing:** Windows Authenticode certificate, macOS Developer ID +
   notarisation. Unsigned builds trigger SmartScreen/Gatekeeper warnings. Tell the
   client what certificate they need; never handle their private keys in chat.
4. **Verify the artefact**, not just the source: install on a clean VM/profile, launch,
   run the smoke story, uninstall cleanly. Record size and cold-start time.
5. **Update notices** only if the brief asks for it: check a signed JSON manifest over
   HTTPS and tell the user a new version exists, with a link to its signed installer. The
   app never downloads, installs or runs an update by itself (security.md); the user
   chooses to install it.

## Web deployment
- Static sites: Netlify / Cloudflare Pages / GitHub Pages. Set cache headers (hashed
  assets immutable, HTML short), custom domain + HTTPS, redirects, a 404 page.
- Python apps: Dockerfile (slim base, non-root user, healthcheck) → Fly.io / Render /
  Railway / a VPS with Caddy or nginx as TLS reverse proxy. Run migrations as a release
  step, keep env-based config, and have a rollback path (previous image/tag).
- Observability: uptime check on `/healthz`, error tracking (e.g. Sentry) if the client
  wants it, log retention.
- Preview deploys for review before production when the host supports it.

## Finishing a branch (after the final review, from obra/superpowers, MIT)
Verify tests on the final head, then give the client exactly four options: **merge
locally**, **push and open a PR**, **keep the branch as is**, or **discard**. Discard
needs the client to type the confirmation. Execute only the choice made, clean up the
worktree afterwards, and never delete files the work didn't create.

## Release checklist
Fill `assets/templates/RELEASE-CHECKLIST.md` at G6 and attach it to the handover.
