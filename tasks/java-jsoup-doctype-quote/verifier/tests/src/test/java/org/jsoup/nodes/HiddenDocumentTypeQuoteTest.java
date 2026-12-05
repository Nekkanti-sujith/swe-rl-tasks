package org.jsoup.nodes;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Random;

import org.jsoup.Jsoup;
import org.jsoup.parser.Parser;
import org.junit.jupiter.api.Test;

/** Hidden: XML doctype system IDs with either quote round-trip, with or without a public ID. */
class HiddenDocumentTypeQuoteTest {

    private static String roundTrip(final String xml) {
        return Jsoup.parse(xml, "", Parser.xmlParser()).childNode(0).outerHtml();
    }

    private static String randomId(final Random rnd, final char quote) {
        final String alphabet = "abcxyz./-_:" + quote;
        final StringBuilder sb = new StringBuilder();
        final int n = 1 + rnd.nextInt(12);
        for (int i = 0; i < n; i++) {
            sb.append(alphabet.charAt(rnd.nextInt(alphabet.length())));
        }
        return sb.toString();
    }

    @Test
    void randomSystemIdsRoundTrip() {
        final Random rnd = new Random(838L);
        for (int iter = 0; iter < 2000; iter++) {
            final String sys = randomId(rnd, rnd.nextBoolean() ? '"' : '\'');
            final char delim = sys.indexOf('"') >= 0 ? '\'' : '"';
            final String sysPart = delim + sys + delim;
            final String xml = rnd.nextBoolean()
                ? "<!DOCTYPE root PUBLIC \"-//X//Y//EN\" " + sysPart + ">"
                : "<!DOCTYPE root SYSTEM " + sysPart + ">";
            assertEquals(xml, roundTrip(xml), "sys=" + sys);
        }
    }

    @Test
    void plainIdsUseDoubleQuotes() {
        assertEquals("<!DOCTYPE note SYSTEM \"note.dtd\">", roundTrip("<!DOCTYPE note SYSTEM 'note.dtd'>"));
        assertEquals("<!DOCTYPE x PUBLIC \"p\" \"s.dtd\">", roundTrip("<!DOCTYPE x PUBLIC 'p' 's.dtd'>"));
    }

    @Test
    void publicDoctypeWithQuoteInSystemId() {
        final String xml = "<!DOCTYPE r PUBLIC \"-//A//B//EN\" 'say\"hi\".dtd'>";
        assertEquals(xml, roundTrip(xml));
    }
}
