# Profile setup

This public profile does not change the visibility or contents of any other repository.

1. Review the pull request and merge only after approval.
2. Under Actions, open **Refresh public profile** and run it on main if the push-triggered run has not completed.
3. Verify that the project radar, metrics graphic and both contribution images render. Before the first refresh, the graphics use explicit placeholder text instead of invented counts.
4. The job runs each Monday at 02:17 UTC (09:17 Vietnam time), or manually. A pinned third-party action generates the contribution image using a read-only repository token; a separate job can write only the intended profile output via its explicit git add. GitHub branch rules or Actions policy may require additional owner configuration. No personal access token is needed.
5. Use the profile's Contribution settings only if you want to expose anonymized private contribution totals. The public radar always uses an unauthenticated request and never lists private repositories.
6. Public metrics count owned non-fork, non-archived public repositories excluding this profile and count primary languages per repository, not byte percentages. The initial graphic uses only verified public metadata; weekly refresh retrieves all public pages before writing. Streak and skill images are optional external public-data services. If unavailable, the native GitHub contribution calendar remains visible and the local banner still works.

## Local check
```sh
python3 -m unittest discover -s tests -v
```
The scheduled workflow is active on main. New versions of the workflow should be reviewed before merging. Public portfolio updates should not disclose project details from other repositories.

## Portfolio v3 web preview

`docs/index.html` is generated, runs offline and supports Vietnamese/English, light/dark themes, project filters, keyboard-accessible panels and public activity. Update `portfolio/catalog.json` and `portfolio/template.html`, then run `python3 scripts/build_portfolio.py`. The refresh workflow rebuilds the HTML after public metrics and contribution images are updated. The two private project summaries are explicitly approved and contain no private repository links, code or detailed progress. Enable GitHub Pages on `main /docs` only after separate owner approval; until then download the HTML and open locally.

## Offline browser smoke test

Run `python3 tests/browser_preview.py` with Playwright Chromium installed, or set `CHROMIUM_EXECUTABLE` to a local Chromium executable. Desktop 1366×960 and mobile 390×844 cover project filtering, language/theme toggles, keyboard tab navigation and offline assets. Safari/iPhone real hardware is not verified.
