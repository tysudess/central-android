package br.com.principaiscapas;

import org.junit.Test;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class FrontPageImageIntegrityTest {
    @Test
    public void rejectsPureWhiteWebViewCapture() {
        int[] pixels = new int[96 * 128];
        java.util.Arrays.fill(pixels, 0xffffffff);
        assertFalse(FrontPageImageIntegrity.hasVisualContent(pixels));
    }

    @Test
    public void acceptsNewspaperLikeImageWithoutOcr() {
        int width = 96;
        int height = 128;
        int[] pixels = new int[width * height];
        java.util.Arrays.fill(pixels, 0xffffffff);
        for (int y = 15; y < 118; y += 4) {
            for (int x = 5; x < 88; x++) {
                if ((x + y) % 7 != 0) pixels[y * width + x] = 0xff202020;
            }
        }
        for (int y = 24; y < 70; y++) {
            for (int x = 58; x < 90; x++) pixels[y * width + x] = 0xff315f91;
        }
        assertTrue(FrontPageImageIntegrity.hasVisualContent(pixels));
    }

    @Test
    public void acceptsGrayscaleNewspaperPages() {
        int width = 96;
        int height = 128;
        int[] pixels = new int[width * height];
        java.util.Arrays.fill(pixels, 0xffffffff);
        for (int y = 12; y < 122; y += 5) {
            for (int x = 6; x < 90; x++) {
                if ((x + y) % 8 != 0) pixels[y * width + x] = 0xff111111;
            }
        }
        assertTrue(FrontPageImageIntegrity.hasVisualContent(pixels));
    }

    @Test
    public void rejectsSmallAmountOfNoiseOnWhiteBackground() {
        int[] pixels = new int[96 * 128];
        java.util.Arrays.fill(pixels, 0xffffffff);
        for (int i = 0; i < 5; i++) pixels[i] = 0xff777777;
        assertFalse(FrontPageImageIntegrity.hasVisualContent(pixels));
    }
}
