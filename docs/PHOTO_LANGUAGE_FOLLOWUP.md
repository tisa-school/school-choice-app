# About Us photos and language follow-up — 9 December 2026

Production address supplied by the project: https://school-choice-app-hrvb.vercel.app/

GitHub's remote `main` remains `59674ca759be20903db4d726b9a1bf72f029ee88`. The earlier German/Italian commit (`3e8bc8f`) has not reached main. This follow-up is on `fix/photo-status-language-switch`; it does not merge or deploy production.

## Photo investigation

The owner reports that Daniel's photo is missing even for the administrator on the production About Us page. This is not established to be a visitor-visibility problem. The live photo record has **not** been recovered or inspected: this environment has no production database/account access, and its proxy blocks the public Vercel hostname with HTTP CONNECT 403.

The existing Vercel configuration stores image bytes in database-backed `PrivateUpload` records, referenced by `TeamPhoto`. Tests confirm saving, replacement rollback, new sessions and protected retrieval. No production photo or school record was changed or deleted.

Added administrator-only saved-photo status and an edit/sharing-settings link on each populated About Us card. The same status updates after successful upload/deletion. Existing access checks and guardian-consent requirements remain unchanged. No photo is automatically published.

Recovery checks for the authorised production administrator:

1. Open `/team/photos/` on the production hostname, not a Preview URL.
2. If the photo is there, use Edit photo and confirm that the name is `Daniel Vinnikov`, its school is the existing Unicorn School context and it is an individual portrait. Do not select or rename an unrelated child's photograph. Sharing remains a separate permission decision.
3. If it is absent from the gallery too, inspect the production Neon database and the deployment/database branch used for the upload. A Preview deployment can have different data; deleting that database branch can remove its uploads. Do not assume a code deployment can restore a deleted database image.
4. Check available database recovery/backup options before replacing records. If no stored copy or backup remains, the original authorised photograph must be uploaded again.

These are diagnostic steps, not a claim that the record exists or has been restored.

## Language corrections

- The regular language selector submits immediately while retaining existing URL filters; the arrow remains a non-JavaScript fallback.
- Demo language changes reload the current route with the selected language. Existing tab-scoped demo checkpoints retain actions and context. This also refreshes server-rendered labels, floating assistant controls and browser locale formatting together.
- Already-translated sentences are not fed back through dynamic English message matching. School comparison accessibility labels translate their fixed prefix separately from the authored school name.
- Filled 84 public discovery/home/school/saved phrases and labels across the nine previously partial dictionaries, plus repeated-casing variants. Existing translations are preserved. Public page titles and the base description now use translated UI strings.
- Added `scripts/audit_ui_catalogues.py` to list unchanged multiword English candidates. This reads committed UI dictionaries only; candidates include technical comments and shared terms, so counts are not a linguistic accuracy score.

**Whole-site translation is still incomplete.** Several workspaces and catalogue messages still have English fallback text in the older language dictionaries. This patch is a tested correction, not a claim that every page is fully translated. Authored school/event content remains in its source language unless an actual translation is supplied.

## Verification

- Django system and migration-drift checks passed; no database migration is added.
- Full Django regression suite: **313 tests passed**.
- Chromium: **6 tests passed**, including automatic switching, saved lists, the demo, administrator upload/replace/delete and protected photos. All 13 languages were checked across Home, Activities, Schools and Saved at 390px width with correct headings and no horizontal overflow.
- Browser tests use fictional fixtures in isolated test databases and block external requests. They are not tests of the live website or real Daniel photo.
- JavaScript syntax checks and `git diff --check` passed.
- Vercel build script passed under isolated Preview settings with a deliberately non-live database address. No live database migration or production deployment occurred.

Remaining: verify the production photo and its original database branch, finish the outstanding translations, obtain the publisher's approval for a live update and verify that deployment. No live Preview URL has been confirmed.
