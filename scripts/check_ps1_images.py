#!/usr/bin/env python3
"""Check PlayStation .cue/.bin images for common conversion problems. Read-only.

Usage: python check_ps1_images.py FOLDER [--all]

Supports raw 2352-byte-per-sector images. A clean result does not prove that
a game boots.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

SECTOR = 2352
DATA_OFFSET = 24
DATA_SIZE = 2048
CDDA_FLAG = 0x4000
SERIAL = re.compile(rb"([A-Z]{4})[_-](\d{3})\.?(\d{2})")


def parse_cue(path):
    """Return [(bin name, [(track number, mode, index 01 sector)])]."""
    files = []
    track = None
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if m := re.match(r'FILE\s+(?:"(.+)"|(\S+))\s+\S+', line, re.I):
            files.append((m[1] or m[2], []))
        elif m := re.match(r"TRACK\s+(\d+)\s+(\S+)", line, re.I):
            track = (int(m[1]), m[2].upper())
        elif m := re.match(r"INDEX\s+01\s+(\d+):(\d+):(\d+)", line, re.I):
            if files and track:
                minute, second, frame = map(int, m.groups())
                start = (minute * 60 + second) * 75 + frame
                files[-1][1].append((*track, start))
    return files


class Image:
    def __init__(self, handle, sectors):
        self.handle = handle
        self.sectors = sectors

    def read(self, sector, size):
        out = bytearray()
        for i in range((size + DATA_SIZE - 1) // DATA_SIZE):
            self.handle.seek((sector + i) * SECTOR + DATA_OFFSET)
            out += self.handle.read(DATA_SIZE)
        return bytes(out[:size])

    def entries(self, sector, size):
        data = self.read(sector, size)
        for base in range(0, len(data), DATA_SIZE):
            pos = base
            while pos < min(base + DATA_SIZE, len(data)) and data[pos]:
                length = data[pos]
                record = data[pos : pos + length]
                pos += length
                if len(record) < 34:
                    continue
                name_len = record[32]
                name = record[33 : 33 + name_len]
                if name in (b"\0", b"\1"):
                    continue
                extra = record[33 + name_len + (1 - name_len % 2) :]
                attributes = 0
                if len(extra) >= 8 and extra[6:8] == b"XA":
                    attributes = struct.unpack_from(">H", extra, 4)[0]
                yield (
                    name.decode("latin-1"),
                    struct.unpack_from("<I", record, 2)[0],
                    struct.unpack_from("<I", record, 10)[0],
                    bool(record[25] & 2),
                    bool(attributes & CDDA_FLAG),
                )


def check_filesystem(path):
    """Return (problems, notes, serial) for the data track's file system."""
    sectors = path.stat().st_size // SECTOR
    problems, notes, serial = [], [], None
    with path.open("rb") as handle:
        image = Image(handle, sectors)
        volume = image.read(16, DATA_SIZE)
        if volume[1:6] != b"CD001":
            return ["no ISO file system found (bad dump, or not 2352-byte MODE2)"], notes, None

        root_sector = struct.unpack_from("<I", volume, 158)[0]
        root_size = struct.unpack_from("<I", volume, 166)[0]
        pending, seen = [("", root_sector, root_size)], set()
        missing_data = missing_audio = 0
        while pending:
            folder, sector, size = pending.pop()
            if sector in seen:
                continue
            seen.add(sector)
            if sector + (size + DATA_SIZE - 1) // DATA_SIZE > sectors:
                missing_data += 1
                continue
            for name, start, length, is_dir, is_audio in image.entries(sector, size):
                if is_dir:
                    pending.append((f"{folder}/{name}", start, length))
                    continue
                if start + (length + DATA_SIZE - 1) // DATA_SIZE > sectors:
                    if is_audio:
                        missing_audio += 1
                    else:
                        missing_data += 1
                elif not folder and name.upper().startswith("SYSTEM.CNF"):
                    if m := SERIAL.search(image.read(start, length)):
                        serial = b"-".join((m[1], m[2] + m[3])).decode()

    if missing_data:
        problems.append(f"{missing_data} data file(s) or folder(s) run past the end of the image")
    if missing_audio:
        notes.append(f"{missing_audio} CD audio track(s) not in this .bin; music may be missing")
    return problems, notes, serial


def check_cue(path):
    problems, notes, serial = [], [], None
    files = parse_cue(path)
    if not any(tracks for _, tracks in files):
        return ["no tracks found in .cue"], notes, None

    first_data = None
    for name, tracks in files:
        image = path.parent / name
        if not image.is_file():
            problems.append(f"missing file: {name}")
            continue
        size = image.stat().st_size
        if size == 0:
            problems.append(f"empty file: {name}")
            continue
        if size % SECTOR:
            problems.append(f"{name} is not a whole number of {SECTOR}-byte sectors")
        previous = -1
        for number, mode, start in tracks:
            if start <= previous:
                problems.append(f"track {number} starts at or before the previous track")
            if start >= size // SECTOR:
                problems.append(f"track {number} starts past the end of {name}")
            previous = start
            if first_data is None and mode != "AUDIO":
                first_data = image

    if first_data:
        found, more_notes, serial = check_filesystem(first_data)
        problems += found
        # Separate audio .bin files hold the tracks this check can't see.
        if len(files) == 1:
            notes += more_notes
    return problems, notes, serial


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--all", action="store_true", help="also list images with no findings")
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error(f"not a folder: {args.folder}")

    cues = sorted(p for p in args.folder.rglob("*") if p.suffix.lower() == ".cue")
    if not cues:
        parser.error(f"no .cue files in {args.folder}")

    bad = noted = 0
    for cue in cues:
        try:
            problems, notes, serial = check_cue(cue)
        except (OSError, struct.error) as error:
            problems, notes, serial = [f"could not read: {error}"], [], None
        bad += bool(problems)
        noted += bool(notes and not problems)
        if problems or notes or args.all:
            print(f"{cue.relative_to(args.folder)} [{serial or 'no serial found'}]")
            for text in problems:
                print(f"  PROBLEM: {text}")
            for text in notes:
                print(f"  NOTE: {text}")

    print(f"\n{len(cues)} checked, {bad} with problems, {noted} with notes only")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
