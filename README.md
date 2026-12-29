# MarkItDown Desktop

Графическое приложение для Windows, macOS и Linux. Преобразует PDF, Word, Excel, PowerPoint и другие форматы в Markdown через [Microsoft MarkItDown](https://github.com/microsoft/markitdown). Готовые файлы можно сразу прикрепить к чату с нейросетью.

## Установка

Скачайте подходящий файл на странице [Releases](https://github.com/maksimtuktiaev/MarkItDown-Desktop/releases/latest). Установщики включают Python и зависимости конвертера.

| Система | Пакет | Целевая платформа |
| --- | --- | --- |
| Windows 10/11 | `*-windows-x64.msi` | x64 |
| macOS | `*-macos-arm64.dmg` | Apple Silicon |
| macOS | `*-macos-x86_64.dmg` | Intel |
| Linux | DEB | Debian 12 / Ubuntu 22.04 и новее, x64 |

### Windows

Откройте MSI, дождитесь завершения установки и найдите **MarkItDown Desktop** в меню «Пуск». Для установки могут потребоваться права администратора. Удаление доступно в **Параметры → Приложения → Установленные приложения**.

### macOS

Посмотрите тип процессора в ** → Об этом Mac**. Откройте подходящий DMG и перетащите **MarkItDown Desktop.app** в **Applications**. Запустите приложение из этой папки. Сборки без Developer ID и нотарификации могут потребовать подтверждения в **Системные настройки → Конфиденциальность и безопасность**. Подтверждайте запуск только после проверки источника файла. Для удаления переместите приложение из **Applications** в Корзину.

### Linux

Откройте терминал в папке со скачанным DEB и выполните:

```sh
sudo apt install ./markitdown-desktop_1.0.0_amd64.deb
```

Запустите **MarkItDown Desktop** из меню приложений. Удаление — `sudo apt remove markitdown-desktop`.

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
