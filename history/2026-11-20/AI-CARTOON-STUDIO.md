# AI Cartoon Studio — рабочая память
Цель: полностью локальный запуск одной кнопкой/темой, 1–2 минуты RU Shorts, 9:16, единый cartoon стиль. Поздний целевой запрос — плоские 2D-персонажи в 3D-мире, множество сюжетных сцен, интро, 1080p60. Это желаемые параметры, не подтверждённые финальные характеристики.
Hardware: RTX3080 10GB, RAM16GB (в других вопросах обсуждалась12GB модель, не считать обновлением железа).
Ранее указан C:/Users/vladr/AI-Cartoon-Studio; в текущем чтении этот путь не дал исходных файлов.
Локальные компоненты: Ollama qwen3.5:9b, ComfyUI SDXL base/refiner, Blender, FFmpeg, TTS F5/Qwen-RU; обсуждался ElevenLabs, но поздний запрос — local only без токенов. Silero не понравился.
Ollama http://127.0.0.1:11434; Q4_K_M, presence_penalty1.5, temperature1, top_k20, top_p0.95. Заявленная моделью длина контекста262144 не равна фактически выделенному контексту4096 в одном из логов.
Пример команды: python -m shorts_pipeline --topic «Если отключится электричество на 24 часа?» --visual infographic --voice qwen_ru --preview.
Проблемы из истории: отсутствуют .venv-f5 и reference_f5.wav/.txt, voice runtime error, Edge TTS ошибки, WAV0sec; статичные сцены, руки не соединяются с телом при ходьбе. shorts-agent/shorts-coder не распознавались как модели Claude Code.
Найдены файлы make-short.py, generate-image.py, render-short.py, speech-stage.py, launch/start scripts и сценовые журналы запусков7–8 ноября.
В Library дополнительно восстановлены animation_engine.py, animation_engine_fixed.py и probe/verification скрипты, а также текстовые логи. ZIP-патчи cartoon-code/style/events и Context перечислены ссылками.
Референс пользователя: https://www.youtube.com/watch?v=GqldnxccO-w . Его текущий контент здесь повторно не анализировался.
Не объявлять pipeline готовым без просмотра настоящего выходного ролика со звуком, движением, субтитрами и длительностью.
