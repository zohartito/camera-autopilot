"""Pin the committed Android gradle-wrapper.jar to Gradle's published checksum. No Gradle, network or device.

Official values were read from services.gradle.org on 2026-12-24 (Capacitor 9); the URLs are recorded below.
A swapped jar, or a version bump without re-pinning both checksums, fails here.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WRAPPER = ROOT / "mobile" / "android" / "gradle" / "wrapper"
GRADLE_VERSION = "9.8.2"
# https://services.gradle.org/distributions/gradle-9.8.2-wrapper.jar.sha256
OFFICIAL_WRAPPER_JAR_SHA256 = "3b8a25775a69158b5ad2b1d17a80a88dc7b40a352a73eb27d06c612a7ce68e98"
# https://services.gradle.org/distributions/gradle-9.8.2-all.zip.sha256
OFFICIAL_DISTRIBUTION_SHA256 = "a1bb7e9651ef09e4cd9a62d471564e0ee23b5757e5f21fd7358d7cfc21018fdf"


def _properties() -> dict[str, str]:
    pairs = {}
    for line in (WRAPPER / "gradle-wrapper.properties").read_text().splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            pairs[key.strip()] = value.strip()
    return pairs


def test_wrapper_jar_matches_official_checksum() -> None:
    digest = hashlib.sha256((WRAPPER / "gradle-wrapper.jar").read_bytes()).hexdigest()
    assert digest == OFFICIAL_WRAPPER_JAR_SHA256


def test_wrapper_properties_pin_the_recorded_version_and_distribution_checksum() -> None:
    properties = _properties()
    assert properties["distributionUrl"] == (
        rf"https\://services.gradle.org/distributions/gradle-{GRADLE_VERSION}-all.zip"
    )
    assert properties.get("distributionSha256Sum") == OFFICIAL_DISTRIBUTION_SHA256
