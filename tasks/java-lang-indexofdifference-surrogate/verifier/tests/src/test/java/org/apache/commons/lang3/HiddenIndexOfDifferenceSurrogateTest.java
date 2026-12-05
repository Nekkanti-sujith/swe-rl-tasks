package org.apache.commons.lang3;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Random;

import org.junit.jupiter.api.Test;

/** Hidden: indexOfDifference / difference / getCommonPrefix never split a surrogate pair. */
class HiddenIndexOfDifferenceSurrogateTest {

    private static final int[] CODE_POINTS = {
        'X', 'Y', 'a', 0x10400, 0x10401, 0x10402, 0x1F600, 0x1F601, 0x1F64F, 0x20000, 0x20001};

    private static String randomString(final Random rnd) {
        final StringBuilder sb = new StringBuilder();
        final int n = rnd.nextInt(5);
        for (int i = 0; i < n; i++) {
            sb.appendCodePoint(CODE_POINTS[rnd.nextInt(CODE_POINTS.length)]);
        }
        return sb.toString();
    }

    private static int oracle(final String a, final String b) {
        int i = 0;
        while (i < a.length() && i < b.length()) {
            final int ca = a.codePointAt(i);
            if (ca != b.codePointAt(i)) {
                return i;
            }
            i += Character.charCount(ca);
        }
        return a.length() == b.length() ? -1 : i;
    }

    @Test
    void twoStringsMatchCodePointOracle() {
        final Random rnd = new Random(1205L);
        for (int iter = 0; iter < 5000; iter++) {
            final String prefix = randomString(rnd);
            final String a = prefix + randomString(rnd);
            final String b = prefix + randomString(rnd);
            final int expected = oracle(a, b);
            final String msg = "a=" + a + " b=" + b;
            assertEquals(expected, StringUtils.indexOfDifference(a, b), msg);
            assertEquals(expected, StringUtils.indexOfDifference(new String[] {a, b}), msg);
            assertEquals(expected == -1 ? "" : b.substring(expected), StringUtils.difference(a, b), msg);
            assertEquals(expected == -1 ? a : a.substring(0, expected), StringUtils.getCommonPrefix(a, b), msg);
        }
    }

    @Test
    void threeStringsUseSmallestDifference() {
        final Random rnd = new Random(77L);
        for (int iter = 0; iter < 3000; iter++) {
            final String prefix = randomString(rnd);
            final String a = prefix + randomString(rnd);
            final String b = prefix + randomString(rnd);
            final String c = prefix + randomString(rnd);
            int expected = -1;
            for (final int d : new int[] {oracle(a, b), oracle(a, c), oracle(b, c)}) {
                if (d != -1 && (expected == -1 || d < expected)) {
                    expected = d;
                }
            }
            assertEquals(expected, StringUtils.indexOfDifference(new String[] {a, b, c}), a + "|" + b + "|" + c);
        }
    }

    @Test
    void emojiPairsSharingHighSurrogate() {
        final String smile = new String(Character.toChars(0x1F600));
        final String grin = new String(Character.toChars(0x1F601));
        assertEquals(0, StringUtils.indexOfDifference(smile, grin));
        assertEquals(grin, StringUtils.difference(smile, grin));
        assertEquals("", StringUtils.getCommonPrefix(smile, grin));
        assertEquals(1, StringUtils.indexOfDifference("a" + smile, "a" + grin));
        assertEquals("a", StringUtils.getCommonPrefix("a" + smile, "a" + grin));
    }

    @Test
    void nullAndEqualInputsUnchanged() {
        assertEquals(-1, StringUtils.indexOfDifference((CharSequence) null, (CharSequence) null));
        assertEquals(0, StringUtils.indexOfDifference(null, "abc"));
        assertEquals(-1, StringUtils.indexOfDifference("same", "same"));
    }
}
