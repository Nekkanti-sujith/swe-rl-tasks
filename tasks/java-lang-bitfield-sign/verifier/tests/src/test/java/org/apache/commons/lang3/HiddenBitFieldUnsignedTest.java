package org.apache.commons.lang3;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Random;

import org.junit.jupiter.api.Test;

/** Hidden: BitField.getValue is unsigned for any contiguous mask and holder, int and long. */
class HiddenBitFieldUnsignedTest {

    private static int intMask(final Random rnd) {
        final int width = 1 + rnd.nextInt(32);
        final int shift = rnd.nextInt(33 - width);
        final int ones = width == 32 ? -1 : (1 << width) - 1;
        return ones << shift;
    }

    private static long longMask(final Random rnd) {
        final int width = 1 + rnd.nextInt(64);
        final int shift = rnd.nextInt(65 - width);
        final long ones = width == 64 ? -1L : (1L << width) - 1;
        return ones << shift;
    }

    @Test
    void intGetValueIsUnsigned() {
        final Random rnd = new Random(31L);
        for (int iter = 0; iter < 20000; iter++) {
            final int mask = intMask(rnd);
            final int holder = rnd.nextInt();
            final int expected = (holder & mask) >>> Integer.numberOfTrailingZeros(mask);
            assertEquals(expected, new BitField(mask).getValue(holder),
                "mask=" + Integer.toHexString(mask) + " holder=" + Integer.toHexString(holder));
        }
    }

    @Test
    void longGetValueIsUnsigned() {
        final Random rnd = new Random(63L);
        for (int iter = 0; iter < 20000; iter++) {
            final long mask = longMask(rnd);
            final long holder = rnd.nextLong();
            final long expected = (holder & mask) >>> Long.numberOfTrailingZeros(mask);
            assertEquals(expected, new BitField(mask).getValue(holder),
                "mask=" + Long.toHexString(mask) + " holder=" + Long.toHexString(holder));
        }
    }

    @Test
    void setThenGetRoundTrips() {
        final Random rnd = new Random(7L);
        for (int iter = 0; iter < 5000; iter++) {
            final long mask = longMask(rnd);
            final BitField field = new BitField(mask);
            final long width = mask >>> Long.numberOfTrailingZeros(mask);
            final long value = rnd.nextLong() & width;
            assertEquals(value, field.getValue(field.setValue(rnd.nextLong(), value)), "mask=" + Long.toHexString(mask));
        }
    }

    @Test
    void wideLongFieldsAboveThirtyTwoBits() {
        assertEquals(0xFFFFFFFFFFL, new BitField(0xFFFFFFFFFF000000L).getValue(-1L));
        assertEquals(-1L, new BitField(-1L).getValue(-1L));
    }
}
