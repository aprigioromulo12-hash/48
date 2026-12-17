# Projeto-sistema Noct — Especificação Interna
- Motor LLM (`llama-server`): `127.0.0.1:8080` com `--jinja --ctx-size 4096` e modelo `Qwen/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M`.
- Orquestrador FastAPI: `0.0.0.0:8000` expondo `POST /api/agent` na rede local Wi-Fi.
- Cliente Android: `com.faixa.luna0048` (minSdk 26, targetSdk 35, arm64-v8a, JVM 17) com `usesCleartextTraffic="true"` e `dev.ffmpegkit-maintained:llama-android:0.1.1`.
