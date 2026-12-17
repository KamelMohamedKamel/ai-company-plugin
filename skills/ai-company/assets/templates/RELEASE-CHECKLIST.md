# Release checklist — <project> vX.Y.Z      (G6 · owner: 🚀 DevOps)

## Quality
- [ ] `quality_gate.py` green on the release commit; no required check skipped
- [ ] All must-have stories accepted by QA; no open blocker/high bugs
- [ ] Security review done; no open critical/high findings
- [ ] Code reviewer approved the final diff

## Build
- [ ] Version bumped in one place; CHANGELOG updated; tag `vX.Y.Z` prepared (push only with approval)
- [ ] Web: production build, env vars set on host, migrations run, `/healthz` OK, HTTPS, redirects, 404
- [ ] Web: Lighthouse mobile ≥ 90 each category on the deployed URL; no console errors
- [ ] Desktop: artefacts built per target OS (list sizes)
- [ ] Desktop: installed on a clean machine/profile → launches → smoke story passes → uninstalls cleanly
- [ ] Desktop: signed / notarised (or client informed it's unsigned and what warning users will see)

## Docs
- [ ] README commands run from a clean checkout
- [ ] User guide screenshots from this build
- [ ] Release notes written

## Approval
- [ ] Client approved the deploy / publish of this version on <date>
- [ ] Rollback path written down: <previous tag/image/installer>
