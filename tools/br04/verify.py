"""Replay B-R04 client measurements from observed HP losses, without using the meter code."""
import argparse
from math import isclose
from pathlib import Path
import re
import struct

BASE = Path(__file__).resolve().parents[2] / "build/BR04"
SHOTS = ("yard first mage idle sources reset ranger evade dagger priest heal warrior ram north south").split()
STANDS = {(-44, 83, -30), (-41, 83, -34), (-41, 83, -26)}


def verify(name):
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise ValueError(name)
    view = BASE / ("view-" + name)
    log = (BASE / (name + ".log")).read_text(encoding="utf-8", errors="replace")
    success = f"BR04 PASS frames {len(SHOTS)} cleanup=true"
    assert (BASE / (name + ".exit")).read_text().strip() == "0"
    assert "BUILD SUCCESSFUL" in log and "BR04 FAIL" not in log and log.count(success) == 1
    assert (view / "BR04.pass").read_text() == success

    hits, points, frames, results, expiry = [], set(), [], [], []
    count = samples = 0

    def check(tick, n, total, dps):
        # This is intentionally a scan of all hits since the last open/reset, not a ring buffer.
        assert n == len(hits), (tick, n, hits)
        assert isclose(sum(hp for _, hp in hits), total, abs_tol=1e-5), (tick, total, hits)
        recent = sum(hp for t, hp in hits if tick - 100 < t <= tick)
        assert isclose(recent / 5, dps, abs_tol=1e-5), (tick, dps, hits)

    for line in log.splitlines():
        if line.startswith("BR04 OPEN "):
            hits.clear()
        elif line.startswith("BR04 IMPACT "):
            tick, x, y, z, hp = line.replace(",", "").split()[2:]
            points.add((int(x), int(y), int(z)))
            assert float(hp) > 0
            hits.append((int(tick), float(hp)))
            count += 1
        elif line.startswith("BR04 TRACE "):
            scene, tick, n, total, dps = line.split()[2:]
            if scene == "reset":
                assert expiry == [(t + 100) for t in sorted({t for t, _ in hits})], (expiry, hits)
                hits.clear()
            check(int(tick), int(n), float(total), float(dps))
            if scene == "idle":
                expiry.append(int(tick))
            samples += 1
        elif line.startswith("BR04 RESULT "):
            scene, tick, dps, total, n = re.match(
                r"BR04 RESULT (\w+) tick=(\d+) PracticeReport\[dps=([^,]+), total=([^,]+), hits=(\d+),", line
            ).groups()
            check(int(tick), int(n), float(total), float(dps))
            results.append(scene)
        elif line.startswith("BR04 SHOT "):
            frames.append(line.split()[2])

    assert frames == results == SHOTS, (frames, results)
    assert points == STANDS and count == 16 and len(expiry) == 3, (points, count, expiry)
    for scene in frames:
        with (view / (scene + ".png")).open("rb") as png:
            header = png.read(24)
        assert header[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", header[16:]) == (1600, 900), scene
    print(f"{name} PASS: {len(points)} stands, {count} impacts, {samples} samples, "
          f"{len(frames)} frames, 100-tick expirations at {expiry}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks are enabled.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("trials", nargs="+")
    for trial in cli.parse_args().trials:
        verify(trial)
