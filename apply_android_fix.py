from __future__ import annotations

import re
import sys
from pathlib import Path

TARGET = Path("app/src/main/java/br/com/principaiscapas/FrontPageBrowserResolver.java")
MARKER = "// CENTRAL_WP_CAPTURE_FIX_V2"

ISOLATE_METHOD = r'''    private static String buildIsolateScript(int index) {
        // Recria a página com a imagem escolhida e sinaliza quando os pixels
        // terminaram de carregar. Não presume que 900 ms sejam suficientes.
        return "(function(){var imgs=Array.prototype.slice.call(document.images||[]);var im=imgs[" + index + "];if(!im)return 'missing';" +
                "var src=im.currentSrc||im.src;var nw=im.naturalWidth||0,nh=im.naturalHeight||0;if(!src||nw<300||nh<450)return 'invalid';" +
                "document.documentElement.innerHTML='<head><meta name=\\\"viewport\\\" content=\\\"width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no\\\"><style>html,body{margin:0!important;padding:0!important;background:#fff!important;width:100%!important;min-height:100%!important;overflow:hidden!important}#pcCover{display:block!important;margin:0!important;padding:0!important;width:auto!important;height:auto!important;max-width:none!important;object-fit:contain!important;background:#fff!important}</style></head><body><img id=\\\"pcCover\\\"></body>';" +
                "var c=document.getElementById('pcCover');window.__pcCoverReady=false;c.onload=function(){window.__pcCoverReady=true};c.onerror=function(){window.__pcCoverReady=false};c.width=nw;c.height=nh;c.src=src;if(c.complete&&c.naturalWidth>=300&&c.naturalHeight>=450)window.__pcCoverReady=true;window.scrollTo(0,0);return src;})()";
    }

'''

CAPTURE_METHODS = r'''    private static void captureRendered(WebView web, ViewGroup root, Runnable cleanup,
                                        CountDownLatch latch, BrowserResult[] holder, Exception[] error,
                                        int index, int nw, int nh) {
        String isolate = buildIsolateScript(index);
        // O WebView começa fora da área visível, mas precisa de viewport real.
        // draw() abaixo renderiza no canvas local, portanto não depende de captura
        // da janela/da tela física.
        web.evaluateJavascript(isolate, ignored -> waitForIsolatedCover(
                web, cleanup, latch, holder, error, nw, nh, 0));
    }

    private static void waitForIsolatedCover(WebView web, Runnable cleanup,
                                             CountDownLatch latch, BrowserResult[] holder,
                                             Exception[] error, int nw, int nh, int attempt) {
        if (latch.getCount() == 0) return;
        web.evaluateJavascript(
                "(function(){var i=document.getElementById('pcCover');return !!(i&&i.complete&&i.naturalWidth>=300&&i.naturalHeight>=450);})()",
                raw -> {
                    if (latch.getCount() == 0) return;
                    if (!"true".equals(raw)) {
                        if (attempt < 28) {
                            MAIN.postDelayed(() -> waitForIsolatedCover(
                                    web, cleanup, latch, holder, error, nw, nh, attempt + 1), 250);
                        } else {
                            error[0] = new Exception("A imagem original não terminou de carregar; captura em branco descartada");
                            cleanup.run();
                            latch.countDown();
                        }
                        return;
                    }

                    MAIN.post(() -> {
                        if (latch.getCount() == 0) return;
                        try {
                            web.setAlpha(1f);
                            int captureW = Math.min(2200, Math.max(900, nw));
                            int captureH = Math.max(1100, Math.round(captureW * (nh / (float) Math.max(1, nw))));
                            if (captureH > 4200) {
                                captureH = 4200;
                                captureW = Math.max(700, Math.round(captureH * (nw / (float) Math.max(1, nh))));
                            }
                            ViewGroup.LayoutParams p = web.getLayoutParams();
                            if (p == null) p = new ViewGroup.LayoutParams(captureW, captureH);
                            p.width = captureW;
                            p.height = captureH;
                            web.setLayoutParams(p);
                            web.measure(View.MeasureSpec.makeMeasureSpec(captureW, View.MeasureSpec.EXACTLY),
                                    View.MeasureSpec.makeMeasureSpec(captureH, View.MeasureSpec.EXACTLY));
                            web.layout(0, 0, captureW, captureH);
                            web.invalidate();

                            Bitmap bmp = Bitmap.createBitmap(captureW, captureH, Bitmap.Config.ARGB_8888);
                            Canvas canvas = new Canvas(bmp);
                            canvas.drawColor(Color.WHITE);
                            web.draw(canvas);
                            if (!CoverImageQuality.isUsableCoverBitmap(bmp)) {
                                bmp.recycle();
                                throw new Exception("A captura da WebView ficou vazia/branca; imagem descartada");
                            }
                            holder[0] = new BrowserResult(bmp);
                        } catch (Exception ex) {
                            error[0] = ex;
                        } finally {
                            cleanup.run();
                            latch.countDown();
                        }
                    });
                });
    }

'''


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"Não foi possível aplicar {label}: esperado 1 trecho, encontrado {count}.")
    return text.replace(old, new, 1)


def main() -> int:
    if not TARGET.is_file():
        print(f"ERRO: execute este script na raiz do repositório central-android. Arquivo não encontrado: {TARGET}")
        return 2
    helper_target = Path("app/src/main/java/br/com/principaiscapas/CoverImageQuality.java")
    test_target = Path("app/src/test/java/br/com/principaiscapas/CoverImageQualityTest.java")
    if not helper_target.is_file() or not test_target.is_file():
        print("ERRO: extraia também os arquivos app/src/... incluídos no ZIP antes de executar o script.")
        return 2
    source = TARGET.read_text(encoding="utf-8")
    if MARKER in source:
        print("A correção V2 já está aplicada; nenhum arquivo foi alterado.")
        return 0

    # A WebView não deve iniciar em 2x2: isso altera o viewport responsivo do site
    # e prejudica lazy-load e a seleção do arquivo principal.
    source = replace_once(
        source,
        "ViewGroup.LayoutParams lp = new ViewGroup.LayoutParams(2, 2);\n            root.addView(web, lp);",
        "ViewGroup.LayoutParams lp = new ViewGroup.LayoutParams(1200, 1600);\n            root.addView(web, lp);\n            web.measure(View.MeasureSpec.makeMeasureSpec(1200, View.MeasureSpec.EXACTLY),\n                    View.MeasureSpec.makeMeasureSpec(1600, View.MeasureSpec.EXACTLY));\n            web.layout(0, 0, 1200, 1600);",
        "viewport inicial do WebView",
    )
    source = replace_once(source, "web.setAlpha(0.02f);", "web.setAlpha(1f);", "opacidade da WebView")

    # Substitui o isolamento e a captura por uma espera real do evento de carga.
    start = source.find("    private static String buildIsolateScript(int index) {")
    end = source.find("    private static void captureRendered(", start)
    if start < 0 or end < 0:
        raise RuntimeError("Não encontrei os limites de buildIsolateScript/captureRendered; arquivo não foi gravado.")
    source = source[:start] + ISOLATE_METHOD + source[end:]

    start = source.find("    private static void captureRendered(")
    end = source.find("    private static Bitmap downloadDirectBitmap(", start)
    if start < 0 or end < 0:
        raise RuntimeError("Não encontrei os limites de captureRendered/downloadDirectBitmap; arquivo não foi gravado.")
    source = source[:start] + CAPTURE_METHODS + source[end:]

    old_decode = """            Bitmap b = BitmapFactory.decodeStream(in);
            if (b == null) throw new Exception(\"imagem direta inválida\");
            return b;"""
    new_decode = """            Bitmap b = BitmapFactory.decodeStream(in);
            if (b == null) throw new Exception(\"imagem direta inválida\");
            if (!CoverImageQuality.isUsableCoverBitmap(b)) {
                b.recycle();
                throw new Exception(\"imagem direta sem conteúdo visual; possível placeholder branco\");
            }
            return b;"""
    source = replace_once(source, old_decode, new_decode, "validação do download direto")
    source = replace_once(
        source,
        "public final class FrontPageBrowserResolver {",
        "public final class FrontPageBrowserResolver {\n    " + MARKER,
        "marcador de aplicação",
    )
    TARGET.write_text(source, encoding="utf-8", newline="")
    print(f"Correção aplicada: {TARGET}")
    print("Agora a WebView inicia com viewport real, aguarda o carregamento completo e rejeita imagens sem conteúdo visual.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
