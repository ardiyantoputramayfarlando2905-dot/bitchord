# BitChord Community Source

This repository contains the community build configuration for BitChord.

- Upstream project: https://github.com/kushagrasinghx/BitChord
- Upstream ref: `v1.11.1`
- Community source repository: https://github.com/ardiyantoputramayfarlando2905-dot/bitchord
- Community patch: `scripts/patch_bitchord.py`
- Build workflow: `.github/workflows/community-nightly.yml`
- Android application ID: `com.zeein.bitchord`
- License: GNU GPL version 3.0

## Where the complete source is published

The complete patched upstream source is generated for each successful CI build and uploaded as `BitChord-community-source-v<TAG>.zip` in the matching GitHub prerelease. This includes the upstream source, the community patch, build metadata, and corresponding source files. The ZIP is excluded from Git history because the upstream source tree is large; the release asset is the complete corresponding source distribution for that APK.

## APK release contents

Each successful nightly release includes:
- Universal APK and any ABI-specific APKs produced by Gradle.
- The complete patched GPLv3 source ZIP.
- `SHA256SUMS` for the release APK and source archive.
- Release notes identifying the upstream ref and signing mode.

For a persistent signing identity, configure the four `BITCHORD_KEYSTORE_*` repository Actions secrets. If they are unavailable, CI creates a temporary test keystore and still publishes the release; future APK updates may require a reinstall.
