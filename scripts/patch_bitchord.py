#!/usr/bin/env python3
"""Apply a pinned, fail-closed community patch to BitChord upstream source."""
from __future__ import annotations

import argparse
from pathlib import Path


def read(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"Required upstream file is missing: {path}")
    return path.read_text(encoding="utf-8")


def write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"Patch anchor '{label}' expected exactly once; found {count}. "
            "Refusing to risk an incorrect or partial patch."
        )
    return source.replace(old, new, 1)


def patch_root_version(root: Path) -> None:
    path = root / "build.gradle.kts"
    source = read(path)
    old = '''extra["bitchordVersionCode"] = 47
extra["bitchordVersionName"] = "1.11.1"'''
    new = '''// Community prereleases advance monotonically beyond upstream v1.11.1.
val communityRunNumber = System.getenv("GITHUB_RUN_NUMBER")?.toIntOrNull()?.coerceAtLeast(1) ?: 1
extra["bitchordVersionCode"] = 47 + communityRunNumber
extra["bitchordVersionName"] = "1.11.1-adee.nightly.$communityRunNumber"'''
    source = replace_once(source, old, new, "community version code/name")
    write(path, source)


def patch_application_id(root: Path) -> None:
    path = root / "app/build.gradle.kts"
    source = read(path)
    source = replace_once(
        source,
        '        applicationId = "com.music.bitchord"\n',
        '        applicationId = "com.zeein.bitchord"\n',
        "phone application ID",
    )
    write(path, source)


def patch_update_checker(root: Path) -> None:
    path = root / "app/src/main/java/com/music/bitchord/data/AppUpdateChecker.kt"
    source = read(path)
    source = replace_once(
        source,
        'private val RELEASE_REPOS = listOf("TeamBitChord/BitChord", "kushagrasinghx/BitChord")',
        'private val RELEASE_REPOS = listOf("ardiyantoputramayfarlando2905-dot/bitchord")',
        "community release repository",
    )

    start = source.find("    private fun candidateFrom(")
    end_marker = "\n    /**\n     * The highest version among the repos' candidates."
    end = source.find(end_marker, start)
    if start < 0 or end < 0:
        raise SystemExit("Update-checker candidateFrom() anchors changed; refusing patch.")

    candidate_method = '''    private fun candidateFrom(repo: String, isTv: Boolean, abis: List<String>, prefix: String): Candidate? =
        runCatching {
            // GitHub's /releases/latest endpoint omits prereleases. The community
            // phone build must inspect recent releases so nightly updates appear.
            val request = Request.Builder()
                .url(recentReleasesUrl(repo))
                .build()
            val body = Http.client.newCall(request).execute().use { response ->
                if (!response.isSuccessful) null else response.body?.string()
            } ?: return@runCatching null
            val releases = json.parseToJsonElement(body) as? JsonArray ?: return@runCatching null
            if (isTv) {
                findTvUpdate(releases, abis, prefix)
            } else {
                releases.filterIsInstance<JsonObject>()
                    .asSequence()
                    .filterNot { it["draft"]?.jsonPrimitive?.contentOrNull == "true" }
                    .mapNotNull { release ->
                        val tag = release["tag_name"]?.jsonPrimitive?.contentOrNull
                            ?: return@mapNotNull null
                        Candidate(
                            release,
                            tag.removePrefix("v"),
                            selectUpdateApk(release, abis, prefix),
                        )
                    }
                    .filter { it.asset != null }
                    .reduceOrNull { best, candidate ->
                        if (isNewer(candidate.version, best.version)) candidate else best
                    }
            }
        }.getOrNull()
'''
    source = source[:start] + candidate_method + source[end:]

    version_marker = "    /** A version split into its numeric dotted parts"
    version_start = source.find(version_marker)
    version_end = source.rfind("\n}")
    if version_start < 0 or version_end <= version_start:
        raise SystemExit("Update-checker version comparator anchors changed; refusing patch.")

    version_block = '''    /** Numeric version parts plus the optional prerelease suffix. */
    private data class ParsedVersion(val parts: List<Int>, val suffix: String?)

    private fun parseVersion(raw: String): ParsedVersion {
        val dash = raw.indexOf('-')
        val base = if (dash >= 0) raw.substring(0, dash) else raw
        val suffix = if (dash >= 0) raw.substring(dash + 1) else null
        return ParsedVersion(base.split(".").map { it.toIntOrNull() ?: 0 }, suffix)
    }

    /** Compare prerelease identifiers naturally: nightly.10 is newer than nightly.9. */
    private fun comparePreRelease(left: String, right: String): Int {
        val a = left.split(Regex("[.-]")).filter { it.isNotEmpty() }
        val b = right.split(Regex("[.-]")).filter { it.isNotEmpty() }
        for (i in 0 until maxOf(a.size, b.size)) {
            if (i >= a.size) return -1
            if (i >= b.size) return 1
            val an = a[i].toLongOrNull()
            val bn = b[i].toLongOrNull()
            val comparison = when {
                an != null && bn != null -> an.compareTo(bn)
                an != null -> -1
                bn != null -> 1
                else -> a[i].compareTo(b[i], ignoreCase = true)
            }
            if (comparison != 0) return comparison
        }
        return 0
    }

    /** Stable release outranks a prerelease with the same numeric version. */
    private fun isNewer(latest: String, current: String): Boolean {
        val l = parseVersion(latest)
        val c = parseVersion(current)
        for (i in 0 until maxOf(l.parts.size, c.parts.size)) {
            val a = l.parts.getOrElse(i) { 0 }
            val b = c.parts.getOrElse(i) { 0 }
            if (a != b) return a > b
        }
        if (l.suffix == null) return c.suffix != null
        if (c.suffix == null) return false
        return comparePreRelease(l.suffix, c.suffix) > 0
    }'''
    source = source[:version_start] + version_block + source[version_end:]
    write(path, source)


def patch_settings_footer(root: Path) -> None:
    path = root / "app/src/main/java/com/music/bitchord/ui/screens/SettingsSheet.kt"
    source = read(path)
    start_marker = '                append("bitchord $version  ")'
    end_marker = '                append("\\n~YouTube Music & Listen Together Backend")'
    start = source.find(start_marker)
    end = source.find(end_marker, start)
    if start < 0 or end < 0:
        raise SystemExit("Settings footer anchors changed; refusing patch.")
    end += len(end_marker)

    footer = '''                append("BitChord $version  ")
                val linkStyles = TextLinkStyles(
                    style = SpanStyle(
                        color = MaterialTheme.colorScheme.primary,
                        textDecoration = TextDecoration.Underline,
                    ),
                )
                withLink(LinkAnnotation.Url("https://github.com/ardiyantoputramayfarlando2905-dot/bitchord", linkStyles)) {
                    append("Community")
                }
                append("  ")
                withLink(LinkAnnotation.Url("https://github.com/kushagrasinghx/BitChord", linkStyles)) {
                    append("Upstream")
                }
                append("  ")
                withLink(LinkAnnotation.Url("https://github.com/ardiyantoputramayfarlando2905-dot", linkStyles)) {
                    append("Maintainer")
                }
                append("\\nCommunity build maintainer: Putra Mayfarlando Ardiyanto")
                append("\\n")
                withLink(LinkAnnotation.Url("https://whatsapp.com/channel/0029VbDXay93mFY9Aupwqg0O", linkStyles)) {
                    append("WhatsApp Channel")
                }
                append("  ")
                withLink(LinkAnnotation.Url("https://chat.whatsapp.com/LYQPjhyIRtM2hRM9gGmlWj?s=cl&p=a&iam=2", linkStyles)) {
                    append("Community Group")
                }
                append("  ")
                withLink(LinkAnnotation.Url("https://t.me/its_kaeldraven", linkStyles)) {
                    append("Telegram")
                }
                append("  ")
                withLink(LinkAnnotation.Url("https://www.instagram.com/archen_rcj0", linkStyles)) {
                    append("Instagram")
                }
                append("\\nUnofficial community build • Original creator: Kushagra Singh")'''
    source = source[:start] + footer + source[end:]
    write(path, source)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    args = parser.parse_args()
    root = args.source.resolve()

    patch_root_version(root)
    patch_application_id(root)
    patch_update_checker(root)
    patch_settings_footer(root)

    print("Community patch applied successfully.")
    print("Base: BitChord v1.11.1")
    print("Package: com.zeein.bitchord")
    print("Update channel: numbered prereleases from the community repository")


if __name__ == "__main__":
    main()
