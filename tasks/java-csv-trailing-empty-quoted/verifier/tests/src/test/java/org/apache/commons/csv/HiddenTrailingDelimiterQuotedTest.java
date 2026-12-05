package org.apache.commons.csv;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

import org.junit.jupiter.api.Test;

/** Hidden: with trailingDelimiter only a real trailing delimiter's empty field is dropped; quoted "" is kept. */
class HiddenTrailingDelimiterQuotedTest {

    private static List<List<String>> parse(final String input, final CSVFormat format) throws Exception {
        final List<List<String>> out = new ArrayList<>();
        try (CSVParser parser = CSVParser.parse(input, format)) {
            for (final CSVRecord r : parser) {
                final List<String> fields = new ArrayList<>();
                for (final String v : r) {
                    fields.add(v);
                }
                out.add(fields);
            }
        }
        return out;
    }

    @Test
    void randomRecords() throws Exception {
        final CSVFormat trailing = CSVFormat.DEFAULT.builder().setTrailingDelimiter(true).get();
        final Random rnd = new Random(609L);
        for (int iter = 0; iter < 2000; iter++) {
            final int records = 1 + rnd.nextInt(3);
            final StringBuilder input = new StringBuilder();
            final List<List<String>> expected = new ArrayList<>();
            for (int r = 0; r < records; r++) {
                final int n = 1 + rnd.nextInt(5);
                final List<String> fields = new ArrayList<>();
                for (int i = 0; i < n; i++) {
                    if (i > 0) {
                        input.append(',');
                    }
                    if (rnd.nextInt(3) == 0) {
                        input.append("\"\"");
                        fields.add("");
                    } else {
                        final String v = "v" + rnd.nextInt(100);
                        input.append(v);
                        fields.add(v);
                    }
                }
                if (rnd.nextBoolean()) {
                    input.append(',');
                }
                if (r < records - 1) {
                    input.append("\r\n");
                }
                expected.add(fields);
            }
            assertEquals(expected, parse(input.toString(), trailing), "input=" + input);
        }
    }

    @Test
    void quotedEmptyAfterTrailingStyleInput() throws Exception {
        final CSVFormat trailing = CSVFormat.DEFAULT.builder().setTrailingDelimiter(true).get();
        assertEquals(1, parse("\"\"", trailing).get(0).size());
        assertEquals(1, parse("\"\",", trailing).get(0).size());
        assertEquals(4, parse("x,\"\",y,\"\"\r\nz", trailing).get(0).size());
    }

    @Test
    void trimmedBlankTrailingFieldStillDropped() throws Exception {
        final CSVFormat format = CSVFormat.DEFAULT.builder().setTrailingDelimiter(true).setTrim(true).get();
        final List<String> rec = parse("a,b,   ", format).get(0);
        assertEquals(2, rec.size(), rec.toString());
    }
}
