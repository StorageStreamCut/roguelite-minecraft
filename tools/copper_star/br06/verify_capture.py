"""Verify the original B-R06 transfer without launching a game or re-encoding media."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

ARCHIVE = 'a0e4ce02075a12bcaac728745a7b329363d213708b0b49da50f62669df59ff48'
MANIFEST = '79d48d6ce6200684af4230bb54ca73de72caa37e47cddb70ee6a52ab87e1fc59'
REEL = '27d9ffb6ac3c0cc1c2dac3d482740b2365bf3c0428bfaa27182fbfb8288c2e48'


def require(ok, label):
    if not ok:
        raise SystemExit('Mismatch: ' + label)


def restore(file, data):
    if file.exists():
        require(file.read_bytes() == data, str(file))
        return
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open('xb') as new:
        new.write(data)


def verify(parts, review, extract=None):
    video = review / 'LastCitadel-B-R06-copper-star.mp4'
    require(sha256(video.read_bytes()).hexdigest() == REEL, str(video))
    files = sorted(parts.glob('part*.dat'))
    require(len(files) == 154, 'expected 154 parts')
    buffer = BytesIO()
    for i, part in enumerate(files):
        block = part.read_bytes()
        digest = sha256(block).hexdigest()
        require(part.name == f'part{i:05}-{digest}.dat', part.name)
        buffer.write(block)
    require(sha256(buffer.getbuffer()).hexdigest() == ARCHIVE, 'ZIP SHA-256')
    print(f'{len(files)} parts, {buffer.tell()} bytes, SHA-256 {ARCHIVE}')
    with ZipFile(buffer) as archive:
        manifest = archive.read('record.sha256')
        require(sha256(manifest).hexdigest() == MANIFEST, 'record.sha256')
        records = [line.split('  ') for line in manifest.decode('ascii').splitlines()]
        # 00214 was never in the recording. Keep the original numbers, including 00316.
        expected = [f'raw/frame-{n:05}.png' for n in range(317) if n != 214]
        require([name for _, name in records] == expected, 'recording sequence')
        require(sorted(archive.namelist()) == sorted(expected + ['record.sha256']), 'ZIP entries')
        for digest, name in records:
            image = archive.read(name)  # ZipFile also checks CRC on complete reads.
            require(sha256(image).hexdigest() == digest, name)
            if extract:
                restore(extract / name, image)
        if extract:
            restore(extract / 'record.sha256', manifest)
        print(f'{len(records)} originals verified, MP4 SHA-256 {REEL}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parts', type=Path, help='transfer-a0e4ce02075a')
    parser.add_argument('review', type=Path, help='directory containing the original release asset')
    parser.add_argument('--extract', type=Path, help='preserve the verified PNGs without overwriting files')
    args = parser.parse_args()
    verify(args.parts, args.review, args.extract)
