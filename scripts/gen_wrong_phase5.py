#!/usr/bin/env python3
"""Wrong patches for the last 10 tasks (4 Python, 6 Java). Same helpers as gen_wrong.py."""
import sys

from gen_wrong import ROOT, make, mw, replace_nth


def toolz_interpose():
    t, f = "py-toolz-interpose-empty", "toolz/itertoolz.py"
    a = "    inposed = concat(zip(itertools.repeat(el), seq))\n"
    make(t, "1-hardcoded", f, [(a, "    if seq == []:\n        return iter([])\n" + a, 1)])
    make(t, "2-partial", f, [(a, "    if not seq:\n        return iter([])\n" + a, 1)])
    make(t, "3-edge-case", f, [(a, "    seq = list(seq)\n    if len(seq) < 2:\n        return iter([])\n" + a, 1)])


def pyparsing_datetime():
    t, f = "py-pyparsing-datetime-fraction", "pyparsing/common.py"
    us = "int((second % 1) * 1000)"
    make(t, "1-hardcoded", f, [(us, "450000 if abs(second % 1 - 0.45) < 1e-9 else int((second % 1) * 1000)", 1)])
    make(t, "2-partial", f, [(us, "int(round((second % 1) * 1000)) * 1000", 1)])
    make(t, "3-edge-case", f, [(us, "int((second % 1) * 1_000_000)", 1)])


def marshmallow_url():
    t, f = "py-marshmallow-url-fragment", "src/marshmallow/validate.py"
    r = 'relative_part = r"(?:/?|[/?]\\S+)\\Z"'
    make(t, "1-hardcoded", f, [(r, 'relative_part = r"(?:/?|[/?]\\S+|#frag(?:ment)?)\\Z"', 1)])
    make(t, "2-partial", f, [(r, 'relative_part = r"(?:/?|[/?]\\S+|#\\w+)\\Z"', 1)])
    make(t, "3-edge-case", f, [(r, 'relative_part = r"(?:/?|[/?#].+)\\Z"', 1)])


def tabulate_wrap():
    t, f = "py-tabulate-wrap-wide-char", "tabulate/__init__.py"
    w = ("            while i <= len(stripped_chunk) and self._len(stripped_chunk[:i]) <= space_left:\n"
         "                i = i + 1\n")
    make(t, "1-hardcoded", f, [(w, w + '            if i == 1 and stripped_chunk[:1] in ("\\ud55c", "\\uae00"):\n'
                                       "                i = 2\n", 1)])
    make(t, "2-partial", f, [(w, w + "            if _ansi_codes.search(chunk) is None:\n"
                                     "                i = max(i, 2)\n", 1)])
    make(t, "3-edge-case", f, [(w, w + "            i = max(i, 3)\n", 1)])


LANG = "src/main/java/org/apache/commons/lang3/"


def java_split():
    t, f = "java-lang-split-trailing-empty", LANG + "StringUtils.java"
    a = "                substrings.add(str.substring(beg));\n                end = len;\n"

    def guarded(cond):
        return (f"                if ({cond}) {{\n"
                "                    substrings.add(str.substring(beg));\n                }\n"
                "                end = len;\n")
    make(t, "1-hardcoded", f, [(a, guarded('preserveAllTokens || !(str.endsWith(":") || str.endsWith("-!-"))'), 1)])
    make(t, "2-partial", f, [(a, guarded("preserveAllTokens || beg < len || separatorLength > 1"), 1)])
    make(t, "3-edge-case", f, [(a, guarded("preserveAllTokens || beg < len - 1"), 1)])


def java_indexofdifference():
    t, f = "java-lang-indexofdifference-surrogate", LANG + "StringUtils.java"
    arr = "        if (firstDiff == -1 && shortestStrLen != longestStrLen) {\n"
    two = "        if (i < cs2.length() || i < cs1.length()) {\n"
    arr_fix = ("        if (firstDiff > 0 && Character.isLowSurrogate(css[0].charAt(firstDiff))\n"
               "                && Character.isHighSurrogate(css[0].charAt(firstDiff - 1))) {\n"
               "            firstDiff--;\n        }\n")
    two_fix = ("        if (i > 0 && i < cs1.length() && i < cs2.length() && Character.isHighSurrogate(cs1.charAt(i - 1))\n"
               "                && (Character.isLowSurrogate(cs1.charAt(i)) || Character.isLowSurrogate(cs2.charAt(i)))) {\n"
               "            i--;\n        }\n")
    make(t, "1-hardcoded", f, [
        (arr, "        if (firstDiff == 1 && css[0].charAt(0) == '\\uD801') {\n            firstDiff = 0;\n        }\n" + arr, 1),
        (two, "        if (i == 1 && cs1.length() > 1 && cs1.charAt(0) == '\\uD801') {\n            i = 0;\n        }\n" + two, 1)])
    make(t, "2-partial", f, [(two, two_fix + two, 1)])
    head = ("    public static int indexOfDifference(final CharSequence cs1, final CharSequence cs2) {\n"
            "        if (cs1 == cs2) {\n            return INDEX_NOT_FOUND;\n        }\n")
    make(t, "3-edge-case", f, [
        (arr, arr_fix + arr, 1),
        (head, head + "        if (cs1 != null || cs2 != null) {\n"
                      "            final String s1 = cs1.toString();\n"
                      "            final String s2 = cs2.toString();\n"
                      "            int k = 0;\n"
                      "            while (k < s1.length() && k < s2.length() && s1.codePointAt(k) == s2.codePointAt(k)) {\n"
                      "                k += Character.charCount(s1.codePointAt(k));\n"
                      "            }\n"
                      "            return k == s1.length() && k == s2.length() ? INDEX_NOT_FOUND : k;\n"
                      "        }\n", 1)])


def java_bitfield():
    t, f = "java-lang-bitfield-sign", LANG + "BitField.java"
    r = "        return getRawValue(holder) >> shiftCount;\n"  # occurrence 0 = int, 1 = long

    def two_edits(kind, int_new, long_new):
        mw("start", t)
        g = ROOT / ".scratch" / t / f
        src = g.read_text()
        if src.count(r) != 2:
            sys.exit(f"{t} {kind}: expected 2 matches")
        src = replace_nth(src, r, int_new, {0})
        if long_new:
            src = src.replace(r, long_new)
        g.write_text(src)
        print(mw("save", t, kind))
    two_edits("1-hardcoded",
              "        final int raw = getRawValue(holder);\n"
              "        return raw == 0x80000000 || raw == 0xFF000000 ? raw >>> shiftCount : raw >> shiftCount;\n",
              "        final long raw = getRawValue(holder);\n"
              "        return raw == 0x8000000000000000L || raw == 0xF000000000000000L ? raw >>> shiftCount : raw >> shiftCount;\n")
    two_edits("2-partial", "        return getRawValue(holder) >>> shiftCount;\n", None)
    two_edits("3-edge-case", "        return getRawValue(holder) >>> shiftCount;\n",
              "        return (getRawValue(holder) >>> shiftCount) & 0xFFFFFFFFL;\n")


def java_bag():
    t = "java-collections-bag-retainall"
    f = "src/main/java/org/apache/commons/collections4/bag/AbstractMapBag.java"
    old = ("            if (1 <= otherCount && otherCount <= myCount) {\n"
           "                excess.add(current, myCount - otherCount);\n"
           "            } else {\n"
           "                excess.add(current, myCount);\n"
           "            }\n")
    make(t, "1-hardcoded", f, [(old, old.replace(
        "} else {", "} else if (!(myCount == 2 && otherCount == 5) && !(myCount == 3 && otherCount == 10)) {"), 1)])
    make(t, "2-partial", f, [(old, "            if (1 <= otherCount && otherCount <= myCount) {\n"
                                   "                excess.add(current, myCount - otherCount);\n"
                                   "            }\n", 1)])
    make(t, "3-edge-case", f, [(old, "            if (1 < otherCount && otherCount <= myCount) {\n"
                                     "                excess.add(current, myCount - otherCount);\n"
                                     "            } else if (otherCount <= 1) {\n"
                                     "                excess.add(current, myCount);\n"
                                     "            }\n", 1)])


def java_csv():
    t, f = "java-csv-trailing-empty-quoted", "src/main/java/org/apache/commons/csv/CSVParser.java"
    c = "        if (lastRecord && input.isEmpty() && format.getTrailingDelimiter()) {\n"
    make(t, "1-hardcoded", f, [(c, "        if (lastRecord && input.isEmpty() && format.getTrailingDelimiter()"
                                   " && !(reusableToken.isQuoted && recordList.size() == 2)) {\n", 1)])
    make(t, "2-partial", f, [(c, "        if (lastRecord && input.isEmpty() && format.getTrailingDelimiter()"
                                 " && !(reusableToken.isQuoted && reusableToken.type == Token.Type.EOF)) {\n", 1)])
    make(t, "3-edge-case", f, [(c, "        if (lastRecord && reusableToken.content.length() == 0 && format.getTrailingDelimiter()"
                                   " && !reusableToken.isQuoted) {\n", 1)])


def java_jsoup():
    t, f = "java-jsoup-doctype-quote", "src/main/java/org/jsoup/nodes/DocumentType.java"
    old = ("        if (has(SystemId))\n"
           "            accum.append(\" \\\"\").append(attr(SystemId)).append('\"');\n")

    def body(choice):
        return ("        if (has(SystemId)) {\n"
                "            String systemId = attr(SystemId);\n"
                f"            char quote = {choice};\n"
                "            accum.append(' ').append(quote).append(systemId).append(quote);\n"
                "        }\n")
    make(t, "1-hardcoded", f, [(old, body("systemId.equals(\"a\\\"b.dtd\") ? '\\'' : '\"'"), 1)])
    make(t, "2-partial", f, [(old, body("!has(PublicId) && systemId.indexOf('\"') >= 0 ? '\\'' : '\"'"), 1)])
    make(t, "3-edge-case", f, [(old, body("systemId.indexOf('\\'') < 0 ? '\\'' : '\"'"), 1)])


SPECS = {
    "py-toolz-interpose-empty": toolz_interpose,
    "py-pyparsing-datetime-fraction": pyparsing_datetime,
    "py-marshmallow-url-fragment": marshmallow_url,
    "py-tabulate-wrap-wide-char": tabulate_wrap,
    "java-lang-split-trailing-empty": java_split,
    "java-lang-indexofdifference-surrogate": java_indexofdifference,
    "java-lang-bitfield-sign": java_bitfield,
    "java-collections-bag-retainall": java_bag,
    "java-csv-trailing-empty-quoted": java_csv,
    "java-jsoup-doctype-quote": java_jsoup,
}

if __name__ == "__main__":
    for tid in sys.argv[1:] or list(SPECS):
        if tid not in SPECS:
            sys.exit(f"no wrong-patch spec for {tid}")
        SPECS[tid]()
