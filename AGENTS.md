# Profile maintenance

This is a PUBLIC GitHub Profile repository, not a project archive.

- Maintain only the public biography, public project links and presentation assets.
- Never add private repository identifiers, code, internal progress, credentials or private contact details.
- The radar queries unauthenticated public GitHub API data, filters non-public repositories, forks and archived projects, and edits only the marker block.
- Keep generated contributions and radar on their weekly GitHub Actions workflow; do not use a personal access token.
- Keep SVGs accessible and tested, including light and dark fallbacks.
- Run `python3 -m unittest discover -s tests -v` before opening a PR. Owner approval is required for changes to the public profile, workflow permissions, and the default branch. The approved refresh workflow may update only its generated asset files and radar block.
