# TK-ZONE live-site Capacitor wrapper

This checkout is the Django app `tisa-school/school-choice-app`. The mobile wrapper is isolated in `mobile-wrapper/` because the repository has no root JavaScript application or lockfile. It uses npm with a committed package-lock. The Vercel framework stays Django and its existing build script is unchanged.

- Display name: **TK-ZONE**
- Provisional bundle/application ID: **org.unicornschool.tkzone** — publisher must confirm ownership before first store upload.
- Website loaded by the WebView: **https://school-choice-app-hrvb.vercel.app/**
- Local reconnect page: `mobile-wrapper/mobile-shell/offline.html` (generated, not account-data storage)
- Native projects: `mobile-wrapper/ios` and `mobile-wrapper/android`

This implements the uploaded prompt's **remote live-site demo approach**, rather than a new frontend/API. No backend route, model, database or authentication service was changed. No deployment, store upload or production migration was performed. Capacitor documents `server.url` primarily for development/live reload; this is a demo wrapper, not a guarantee of production/store suitability. Apple's minimum-functionality review can reject a thin website wrapper. Plan a fuller bundled/native experience if required by review.

## Build and sync

Prerequisites: Node22+ (tested with Node24), Python3.12 for existing Django checks. Capacitor8 is pinned deliberately rather than upgrading to newly released Capacitor9 during a short demo build.

```bash
cd mobile-wrapper
npm ci
npm run build
npm test
npm run cap:sync
```

`npm run build` type-checks and bundles the client bridge into the **committed** `static/community/native-wrapper/bridge.js`, then generates the local offline shell. Commit bridge rebuilds whenever its source changes. The existing Vercel Django build does not need npm or native tooling. `mobile-wrapper/` is excluded by `.vercelignore`; the compiled static bridge remains included.

The native bridge is mounted once in `templates/base.html`. It is guarded by `Capacitor.isNativePlatform()`, dynamically loads plugins only through the native initialization path and performs no native operations or native CSS changes on a normal browser. Django never imports JavaScript plugins during server rendering.

**Important:** these template/static changes must reach the production website through the normal reviewed deployment process before custom haptics, status-bar setup and custom back handling can run on the remotely loaded page. Until then the wrapper loads the currently deployed website with Capacitor's default behaviour. Do not mistake building/syncing this branch for deploying the web bridge.

## Native behaviour

- Native status-bar dark icons match the white/off-white website header; Android uses brand off-white `#F8F5FF`. Newer Android versions can enforce edge-to-edge and ignore background changes: verify on real devices.
- Android Back uses actual WebView `canGoBack`; it returns through history or exits at the root. Listeners are cleaned up on pagehide and restored after a back-forward-cache return.
- Splash uses brand violet `#440CB0` and hides when the page is ready, with automatic hide as a fallback.
- Light haptic feedback is delegated to activity-save, school-save and primary-submit buttons. Unsupported haptics/status-bar calls fail safely. A guarded `tapFeedback` helper is exported by the bridge.
- `.is-native` activates safe-area padding; `viewport-fit=cover` already existed and remains intact.
- The error page explains that connectivity is required. Retry goes only to the fixed HTTPS production origin. It neither caches private account details nor queues changes/bookings. Android's Capacitor error page does not have plugin access; its Retry button intentionally uses plain JavaScript.
- External destinations use Capacitor's default external-browser handling. No wildcard `allowNavigation`, insecure TLS or cleartext access was added.
- Android backup is disabled. No analytics, payments, push SDK or new device-token registration was added.

## Login finding

The existing provider is **Django username/email + password**, via `ExistingIdentityBackend` and Django's model backend. Session cookies are HTTP-only, secure in production and SameSite=Lax. The remote WebView uses the same HTTPS origin for login, CSRF and existing relative API requests. No cross-origin bearer API, OAuth redesign or database change is needed for this demo.

There is no Google/Apple/GitHub OAuth provider in the inspected configuration. If one is added later, do not assume embedded-WebView OAuth is permitted: use the provider's approved native flow or external browser/deep-link flow after a separate review. Browser and app WebView cookies may be separate. Real-device login, logout, session restore, back navigation after logout and account recovery still need testing.

Existing file uploads remain website-controlled. iOS photo/camera usage descriptions explain user-initiated uploads; no permission is requested on startup by this bridge. Test picker cancellation, denied permissions and authorised image uploads on physical devices. Do not use real children's private photographs as demo fixtures.

## Branding assets

`mobile-wrapper/resources/icon.svg` is a new TK monogram with the existing violet/orange palette, not an official Unicorn School crest. The source icon is 1024px and generated iOS app icon has no alpha channel. `resources/splash.png` is 2732px with a centered logo. Have the school/publisher approve or replace this monogram before public distribution.

To regenerate after editing the sources:

```bash
cd mobile-wrapper
npx capacitor-assets generate --assetPath resources --ios --android \
  --iconBackgroundColor '#440CB0' --iconBackgroundColorDark '#440CB0' \
  --splashBackgroundColor '#440CB0' --splashBackgroundColorDark '#440CB0'
npm run cap:sync
```

## Verification

Executed: wrapper `npm run build`; five bridge/config unit tests; `cap sync` for iOS and Android; existing Django system/migration checks; **299 existing Django tests**. The normal-browser checks exercise actual local Django login, activity search, server-persisted save and logout. The local offline shell test uses a mocked navigation target; it does not prove access to the deployed site. See final verification notes below.

The actual Django build is `sh scripts/vercel-build.sh`, **not** a root `npm run build`. It was checked with isolated synthetic Preview configuration; no production database was accessed or migrated. No model/API changes means no new migration is needed.

Not established by these checks: real iOS/Android compilation/install, actual WebView cookie persistence, device back/safe areas/haptics, file pickers, live URL health or store acceptance. Native compilation needs the platform toolchains. The attempted Android bundle build stops at downloading Gradle in this environment; Xcode is unavailable on Linux. No IPA, archive, signed AAB or store-ready package was produced here.

## Manual iOS steps — authorised adult publisher on a Mac

An authorised adult should manage developer agreements, identity verification, signing credentials and store submission. Students can continue developing and testing without handling private signing keys.

1. Install Xcode compatible with Capacitor8/iOS15+, Node and the project dependencies. Run `npm run cap:ios` inside `mobile-wrapper/`.
2. Select the **App** target and scheme → **Signing & Capabilities** → choose the publisher's Apple Developer Team. Confirm `org.unicornschool.tkzone` before registering it in App Store Connect. Keep private credentials outside Git.
3. Run on a simulator, then a real iPhone. Check first launch online/offline, Retry, login, cookies across restart, logout/back, school/activity search, saved lists, safe areas, keyboard, text size, VoiceOver and authorised photo picker/permission denial.
4. After the web bridge is approved/deployed and device checks pass: **Product → Archive → Distribute App → App Store Connect → Upload**.
5. Create the matching App Store Connect app record, privacy/support details, age rating, reviewed privacy disclosures and screenshots from the actual app.
6. In **TestFlight**, add internal testers first. Conference attendees outside the team need an external testing group/public link and any required Beta App Review. Processing/review time is not guaranteed. A 10-day target is not a promise of approval.

## Manual Android steps — authorised adult publisher

1. Install Android Studio, Android SDK36 and JDK21. From `mobile-wrapper/`, run `npm run cap:android`.
2. Run on an emulator and physical phone. Test Android Back at internal pages/root, offline startup/reconnect, session persistence, saved data, external links, edge-to-edge status bars and photo selection.
3. Choose **Build → Generate Signed App Bundle / APK → Android App Bundle**. Create or select a protected upload keystore and back it up securely. Do not commit the keystore, passwords or signing configuration. Play App Signing/upload-key recovery differs from losing the app signing key; review the publisher's setup.
4. Create the matching Play Console app, complete verification, support/privacy details, content rating, target audience and Data Safety disclosures based on actual website collection. Use internal testing first, upload the signed `.aab`, add tester emails and share the opt-in link.
5. Follow the production-access requirements shown for that publisher account. Some newer personal accounts require a closed test with at least 12 continuously opted-in testers for 14 days; this is **not universal**. Internal testing is the practical initial demo route; public production access may take longer than 10 days.

Command-line unsigned build after the SDK is installed:

```bash
cd mobile-wrapper/android
./gradlew bundleRelease
```

Expected output: `app/build/outputs/bundle/release/app-release.aab`. A release build without the publisher's signing setup is not Play-upload-ready.

## Push notifications — plan only, not implemented

Do not install or activate this until separately confirmed after the wrapper works on devices.

1. Publisher creates a Firebase project and registers iOS/Android apps matching the final ID.
2. Add approved client configuration files locally: `google-services.json` / `GoogleService-Info.plist`. They are ignored by Git. Keep private service-account credentials solely in trusted server secret settings.
3. Add `@capacitor-firebase/messaging` in a future change so both platforms obtain FCM registration tokens. Enable the required iOS capability/provisioning and upload the APNs key in Firebase with the correct Team/Key IDs.
4. Only with separate approval, add a protected token-registration route and Neon token table scoped to the signed-in user. Design explicit adult opt-in, revocation on logout/deletion, deduplication and no child-identifying lock-screen text.
5. Add Firebase Admin delivery on the server, securely configured through environment secrets; test permission denial, token refresh, delivery and removal before activating background sending.

No push route, token table, Firebase service account or Apple key was created by this implementation.

## Before any public store submission

Review existing account/data-deletion fulfilment, community reporting/moderation/user blocking, child/guardian permissions, external-link parental gates and third-party AI disclosures. Existing website features are not automatically store-compliant because they load inside an app. Publish accurate App Privacy/Data Safety disclosures; no compliance or safeguarding guarantee is claimed by this wrapper.


Final verification: both Chromium checks passed (real isolated Django login/search/server-persisted save/logout, plus HTTP-served offline shell and a mocked Retry destination). The five native-bridge unit checks passed, and both platform syncs completed. These are browser/logic checks, not Android/iPhone WebView execution. Browser policy prevented a file:// test; the shell was served over an isolated local HTTP static handler instead, without weakening browser security.

To repeat the browser checks after building the wrapper and installing `requirements-dev.txt`:

```bash
python manage.py test community.browser_native_wrapper --noinput
```
