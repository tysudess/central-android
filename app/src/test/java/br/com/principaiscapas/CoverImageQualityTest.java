package br.com.principaiscapas;

import org.junit.Test;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class CoverImageQualityTest {
    @Test public void rejectsPureWhiteCapture() {
        int[] pixels = new int[32 * 48];
        java.util.Arrays.fill(pixels, 0xffffffff);
        assertFalse(CoverImageQuality.hasVisualContent(pixels));
    }

    @Test public void rejectsUniformGrayPlaceholder() {
        int[] pixels = new int[32 * 48];
        java.util.Arrays.fill(pixels, 0xffeeeeee);
        assertFalse(CoverImageQuality.hasVisualContent(pixels));
    }

    @Test public void acceptsNewspaperLikeBlackTextOnWhitePage() {
        int[] pixels = new int[32 * 48];
        java.util.Arrays.fill(pixels, 0xffffffff);
        for (int y = 3; y < 44; y++) {
            for (int x = 3; x < 29; x++) {
                if ((x + y) % 7 == 0 || (x % 6 == 0 && y % 3 != 0)) {
                    int gray = 18 + ((x * 13 + y * 5) % 14) * 14;
                    pixels[y * 32 + x] = 0xff000000 | (gray << 16) | (gray << 8) | gray;
                }
            }
        }
        assertTrue(CoverImageQuality.hasVisualContent(pixels));
    }
}
