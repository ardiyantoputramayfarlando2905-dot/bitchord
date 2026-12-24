# BitChord — Zeein Community Build

An unofficial Android community build of [BitChord](https://github.com/kushagrasinghx/BitChord), based on upstream **v1.11.1** with a small, auditable patch set.

The original BitChord application was created by **Kushagra Singh**. This repository does not claim authorship of the upstream application. This community build is maintained by **Putra Mayfarlando Ardiyanto**.

## Community changes

- Separate Android package ID: `com.zeein.bitchord`. It can coexist with the official BitChord app.
- Settings footer credits the original creator and identifies the community-build maintainer, with links to the community's public channels.
- In-app updater reads this repository's numbered prereleases, so a community nightly can be detected without depending on upstream stable releases.
- Nightly version comparison handles numbered suffixes correctly (for example, nightly 10 is newer than nightly 9).
- CI runs the upstream unit-test task and builds optimized production APKs.
- CI verifies APK signatures and package/version metadata before publishing a new unique prerelease. A persistent signing key is used when configured; otherwise CI creates a temporary test key so the APK and source archive are still published.
- ABI-specific and universal APKs are attached when available.
- Every binary release includes the full corresponding patched source archive, as required by the upstream GPLv3 licensing.

Core playback and application features are retained from upstream. This patch does not replace the playback engine or claim unverified audio-quality improvements.

## Releases

Open [GitHub Releases](https://github.com/ardiyantoputramayfarlando2905-dot/bitchord/releases). Nightly versions are prereleases and may contain regressions. Each workflow run uses a unique tag; existing releases are not overwritten.

The community build uses a different package ID from the upstream application. For compatible in-place updates, configure the four persistent `BITCHORD_KEYSTORE_*` Actions secrets and keep the same keystore. If those secrets are absent, the workflow still publishes a test APK signed with a temporary CI key; a later nightly may require uninstalling the previous community APK and reinstalling the new one.

## Source code and build process

The repository contains the community patch, build workflow, documentation, and licensing information. The complete upstream source with the exact community patch is packaged as a source ZIP and attached to each GitHub Release (the upstream tree is large and is not copied into Git history). The workflow checks out the pinned upstream tag `v1.11.1`, applies `scripts/patch_bitchord.py`, runs tests, builds the optimized production variant, verifies the signed APK, and publishes the APK, source ZIP, and SHA-256 manifest together.

## Required signing secrets

The following repository Actions secrets are recommended for persistent signing and seamless future updates. They are optional: without them, CI creates a temporary test key and still publishes the APK and source archive.

- `BITCHORD_KEYSTORE_BASE64`
- `BITCHORD_KEYSTORE_PASSWORD`
- `BITCHORD_KEY_ALIAS`
- `BITCHORD_KEY_PASSWORD`

Use a private Android signing keystore and keep it outside the repository. Reuse the same key for every subsequent community build; rotating it prevents Android from installing an update over the previous community APK.

Optional upstream-compatible service secrets: `LASTFM_API_KEY`, `LASTFM_SECRET`, `LISTEN_TOGETHER_SERVER`, and `ADDON_AUTH_SERVER`.

## Community maintainer

**Putra Mayfarlando Ardiyanto** — community-build maintainer.

- GitHub: https://github.com/ardiyantoputramayfarlando2905-dot
- WhatsApp Channel: https://whatsapp.com/channel/0029VbDXay93mFY9Aupwqg0O
- WhatsApp Group: https://chat.whatsapp.com/LYQPjhyIRtM2hRM9gGmlWj?s=cl&p=a&iam=2
- Telegram: https://t.me/its_kaeldraven
- Instagram: https://www.instagram.com/archen_rcj0

For privacy, the public app page and repository documentation do not publish a personal phone number or school information.

## Attribution and license

BitChord upstream is licensed under **GNU GPL v3.0**. The community build and its corresponding source are distributed under the same license. Original copyright notices and third-party notices remain intact. See [LICENSE](LICENSE) and the source archive attached to each binary release.

BitChord is an independent third-party client and is not affiliated with, endorsed by, or connected to YouTube or Google.
