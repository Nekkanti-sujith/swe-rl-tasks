package org.apache.commons.lang3;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import org.junit.jupiter.api.Test;

/** Hidden: splitByWholeSeparator drops all empty tokens for any separator; PreserveAllTokens keeps them. */
class HiddenSplitByWholeSeparatorTest {

    private static final String[] SEPARATORS = {":", "::", "-!-", "#", "ab", "xyz"};

    private static List<String> allTokens(final String str, final String sep) {
        final List<String> out = new ArrayList<>();
        int beg = 0;
        int idx;
        while ((idx = str.indexOf(sep, beg)) >= 0) {
            out.add(str.substring(beg, idx));
            beg = idx + sep.length();
        }
        out.add(str.substring(beg));
        return out;
    }

    private static String randomString(final Random rnd, final String sep) {
        final String[] parts = {"a", "b", "c", "ab", sep, sep, sep};
        final StringBuilder sb = new StringBuilder();
        final int n = 1 + rnd.nextInt(8);
        for (int i = 0; i < n; i++) {
            sb.append(parts[rnd.nextInt(parts.length)]);
        }
        return sb.toString();
    }

    @Test
    void randomInputsMatchReferenceSemantics() {
        final Random rnd = new Random(20261205L);
        for (int iter = 0; iter < 3000; iter++) {
            final String sep = SEPARATORS[rnd.nextInt(SEPARATORS.length)];
            final String str = randomString(rnd, sep);
            final List<String> all = allTokens(str, sep);
            final List<String> nonEmpty = new ArrayList<>();
            for (final String t : all) {
                if (!t.isEmpty()) {
                    nonEmpty.add(t);
                }
            }
            final String msg = "str=" + str + " sep=" + sep;
            assertArrayEquals(nonEmpty.toArray(new String[0]), StringUtils.splitByWholeSeparator(str, sep), msg);
            assertArrayEquals(all.toArray(new String[0]), StringUtils.splitByWholeSeparatorPreserveAllTokens(str, sep), msg);
        }
    }

    @Test
    void trailingSeparatorWithAnySeparator() {
        assertArrayEquals(new String[] {"x"}, StringUtils.splitByWholeSeparator("x#", "#"));
        assertArrayEquals(new String[] {"x", "y"}, StringUtils.splitByWholeSeparator("x::y::", "::"));
        assertArrayEquals(new String[] {"q"}, StringUtils.splitByWholeSeparator("qxyzxyz", "xyz"));
        assertArrayEquals(new String[] {}, StringUtils.splitByWholeSeparator("##", "#"));
        assertArrayEquals(new String[] {"", "", ""}, StringUtils.splitByWholeSeparatorPreserveAllTokens("##", "#"));
    }

    @Test
    void lastTokenOfOneCharacterIsKept() {
        assertArrayEquals(new String[] {"a", "b"}, StringUtils.splitByWholeSeparator("a:b", ":"));
        assertArrayEquals(new String[] {"ab", "c"}, StringUtils.splitByWholeSeparator("ab-!-c", "-!-"));
    }
}
