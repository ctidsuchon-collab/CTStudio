# CTStudio

Offline travel entertainment by Dr. Chaen Tidsuchon: games, Chaen's Casino, books, news, weather and live flight tracking.

- **Web version:** https://ctidsuchon-collab.github.io/CTStudio/
- **Android APK (always the latest):** https://github.com/ctidsuchon-collab/CTStudio/releases/latest/download/CTStudio.apk

## How updates reach users

1. A change is pushed to `main` with a higher `versionCode` and `versionName` in `web/version.json`.
2. The **Release CTStudio** workflow builds and signs the APK, creates a GitHub Release (`CTStudio.apk`, `CTStudio-<version>.apk`, web zip) and deploys `web/` to GitHub Pages.
3. Installed apps check `version.json` when online (on launch and every 6 hours). On Android they show an **Update now** card that downloads the new APK, which installs over the old one (same signing key). The web version shows a **Reload** card and refreshes its offline cache.

## Layout

| Folder | Contents |
|---|---|
| `web/` | The app itself (`index.html`, images, service worker) and `version.json` |
| `android/` | Decoded Android wrapper (apktool project); `web/` is copied into `assets/www` at build time |
| `.github/workflows/release.yml` | Build, sign, release and Pages deploy |
