# Генерация изображений для Shorts

ComfyUI установлен в отдельное окружение Python 3.12. PyTorch работает на RTX 3080 через CUDA 13.0. Модель: Stable Diffusion 1.5 FP16, один файл 2,13 ГБ. Проверена контрольная сумма SHA256. Это компактная базовая модель для первого рабочего процесса; она может неточно следовать сложным описаниям.

## Запуск

Откройте PowerShell в этой папке `outputs`:

```powershell
.\start-comfy.ps1 -Background
```

Затем откройте [локальный ComfyUI](http://127.0.0.1:8188). Запуск может занять несколько секунд. Для запуска с видимым журналом используйте `.\start-comfy.ps1` без `-Background`; Ctrl+C остановит такой сервер.

Сервер доступен только на этом компьютере, работает в offline-режиме и без сторонних узлов. Он не скачивает дополнительные модели автоматически.

## Картинка одной командой

```powershell
..\work\shorts-env\Scripts\python.exe .\generate-image.py --prompt "A large full moon, detailed lunar craters, black night sky, astrophotography" --output .\my-moon.png
```

Описание картинки задавайте на английском. Скрипт создаёт изображение 512×896 и соседний JSON с параметрами генерации. После генерации он просит ComfyUI освободить модель из памяти. Существующий файл не перезаписывается.

## Картинка + речь + субтитры → MP4

Сначала запустите озвучку своего UTF-8 текста:

```powershell
.\run-speech.ps1 -TextFile .\speech-test-text.txt -OutputDirectory .\my-speech
```

Затем соберите вертикальное видео с плавным приближением:

```powershell
..\work\shorts-env\Scripts\python.exe .\render-short.py --image .\my-moon.png --speech-dir .\my-speech --output .\my-short.mp4
```

Результат: MP4 1080×1920, 30 кадров/с, H.264/AAC, озвучка и встроенные субтитры. Генерация картинки выполняется видеокартой; озвучка, распознавание и монтаж — процессором. Качество фактов, произношение и распознанный текст нужно просматривать перед публикацией.

Рабочий пример: `moon-short.mp4`; его исходники — `moon-closeup.png` и папка `speech-demo`.

## Что хранится рядом

- `../work/ComfyUI` — программа и checkpoint;
- `../work/comfy-env` — отдельное окружение;
- `comfy-images` — оригиналы картинок от сервера;
- `../work/comfy-server-error.log` — основной журнал сервера;
- `comfy-requirements.txt` — установленные версии;
- `comfy-model.json` — источник, версия и контрольная сумма модели.

На этапе установки консервативная оценка загрузок составила 5,35 ГБ при согласованном лимите 8 ГБ. Она включает установочные файлы, модель и запас. Полный CUDA Toolkit отдельно не устанавливался.

Теперь доступен полный автоматический запуск и локальный Claude Code. Смотрите `START-HERE.md`. Для запуска ComfyUI без зависимости от политики PowerShell можно использовать `start-comfy.cmd`.

Источники: [установка ComfyUI](https://docs.comfy.org/installation/manual_install), [модель SD 1.5 от Comfy Org](https://huggingface.co/Comfy-Org/stable-diffusion-1.5).
