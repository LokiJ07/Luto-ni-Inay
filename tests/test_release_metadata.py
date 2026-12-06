"""Keep RC labels aligned across platform builds and downloadable artifacts."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
def read(path):
    return (root / path).read_text(encoding="utf-8")

gradle = read("app/build.gradle")
version = re.search(r"versionName '([^']+)'", gradle).group(1)
code = re.search(r"versionCode (\d+)", gradle).group(1)
assert version == "5.2.0-dev1" and code == "62"
ios = read("ios/project.yml")
assert f'MARKETING_VERSION: "{version.split("-")[0]}"' in ios
assert f'CURRENT_PROJECT_VERSION: "{code}"' in ios
assert "ph.lutonii.inay" in gradle and "ph.lutonii.inay" in ios
for platform, suffixes in [("android", ("gameplay-preview", "debug", "unsigned-release")), ("ios", ("iOS-development", "iOS-test-results"))]:
    workflow = read(f".github/workflows/{platform}.yml")
    for suffix in suffixes:
        assert f"name: Luto-ni-Inay-v{version}-{suffix}" in workflow
    assert "tests/test_release_metadata.py" in workflow
assert f"v{version}" in read("README.md").splitlines()[0]
assert f"v{version}" in read("docs/RELEASE_CHECKLIST.md").splitlines()[0]
html = read("app/src/main/assets/index.html")
assert "Developed by LokiJ07 · v5.2 Dev 1" in html
assert "Buhay Probinsya · v5.2 Dev 1" in html
assert f"Version 5.2.0 Dev 1 · Build {code}" in html
assert not re.search(r"v5\.0 RC[1-4]\b", html)
print(f"PASS release metadata {version}, native build {code}")
