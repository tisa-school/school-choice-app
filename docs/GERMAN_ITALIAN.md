# German and Italian interface languages

Added on 4 December 2026 on `feature/german-italian` in `tisa-school/school-choice-app`.

## Use

Choose **Deutsch** or **Italiano** in the existing language picker and press its arrow button. Direct links also work:

- `/?lang=de`
- `/?lang=it`

Regional URL codes `de-DE`, `de-AT`, `de-CH`, `it-IT` and `it-CH` resolve to the canonical interface language. The existing cookie retains the choice for guests; authenticated users retain it in `InterfacePreference`, including when opening another browser. Explicit valid URL language takes precedence. The picker preserves search filters, including the activity's language filter, which is independent of interface language.

## Scope and preservation

- Reuses Django's existing language middleware, shared JSON dictionaries, HTML localisation and browser translator. No new service, key, paid dependency, schema migration or database configuration is required.
- Both new dictionaries contain the complete shared catalogue key set, including discovery, school comparison, saved lists, family/account screens, safety notices, organiser/administrator labels and interactive assistant/draft/save messages.
- Technical identifiers, protocol strings, placeholders, native language names and branding deliberately retain their original form. Names and user-authored school/activity descriptions remain in their original language; this update does not translate or rewrite database records or AI/provider responses.
- Added missing interactive dictionary entries to the shared key set. Existing translated entries were preserved. Additional Portuguese entries reuse the app's existing Portuguese wording where available; newly covered entries in other existing languages fall back to their English source until separately translated.
- Django activates `de`/`it`; browser date/currency formatting receives `de-DE`/`it-IT`.
- School-level default language choices remain unchanged; this update adds user-selectable languages without changing site configuration or applying migrations.
- Existing website styling, native wrapper, roles, saved content and school records are preserved.

## Verification

Baseline before editing: Django check, static collection and all 299 existing Django tests passed.

After implementation:

- All **311 Django tests** passed, including 12 added checks for catalogue integrity, names, URL aliases, cookies, account preference priority, filters, accessible labels, dynamic messages and unchanged existing languages.
- Two explicit Chromium tests passed, exercising both languages at 390px mobile and 1440px desktop widths: language picker, combined filters, guest saving and refresh, activity details, schools, login, demo navigation, dynamic text and preserved authored content. No horizontal overflow was detected on checked discovery/home layouts. External requests were blocked; fixtures were created only in the isolated test database.
- The five existing JavaScript test files passed: succession, activity imagery, demo state, weekly overview and demo session storage. `node --check static/community/i18n.js` passed.
- Django check, migration-drift check and `git diff --check` passed.
- `sh scripts/vercel-build.sh` passed under isolated production-style **Preview** settings (`VERCEL=1`, `DJANGO_DEBUG=0`, `VERCEL_ENV=preview`). A deliberately non-live database address was supplied; the Preview build did not connect to or migrate a database. This is build validation, not a verified Vercel deployment.

Run checks locally after installing the repository's pinned dependencies:

```sh
python manage.py collectstatic --noinput
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --noinput
python manage.py test community.browser_german_italian --noinput
node --check static/community/i18n.js
```

The explicit browser suite requires `requirements-dev.txt` and Chromium at `/usr/bin/chromium`, following the repository's existing browser-test convention. Screenshots from the implemented interface were captured at `/tmp/tkzone-de-activities-mobile.png`, `/tmp/tkzone-it-activities-mobile.png`, `/tmp/tkzone-de-home-desktop.png` and `/tmp/tkzone-it-home-desktop.png`.

## Release boundaries

No production deployment, merge or real school-data changes were performed. Preview/live verification and native-device testing were not performed for this language update. A native-speaker editorial pass is advisable before a public multilingual launch; automated tests establish behaviour and catalogue integrity, not linguistic certification.
