"""Check the installable artifact, the platform pins and the physical side boundary."""
from pathlib import Path
import sys
import zipfile

paths = [Path(sys.argv[1])] if len(sys.argv) > 1 else list(Path("build/libs").glob("*.jar"))
if len(paths) != 1:
    raise SystemExit(f"Expected exactly one mod JAR, got {len(paths)}")
with zipfile.ZipFile(paths[0]) as jar:
    names = jar.namelist()
    assert "dev/lastcitadel/LastCitadel.class" in names
    meta = jar.read("META-INF/neoforge.mods.toml").decode()
    for pin in ('modId="lastcitadel"', 'versionRange="[1.21.1]"', 'versionRange="[21.1.269]"'):
        assert pin in meta, pin
    for name in names:
        assert not any(bad in name.lower() for bad in (
            "fixture", "examplemod", "context-mode", "test.class", ".bbmodel", "eula.txt"
        )), name
        if name.endswith(".class") and "/client/" not in name:
            data = jar.read(name)
            assert b"net/minecraft/client/" not in data and b"net/neoforged/neoforge/client/" not in data, name
    print(f"{paths[0]} passed. {sum(n.endswith('.class') for n in names)} classes, dev resources excluded.")
