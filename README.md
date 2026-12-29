# MarkItDown Desktop

Графическое приложение для Windows, macOS и Linux. Преобразует PDF, Word, Excel, PowerPoint и другие форматы в Markdown через [Microsoft MarkItDown](https://github.com/microsoft/markitdown). Готовые файлы можно сразу прикрепить к чату с нейросетью.

## Скачать и установить

Нажмите ссылку для своей системы. Установщик скачается сразу. Вход в GitHub и отдельная установка Python не нужны.

### Windows

1. Нажмите **[Скачать для Windows 10/11 (MSI, x64)](https://github.com/maksimtuktiaev/MarkItDown-Desktop/releases/download/v1.0.0/markitdown-desktop-1.0.0-windows-x64.msi)**.
2. Откройте скачанный файл из папки **Загрузки**. Для установки могут потребоваться права администратора. MSI не подписан.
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

[Все файлы релиза](https://github.com/maksimtuktiaev/MarkItDown-Desktop/releases/tag/v1.0.0#assets) находятся в разделе **Assets**. Файлы **Source code** содержат исходники для разработчиков.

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

Для сборки на целевой платформе нужны Python 3.11 и Tk. Windows требует WiX 6.0.2, Linux — dpkg-deb. Для Linux используется Ubuntu 22.04 как база сборки.

```sh
python -m pip install -r requirements.txt
python build.py
```

Пакет появится в `release/`. GitHub Actions собирает и проверяет пакеты на четырёх нативных раннерах. Ручной запуск **Build installers** сохраняет пакеты в артефактах запуска. Тег вида `v1.0.0` публикует их в Releases после успешного завершения всей матрицы.

## Подпись для распространения

Для подписи MSI задайте `WINDOWS_CERT_SHA1` с отпечатком сертификата подписи кода в хранилище Windows. `signtool.exe` из Windows SDK должен быть доступен в PATH.

Для подписи и нотарификации macOS установите сертификат **Developer ID Application**, задайте `APPLE_SIGN_IDENTITY` и создайте профиль `xcrun notarytool store-credentials`. Укажите имя профиля в `APPLE_NOTARY_PROFILE`. При сборке с этими переменными скрипт подписывает приложение и DMG, отправляет DMG в Apple и прикрепляет нотариальный билет.

Linux-пакет можно ставить локально командой `sudo apt install ./markitdown-desktop_1.0.0_amd64.deb`. При публикации через APT подпись применяется к метаданным репозитория.
