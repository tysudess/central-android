package br.com.principaiscapas;

import android.graphics.Bitmap;

import java.util.HashSet;
import java.util.Set;

/** Rejeita capturas totalmente brancas/vazias antes de apresentá-las como capa. */
public final class CoverImageQuality {
    private CoverImageQuality() {}

    public static boolean isUsableCoverBitmap(Bitmap bitmap) {
        if (bitmap == null || bitmap.isRecycled() || bitmap.getWidth() < 300 || bitmap.getHeight() < 450) {
            return false;
        }
        final int columns = 32;
        final int rows = 48;
        int[] samples = new int[columns * rows];
        for (int y = 0; y < rows; y++) {
            int py = Math.min(bitmap.getHeight() - 1, (int) ((y + 0.5f) * bitmap.getHeight() / rows));
            for (int x = 0; x < columns; x++) {
                int px = Math.min(bitmap.getWidth() - 1, (int) ((x + 0.5f) * bitmap.getWidth() / columns));
                samples[y * columns + x] = bitmap.getPixel(px, py);
            }
        }
        return hasVisualContent(samples);
    }

    /** Método puro, também testável sem dispositivo Android. */
    public static boolean hasVisualContent(int[] argbSamples) {
        if (argbSamples == null || argbSamples.length < 32) return false;
        Set<Integer> tones = new HashSet<>();
        double sum = 0.0;
        double sumSquares = 0.0;
        int nonWhite = 0;
        for (int color : argbSamples) {
            int red = (color >> 16) & 0xff;
            int green = (color >> 8) & 0xff;
            int blue = color & 0xff;
            int luminance = (299 * red + 587 * green + 114 * blue) / 1000;
            sum += luminance;
            sumSquares += (double) luminance * luminance;
            if (luminance < 245) nonWhite++;
            tones.add(((red >> 4) << 8) | ((green >> 4) << 4) | (blue >> 4));
        }
        double mean = sum / argbSamples.length;
        double variance = Math.max(0.0, sumSquares / argbSamples.length - mean * mean);
        return tones.size() >= 8 && nonWhite >= Math.max(12, argbSamples.length / 80) && variance >= 45.0;
    }
}
