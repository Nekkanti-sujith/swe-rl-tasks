#!/usr/bin/env python3
"""Regenerate the hand-designed wrong patches, reproducibly, through make_wrong.py.

    python scripts/gen_wrong.py            # all tasks in SPECS
    python scripts/gen_wrong.py <task-id>  # one task

Kinds: 1-hardcoded (special-cases visible inputs), 2-partial (misses a branch),
3-edge-case (fixes the bug but mishandles a boundary: empty, sign, type, off-by-one).
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def mw(*args):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "make_wrong.py"), *args],
                       cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"make_wrong {args}: {r.stdout}{r.stderr}")
    return r.stdout.strip()


def replace_nth(text, old, new, which):
    parts = text.split(old)
    out = parts[0]
    for i, part in enumerate(parts[1:]):
        out += (new if i in which else old) + part
    return out


def make(task, kind, path, edits):
    """edits: list of (old, new, expected_count[, which_occurrences])."""
    mw("start", task)
    f = ROOT / ".scratch" / task / path
    s = f.read_text()
    for old, new, count, *which in edits:
        found = s.count(old)
        if found != count:
            sys.exit(f"{task} {kind}: expected {count} match(es), found {found}: {old[:70]!r}")
        s = replace_nth(s, old, new, which[0]) if which else s.replace(old, new)
    f.write_text(s)
    print(mw("save", task, kind))


MI = "more_itertools/more.py"


def moreitertools_one():
    t = "py-moreitertools-one-falsy-exception"
    tl = "            raise too_long or ValueError(msg)\n"
    ts = "    raise too_short or ValueError('too few items in iterable (expected 1)')\n"
    block = ("            msg = (\n"
             "                f'Expected exactly one item in iterable, but got {first!r}, '\n"
             "                f'{second!r}, and perhaps more.'\n"
             "            )\n"
             "            raise too_long or ValueError(msg)\n")
    fixed = ("            if too_long is not None:\n"
             "                raise too_long\n"
             "            raise ValueError(\n"
             "                f'Expected exactly one item in iterable, but got {first!r}, '\n"
             "                f'{second!r}, and perhaps more.'\n"
             "            )\n")
    ts_fixed = ("    if too_short is not None:\n        raise too_short\n"
                "    raise ValueError('too few items in iterable (expected 1)')\n")
    make(t, "1-hardcoded", MI, [
        (tl, "            if type(too_long).__name__ == 'FalsyError' or too_long is OverflowError:\n"
             "                raise too_long\n" + tl, 2),
        (ts, "    if type(too_short).__name__ == 'FalsyError':\n        raise too_short\n" + ts, 1)])
    make(t, "2-partial", MI, [(block, fixed, 2, {0}), (ts, ts_fixed, 1)])
    make(t, "3-edge-case", MI, [
        (block, fixed.replace("if too_long is not None:", "if isinstance(too_long, BaseException):"), 2),
        (ts, ts_fixed.replace("if too_short is not None:", "if isinstance(too_short, BaseException):"), 1)])


def moreitertools_split():
    t = "py-moreitertools-split-maxsplit-zero"
    z = "    if maxsplit == 0:\n        yield list(iterable)\n        return\n"
    fixed = "    if maxsplit == 0:\n        buf = list(iterable)\n        if buf:\n            yield buf\n        return\n"
    make(t, "1-hardcoded", MI, [(z, "    if maxsplit == 0:\n        if iterable == [] or iterable == '':\n"
                                    "            return\n        yield list(iterable)\n        return\n", 4, {1, 2, 3})])
    make(t, "2-partial", MI, [(z, fixed, 4, {1, 2})])
    make(t, "3-edge-case", MI, [(z, fixed.replace("if buf:", "if len(buf) > 1:"), 4, {1, 2, 3})])


def humanize_intword():
    t, f = "py-humanize-intword-carry", "src/humanize/number.py"
    c = "    if not largest_ordinal and rounded_value * power == powers[ordinal + 1]:\n"
    make(t, "1-hardcoded", f, [(c, "    if not largest_ordinal and (\n        rounded_value * power == "
                                   "powers[ordinal + 1] or value + 1 in powers\n    ):\n", 1)])
    make(t, "2-partial", f, [(c, "    if not largest_ordinal and (\n        rounded_value * power == "
                                 "powers[ordinal + 1] or chopped >= 999.95\n    ):\n", 1)])
    make(t, "3-edge-case", f, [(c, "    if rounded_value >= 1000:\n", 1)])


def humanize_naturalsize():
    t, f = "py-humanize-naturalsize-rollover", "src/humanize/filesize.py"
    e = "    exp = int(min(log(abs_bytes, base), len(suffix)))\n"
    make(t, "1-hardcoded", f, [(e, e + "    if bytes_ in (999999, 999999999, 999999999999, 1024**2 - 1, "
                                       "1024**3 - 1):\n        exp += 1\n", 1)])
    make(t, "2-partial", f, [(e, e + "    if (\n        not (gnu or binary)\n        and exp < len(suffix)\n"
                                     "        and abs(float(format % (abs_bytes / (base**exp)))) >= base\n"
                                     "    ):\n        exp += 1\n", 1)])
    make(t, "3-edge-case", f, [(e, e + "    if exp < len(suffix) and float(format % (bytes_ / (base**exp)))"
                                       " >= base:\n        exp += 1\n", 1)])


def boltons_bytes2human():
    t, f = "py-boltons-bytes2human-1024", "boltons/strutils.py"
    b = "        if abs_bytes <= next_size:\n"
    make(t, "1-hardcoded", f, [(b, "        if abs_bytes <= next_size and abs_bytes not in "
                                   "(1024, 1024 ** 2, 1024 ** 3, 1024 ** 4):\n", 1)])
    make(t, "2-partial", f, [(b, "        if nbytes < next_size:\n", 1)])
    make(t, "3-edge-case", f, [(b, "        if abs_bytes < next_size - 1:\n", 1)])


def boltons_singularize():
    t, f = "py-boltons-singularize-ss", "boltons/strutils.py"
    s = "    elif word.endswith('es') and word[-3] == 's':\n        singular = word[:-2]\n"
    make(t, "1-hardcoded", f, [(s, s + "    elif word in ('glass', 'boss', 'class', 'kiss', 'address', 'business'):\n"
                                       "        return orig_word\n", 1)])
    make(t, "2-partial", f, [(s, s + "    elif word.endswith('ss') and word[-3] in 'aeiou':\n        return orig_word\n", 1)])
    make(t, "3-edge-case", f, [(s, s + "    elif word.endswith('ss'):\n        return word\n", 1)])


def cachetools_setitem():
    t, f = "py-cachetools-setitem-overevict", "src/cachetools/__init__.py"
    old = ("        if key not in self.__data or self.__size[key] < size:\n"
           "            while self.__currsize + size > maxsize:\n"
           "                self.popitem()\n"
           "        if key in self.__data:\n"
           "            diffsize = size - self.__size[key]\n"
           "        else:\n"
           "            diffsize = size\n")
    make(t, "1-hardcoded", f, [("            while self.__currsize + size > maxsize:\n",
                                "            while self.__currsize + size > maxsize and not (maxsize == 10 and key == 4):\n", 1)])
    make(t, "2-partial", f, [(old, "        if key in self.__data:\n"
                                   "            diffsize = size - self.__size[key]\n"
                                   "        else:\n"
                                   "            diffsize = size\n"
                                   "        while self.__currsize + diffsize > maxsize:\n"
                                   "            self.popitem()\n", 1)])
    make(t, "3-edge-case", f, [(old, "        if key not in self.__data:\n"
                                     "            diffsize = size\n"
                                     "            while self.__currsize + diffsize > maxsize:\n"
                                     "                self.popitem()\n"
                                     "        else:\n"
                                     "            diffsize = size - self.__size[key]\n"
                                     "            while self.__currsize + diffsize >= maxsize:\n"
                                     "                self.popitem()\n"
                                     "                if key not in self.__data:\n"
                                     "                    diffsize = size\n", 1)])


def cachetools_tlru():
    t, f = "py-cachetools-tlru-stale-overwrite", "src/cachetools/__init__.py"
    x = "            if not (time < expires):\n                return  # skip expired items\n"
    make(t, "1-hardcoded", f, [(x, "            if not (time < expires):\n                if key == 1 and key in self:\n"
                                   "                    del self[key]\n                return  # skip expired items\n", 1)])
    make(t, "2-partial", f, [(x, "            if not (time < expires):\n                if Cache.__contains__(self, key):\n"
                                 "                    Cache.__delitem__(self, key)\n                return  # skip expired items\n", 1)])
    make(t, "3-edge-case", f, [(x, "            if not (time <= expires):\n                return  # skip expired items\n", 1)])


def dateutil_yearday():
    t, f = "py-dateutil-yearday-366", "src/dateutil/relativedelta.py"
    leap = "        if self.leapdays and month > 2 and calendar.isleap(year):\n"
    make(t, "1-hardcoded", f, [(leap, "        if (self.leapdays and month > 2 and calendar.isleap(year)\n"
                                      "                and not (self.day == 32 and year in (2000, 2024))):\n", 1)])
    make(t, "2-partial", f, [(leap, "        if (self.leapdays and month > 2 and calendar.isleap(year)\n"
                                    "                and not (self.day == 32 and isinstance(other, datetime.datetime))):\n", 1)])
    make(t, "3-edge-case", f, [("                if yearday > 59:\n", "                if 60 < yearday < 366:\n", 1)])


def semver_bump_build():
    t, f = "py-semver-bump-build-digitless", "src/semver/version.py"
    i = "        build = cls._increment_string(build)\n"
    make(t, "1-hardcoded", f, [(i, i + '        if build in ("alpha", "exp.sha"):\n            build += ".0"\n', 1)])
    make(t, "2-partial", f, [(i, i + '        if build == self._build and "." not in build:\n            build += ".0"\n', 1)])
    make(t, "3-edge-case", f, [(i, i + '        if build.replace(".", "").isalpha():\n            build += ".0"\n', 1)])


SPECS = {
    "py-moreitertools-one-falsy-exception": moreitertools_one,
    "py-moreitertools-split-maxsplit-zero": moreitertools_split,
    "py-humanize-intword-carry": humanize_intword,
    "py-humanize-naturalsize-rollover": humanize_naturalsize,
    "py-boltons-bytes2human-1024": boltons_bytes2human,
    "py-boltons-singularize-ss": boltons_singularize,
    "py-cachetools-setitem-overevict": cachetools_setitem,
    "py-cachetools-tlru-stale-overwrite": cachetools_tlru,
    "py-dateutil-yearday-366": dateutil_yearday,
    "py-semver-bump-build-digitless": semver_bump_build,
}

if __name__ == "__main__":
    for tid in sys.argv[1:] or list(SPECS):
        if tid not in SPECS:
            sys.exit(f"no wrong-patch spec for {tid}")
        SPECS[tid]()
