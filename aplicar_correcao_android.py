from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "app/src/main/java/br/com/principaiscapas/FrontPageBrowserResolver.java"

REPLACEMENTS = [
    (
        '                if (r == null || r.bitmap == null) continue;\n',
        '''                if (r == null || r.bitmap == null) continue;

                if ("THE WASHINGTON POST".equalsIgnoreCase(name)
                        && !FrontPageImageIntegrity.isUsable(r.bitmap)) {
                    r.bitmap.recycle();
                    throw new Exception("FrontPages retornou uma captura vazia ou sem conteúdo; capa rejeitada");
                }
''',
    ),
    (
        '            web.setAlpha(0.02f);\n',
        '''            // Mantém o WebView fora da tela, mas com opacidade total e viewport real.
            web.setAlpha(1f);
''',
    ),
    (
        '            ViewGroup.LayoutParams lp = new ViewGroup.LayoutParams(2, 2);\n',
        '''            int viewportWidth = Math.max(1000, Math.min(1600, activity.getResources().getDisplayMetrics().widthPixels));
            int viewportHeight = Math.max(1400, Math.min(2200, activity.getResources().getDisplayMetrics().heightPixels * 2));
            ViewGroup.LayoutParams lp = new ViewGroup.LayoutParams(viewportWidth, viewportHeight);
''',
    ),
    (
        '''                                            if (bmp == null || bmp.getWidth() < 700 || bmp.getHeight() < 950)
                                                throw new Exception("arquivo direto não é uma capa completa");
''',
        '''                                            if (bmp == null || bmp.getWidth() < 700 || bmp.getHeight() < 950
                                                    || !FrontPageImageIntegrity.isUsable(bmp)) {
                                                if (bmp != null && !bmp.isRecycled()) bmp.recycle();
                                                throw new Exception("arquivo direto não é uma capa completa ou contém pixels vazios");
                                            }
''',
    ),
    (
        '''                                        if (bmp == null || bmp.getWidth() < 700 || bmp.getHeight() < 950)
                                            throw new Exception("arquivo direto não é uma capa completa");
''',
        '''                                        if (bmp == null || bmp.getWidth() < 700 || bmp.getHeight() < 950
                                                || !FrontPageImageIntegrity.isUsable(bmp)) {
                                            if (bmp != null && !bmp.isRecycled()) bmp.recycle();
                                            throw new Exception("arquivo direto não é uma capa completa ou contém pixels vazios");
                                        }
''',
    ),
    (
        '                ViewGroup.LayoutParams p = web.getLayoutParams();\n',
        '''                web.setTranslationX(0f);
                web.setTranslationY(0f);
                web.setAlpha(1f);
                web.setVisibility(View.VISIBLE);
                ViewGroup.LayoutParams p = web.getLayoutParams();
''',
    ),
    (
        '''                Canvas canvas = new Canvas(bmp); canvas.drawColor(Color.WHITE); web.draw(canvas);
                holder[0] = new BrowserResult(bmp);
''',
        '''                Canvas canvas = new Canvas(bmp); canvas.drawColor(Color.WHITE); web.draw(canvas);
                if (!FrontPageImageIntegrity.isUsable(bmp)) {
                    bmp.recycle();
                    throw new Exception("a captura do FrontPages ficou vazia; imagem original não pôde ser recuperada");
                }
                holder[0] = new BrowserResult(bmp);
''',
    ),
]


def main() -> int:
    if not TARGET.is_file():
        print("ERRO: não encontrei app/src/main/java/br/com/principaiscapas/FrontPageBrowserResolver.java.")
        print("Execute este script na raiz do repositório central-android.")
        return 2
    source = TARGET.read_text(encoding="utf-8")
    if "FrontPageImageIntegrity.isUsable" in source and "viewportWidth" in source:
        print("Integração de validação/captura já está instalada; nenhum arquivo foi alterado.")
        return 0

    updated = source
    missing = []
    for old, new in REPLACEMENTS:
        count = updated.count(old)
        if count != 1:
            missing.append((old.splitlines()[0][:90], count))
        else:
            updated = updated.replace(old, new, 1)
    if missing:
        print("ERRO: não encontrei todos os trechos esperados. Nada foi alterado:")
        for snippet, count in missing:
            print(f"- ocorrência(s) {count}: {snippet}")
        return 3
    TARGET.write_text(updated, encoding="utf-8")
    print("Correção Android aplicada em FrontPageBrowserResolver.java.")
    print("Os arquivos novos do ZIP devem permanecer nas pastas app/src/main e app/src/test.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
