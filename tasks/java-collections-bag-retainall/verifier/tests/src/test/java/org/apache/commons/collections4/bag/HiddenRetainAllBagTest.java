package org.apache.commons.collections4.bag;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import org.apache.commons.collections4.Bag;
import org.junit.jupiter.api.Test;

/** Hidden: retainAll keeps min(myCount, otherCount) copies. Named *BagTest to match the task's surefire pattern. */
class HiddenRetainAllBagTest {

    private static final String[] KEYS = {"A", "B", "C", "D", "E"};

    private static Bag<String> newBag(final boolean tree) {
        return tree ? new TreeBag<>() : new HashBag<>();
    }

    @Test
    void randomCountsKeepMinimum() {
        final Random rnd = new Random(42L);
        for (int iter = 0; iter < 3000; iter++) {
            final Bag<String> mine = newBag(rnd.nextBoolean());
            final Bag<String> other = newBag(rnd.nextBoolean());
            final int[] myCounts = new int[KEYS.length];
            final int[] otherCounts = new int[KEYS.length];
            for (int k = 0; k < KEYS.length; k++) {
                myCounts[k] = rnd.nextInt(5);
                otherCounts[k] = rnd.nextInt(5);
                if (myCounts[k] > 0) {
                    mine.add(KEYS[k], myCounts[k]);
                }
                if (otherCounts[k] > 0) {
                    other.add(KEYS[k], otherCounts[k]);
                }
            }
            final boolean changed = mine.retainAll(other);
            boolean expectChange = false;
            int expectedSize = 0;
            for (int k = 0; k < KEYS.length; k++) {
                final int keep = Math.min(myCounts[k], otherCounts[k]);
                expectChange |= keep != myCounts[k];
                expectedSize += keep;
                assertEquals(keep, mine.getCount(KEYS[k]), "key " + KEYS[k] + " iter " + iter);
            }
            assertEquals(expectedSize, mine.size(), "size, iter " + iter);
            assertEquals(expectChange, changed, "return value, iter " + iter);
        }
    }

    @Test
    void retainAllWithPlainCollection() {
        final Bag<String> mine = new HashBag<>();
        mine.add("A", 3);
        mine.add("B", 2);
        mine.add("C", 1);
        final List<String> other = new ArrayList<>();
        other.add("A");
        other.add("B");
        other.add("B");
        other.add("B");
        mine.retainAll(other);
        assertEquals(1, mine.getCount("A"));
        assertEquals(2, mine.getCount("B"));
        assertEquals(0, mine.getCount("C"));
    }

    @Test
    void otherHasExactlyOneCopy() {
        final Bag<String> mine = new TreeBag<>();
        mine.add("A", 4);
        final Bag<String> other = new HashBag<>();
        other.add("A", 1);
        mine.retainAll(other);
        assertEquals(1, mine.getCount("A"));
    }
}
