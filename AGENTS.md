# Profile maintenance

This is a PUBLIC GitHub Profile repository, not a project archive.

- Maintain only the public biography, public project links and presentation assets.
- Never add private repository identifiers, code, internal progress, credentials or private contact details.
- The radar queries unauthenticated public GitHub API data, filters non-public repositories, forks and archived projects, and updates only the marker block plus the generated public metrics SVG.
- Keep generated contributions and radar on their weekly GitHub Actions workflow; do not use a personal access token.
- Keep SVGs accessible and tested, including light and dark fallbacks.
- Run `python3 -m unittest discover -s tests -v` before opening a PR. Owner approval is required for changes to the public profile, workflow permissions, and the default branch. The approved refresh workflow may update only its generated contribution SVGs, public metrics SVG and radar block.

## Portfolio v3

- Only the owner-approved private project summaries in `portfolio/catalog.json` may appear publicly: Bách khoa Toán học and VisualChips. Do not add private URLs, commit counts, detailed project state, or additional private project names without approval.
- Edit the curated catalog/template, never the generated `docs/index.html` by hand. `python3 scripts/build_portfolio.py` produces the offline page and updates only the README focus block.
- The public refresh workflow may regenerate the allowlisted public radar, public metrics, public activity snapshot, contribution assets and offline page. Never grant a token access to other repositories.
- The owner has approved automatic deployment of this portfolio only. The refresh workflow stages only the validated `docs/index.html` as a Pages artifact; a separate main-only deployment job has `pages: write` and `id-token: write`. Do not expand access, upload other files, add private data, or change the domain without approval. Test the offline page before release.
