# MarkItDown Desktop

Графическое приложение для Windows, macOS и Linux. Преобразует PDF, Word, Excel, PowerPoint и другие форматы в Markdown через [Microsoft MarkItDown](https://github.com/microsoft/markitdown). Готовые файлы можно сразу прикрепить к чату с нейросетью.

**Надоело тратить токены на изображения страниц, когда ChatGPT нужен только текст? MarkItDown Desktop в помощь.** Преобразуйте документ в `.md` и прикрепите его к чату. Когда модель обрабатывает и текст, и изображения страниц PDF, Markdown помогает сократить расход токенов. Если из PDF извлекается только текст, разница обычно небольшая. Если нужны диаграммы, фотографии или внешний вид страниц, загрузите исходный PDF. [Как OpenAI API обрабатывает PDF](https://developers.openai.com/api/docs/guides/file-inputs)

![Условный пример расхода токенов. В режиме только текста PDF и Markdown занимают по 4 000 токенов. Если модель также получает изображения страниц, PDF занимает 12 000 токенов, а Markdown — 4 000.](docs/screenshots/pdf-vs-markdown-tokens.png)

## Скачать и установить

Нажмите ссылку для своей системы. Установщик скачается сразу. Вход в GitHub и отдельная установка Python не нужны.

### Windows

1. Нажмите **[Скачать для Windows 10/11 (EXE, x64)](https://github.com/maksimtuktiaev/MarkItDown-Desktop/releases/download/v1.0.1/markitdown-desktop-1.0.1-windows-x64-setup.exe)**.
2. Откройте скачанный EXE из папки **Загрузки**, прочитайте условия установки и нажмите **Install** после их принятия. Для установки могут потребоваться права администратора. Установщик не подписан.
3. Откройте меню **Пуск**, найдите **MarkItDown Desktop** и запустите его.

### macOS

1. Откройте ** → Об этом Mac**. Если там указан Intel, нажмите **[Скачать для Mac с Intel (DMG)](https://github.com/maksimtuktiaev/MarkItDown-Desktop/releases/download/v1.0.0/markitdown-desktop-1.0.0-macos-x86_64.dmg)**. Для Mac с чипом Apple проверьте наличие файла `*-macos-arm64.dmg` в [списке файлов релиза](https://github.com/maksimtuktiaev/MarkItDown-Desktop/releases/tag/v1.0.0#assets).
2. Откройте скачанный DMG и перетащите **MarkItDown Desktop.app** в **Applications (Программы)**.
3. Запустите приложение из папки **Программы**. Сборки без нотарификации могут потребовать подтверждения в **Системные настройки → Конфиденциальность и безопасность**.

### Linux

1. Нажмите **[Скачать для Debian 12 или Ubuntu 22.04 и новее (DEB, x64)](https://github.com/maksimtuktiaev/MarkItDown-Desktop/releases/download/v1.0.0/markitdown-desktop_1.0.0_amd64.deb)**.
2. Откройте скачанный DEB через центр приложений и нажмите **Установить**. Если такой кнопки нет, откройте терминал в папке со скачанным файлом и выполните:

```sh
sudo apt install ./markitdown-desktop_1.0.0_amd64.deb
```

3. Запустите **MarkItDown Desktop** из меню приложений.

[Все файлы релиза](https://github.com/maksimtuktiaev/MarkItDown-Desktop/releases/latest#assets) находятся в разделе **Assets**. Файлы **Source code** содержат исходники для разработчиков.

## Как выглядит приложение

Главное окно Windows с перетаскиванием файлов и кнопкой выбора через Проводник.

![Главное окно MarkItDown Desktop](docs/screenshots/windows-main.png)

После конвертации внизу появляется имя готового файла. Приложение открывает папку результатов в Проводнике.

![MarkItDown Desktop после конвертации тестового PDF](docs/screenshots/windows-converted.png)

## Использование

1. Перетащите документы в окно или нажмите **«Выбрать файлы…»**.
2. После обработки приложение откроет папку результатов. Windows и macOS выделят последний готовый файл. В Linux выделение зависит от поддержки FileManager1.
3. Перетащите выделенный `.md` в чат или прикрепите его через диалог загрузки.

Повторные конвертации сохраняются отдельными файлами. Для PDF-сканов с изображениями страниц сначала нужен OCR. Конвертация обычных локальных документов работает без API-ключа.

| Система | Папка результатов |
| --- | --- |
| Windows | `%LOCALAPPDATA%\MarkItDown Desktop\Results` |
| macOS | `~/Library/Application Support/MarkItDown Desktop/Results` |
| Linux | `${XDG_DATA_HOME:-~/.local/share}/markitdown-desktop/results` |

## Сборка из исходников

Для сборки на целевой платформе нужен Python 3.11. Windows использует оригинальный интерфейс на C# и WinForms, системный компилятор .NET Framework и WiX 6.0.2. macOS и Linux используют интерфейс на Tk. Для DEB нужны Ubuntu 22.04 как база сборки и dpkg-deb.

```sh
python -m pip install -r requirements.txt
python build.py
```

Пакет появится в `release/`. GitHub Actions собирает и проверяет пакеты на четырёх нативных раннерах. Ручной запуск **Build installers** сохраняет пакеты в артефактах запуска. Тег вида `v1.0.0` публикует их в Releases после успешного завершения всей матрицы.

## Подпись для распространения

Для подписи EXE и MSI задайте `WINDOWS_CERT_SHA1` с отпечатком сертификата подписи кода в хранилище Windows. `signtool.exe` из Windows SDK должен быть доступен в PATH.

Для подписи и нотарификации macOS установите сертификат **Developer ID Application**, задайте `APPLE_SIGN_IDENTITY` и создайте профиль `xcrun notarytool store-credentials`. Укажите имя профиля в `APPLE_NOTARY_PROFILE`. При сборке с этими переменными скрипт подписывает приложение и DMG, отправляет DMG в Apple и прикрепляет нотариальный билет.

Linux-пакет можно ставить локально командой `sudo apt install ./markitdown-desktop_1.0.0_amd64.deb`. При публикации через APT подпись применяется к метаданным репозитория.
