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
