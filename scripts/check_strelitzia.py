#!/usr/bin/env python3
"""Run source checks, or validate an Actions-built APK: check_strelitzia.py [APK]."""
import json
from pathlib import Path
import re
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
gradle = (root / 'manager/app/build.gradle.kts').read_text()
assert '"com.anemona.strelitzia"' in gradle, 'custom install ID missing'
assert '"Strelitzia"' in gradle, 'custom label missing'
assert re.search(r'abiFilters\s*\+=\s*listOf\("arm64-v8a"\)', gradle), 'ARM64-only filter missing'
assert 'KSU_PACKAGE_NAME=com.anemona.strelitzia' in (root / 'userspace/ksud/build.rs').read_text()
workflow = (root / '.github/workflows/strelitzia.yml').read_text()
for required in ['KSU_EXPECTED_SIZE', 'KSU_EXPECTED_HASH', 'android15-6.6_kernelsu.ko',
                 'userspace/ksud/bin/aarch64', ':app:testReleaseUnitTest', ':app:lintRelease',
                 '--v2-signing-enabled true', '--v3-signing-enabled false', '--v4-signing-enabled false']:
    assert required in workflow, f'workflow contract missing: {required}'
assert '/ci/' not in workflow and 'git.zako' not in workflow, 'private CI dependency'
assert 'environment: strelitzia-signing' in workflow, 'signer must be environment scoped'
assert 'Build ARM64 BuiltZygisk payloads' in workflow, 'working built-in Zygisk payloads missing'
for asset in ['zygiskd', 'zygisk-ptrace', 'libzygisk.so', 'zygisk-module.prop', 'zygisk-sepolicy.rule']:
    assert asset in workflow, f'embedded Zygisk asset missing: {asset}'
assert 'ksu_debug_manager_appid' not in workflow and 'CONFIG_KSU_DISABLE_MANAGER' not in workflow
metadata = json.loads((root / '.github/strelitzia-signing.json').read_text())
assert 0 < metadata['size'] <= 1024
assert re.fullmatch('[0-9a-f]{64}', metadata['sha256'])
if len(sys.argv) > 1:
    with zipfile.ZipFile(sys.argv[1]) as apk:
        assert apk.testzip() is None, 'ZIP CRC failure'
        libraries = [n for n in apk.namelist() if n.startswith('lib/')]
        assert {n.split('/')[1] for n in libraries} == {'arm64-v8a'}, 'unexpected ABI'
        assert 'lib/arm64-v8a/libksud.so' in libraries, 'matched daemon missing'
        daemon = apk.read('lib/arm64-v8a/libksud.so')
        assert daemon[:4] == b'\x7fELF' and int.from_bytes(daemon[18:20], 'little') == 183
        assert b'android15-6.6_kernelsu.ko' in daemon, 'embedded LKM missing'
print('Strelitzia contract checks passed')
