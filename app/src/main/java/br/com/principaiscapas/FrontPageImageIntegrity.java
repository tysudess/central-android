package br.com.principaiscapas;

import android.graphics.Bitmap;

/**
 * Valida o conteúdo visual de uma capa sem depender de OCR.
 * Evita que uma WebView fora do viewport produza uma imagem branca que seja
 * salva como se fosse a primeira página do jornal.
 */
public final class FrontPageImageIntegrity {
    private FrontPageImageIntegrity() {}

    public static boolean isUsable(Bitmap bitmap) {
        if (bitmap == null || bitmap.isRecycled()) return false;
        if (bitmap.getWidth() < 300 || bitmap.getHeight() < 450) return false;
        return hasVisualContent(sample(bitmap));
    }

    private static int[] sample(Bitmap bitmap) {
        final int columns = 96;
        final int rows = 128;
        int[] pixels = new int[columns * rows];
        for (int y = 0; y < rows; y++) {
            int sourceY = Math.min(bitmap.getHeight() - 1,
                    Math.round((y + 0.5f) * bitmap.getHeight() / rows));
            for (int x = 0; x < columns; x++) {
                int sourceX = Math.min(bitmap.getWidth() - 1,
                        Math.round((x + 0.5f) * bitmap.getWidth() / columns));
                pixels[y * columns + x] = bitmap.getPixel(sourceX, sourceY);
            }
        }
        return pixels;
    }

    /** Método puro para testes unitários; pixels em formato ARGB. */
    public static boolean hasVisualContent(int[] pixels) {
        if (pixels == null || pixels.length == 0) return false;
        int ink = 0;
        boolean[] tones = new boolean[16];
        int toneCount = 0;
        for (int color : pixels) {
            int red = (color >> 16) & 0xff;
            int green = (color >> 8) & 0xff;
            int blue = color & 0xff;
            int luminance = (299 * red + 587 * green + 114 * blue) / 1000;
            int bucket = Math.min(15, luminance / 16);
            if (!tones[bucket]) {
                tones[bucket] = true;
                toneCount++;
            }
            int saturation = Math.max(red, Math.max(green, blue))
                    - Math.min(red, Math.min(green, blue));
            if (luminance < 242 || (saturation > 24 && luminance < 249)) ink++;
        }
        // Uma capa real apresenta masthead, texto e/ou fotografia. Um bitmap
        // uniforme (em geral branco, vindo de captura vazia) não passa.
        int minimumInk = Math.max(12, (int) Math.ceil(pixels.length * 0.003));
        return ink >= minimumInk && toneCount >= 2;
    }
}
