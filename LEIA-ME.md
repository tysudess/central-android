# Correção da captura de capas — Android

Base revisada: `tysudess/central-android`, branch `main`, commit `12fb8253f986db6e4eec89c73afa185ecb55a918`.

1. Extraia o ZIP na raiz do repositório `central-android`.
2. Execute `python apply_android_fix.py` na raiz do repositório.
3. Confira o arquivo modificado `app/src/main/java/br/com/principaiscapas/FrontPageBrowserResolver.java`.
4. Envie ao GitHub os dois arquivos Java de produção/teste e a alteração do `FrontPageBrowserResolver.java`. O script `apply_android_fix.py` é auxiliar e não precisa integrar o APK.
5. Execute os workflows Android já existentes.

A correção aumenta o viewport inicial do WebView (de 2×2 para 1200×1600), espera o carregamento real da imagem isolada em vez de presumir 900 ms e rejeita capturas sem variação visual. Se o navegador ainda não entregar pixels válidos, o app apresenta uma falha explícita em vez de aceitar uma página branca.

Não altera Apps Script, catálogo de jornais, autenticação, assinatura do APK ou workflows.
