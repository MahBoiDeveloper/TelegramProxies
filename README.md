# TelegramProxies

Статический каталог прокси для Telegram. Сборка читает `Proxies.txt` и
создаёт таблицу со ссылками и QR-кодами в том же порядке.

## Локальный запуск

Понадобится Python 3.12.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python -m http.server 8000 --directory dist
```

Откройте `http://localhost:8000`. В `Proxies.txt` добавляйте по одной
ссылке `https://t.me/proxy?server=…&port=…&secret=…` на строку.
После изменения списка повторите сборку. Готовые файлы в `dist/`
генерируются заново и не хранятся в Git.

## Публикация

В настройках репозитория откройте **Settings → Pages** и выберите
**GitHub Actions** в поле **Source**. Workflow проверяет сборку в pull
request и публикует сайт после push в `main`. Первую публикацию также
можно запустить вручную в **Actions → GitHub Pages → Run workflow**.
