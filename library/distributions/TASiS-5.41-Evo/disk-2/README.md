# TASiS 5.41 ZX-Evolution, 0.90.01, диск 2

Источник: distributions/tas_541_090evo.zip::tasis541_v090_01_evo_disk2.fdi

SHA-256 образа: e20268d9195582e1cf69e9d9d81680cd5acaeff02d5a902b0a0f86f440abc24e

Восстановлено 372 из 372 прочитанных файлов. Каждый проверен по SHA-256 и размеру. Это дерево файлов, не загрузочный образ; пустые каталоги и физические секторы здесь не представлены.

## Состав

| Каталог | Файлов | Назначение |
|---|---:|---|
| (корень) | 2 | Общие файлы и настройки |
| BOOT | 6 | Загрузчики и системные образы |
| INSTALL | 87 | Сценарии установки |
| LIBRARY | 192 | Библиотека дополнительной документации и файлов |
| MY_PROGS | 1 | Дополнительные приложения |
| RES | 25 | Резиденты и системные компоненты |
| SERVICE | 5 | Обслуживание системы и устройств |
| SHELL | 32 | Оболочка и её настройки |
| UTIL | 22 | Утилиты |

[Полная опись](contents.md) · [Инвентарь с дескрипторами](inventory.json)

## Настройки и сценарии

Оригиналы — точные байты. Машинные тексты приведены для autoexec; прочие BAT/MNU могут содержать смешанные кодировки.

- [SHELL/extkey.txt](files/SHELL/extkey.txt) — Назначения клавиш оболочки.

- [SHELL/extprint.txt](files/SHELL/extprint.txt) — Ассоциации печати.

- [SHELL/extview.txt](files/SHELL/extview.txt) — Ассоциации просмотра.

- [INSTALL/ROOT/autoexec.bat](files/INSTALL/ROOT/autoexec.bat) — Начальная последовательность установленной системы. [UTF-8 (не вычитан полностью)](reading/INSTALL-ROOT-autoexec.bat.utf8.txt)

- [INSTALL/copylib.bat](files/INSTALL/copylib.bat) — Копирование справочной библиотеки.

- [INSTALL/copysys.bat](files/INSTALL/copysys.bat) — Копирование системной части.

- [INSTALL/start.bat](files/INSTALL/start.bat) — Вход в установщик.

- [autoexec.bat](files/autoexec.bat) — Начальная последовательность команд. [UTF-8 (не вычитан полностью)](reading/autoexec.bat.utf8.txt)

- [extent.txt](files/extent.txt) — Ассоциации расширений с командами.

## Ограничения

Проверка CRC всех физических секторов не выполнялась. Не запускать BOOT/INSTALL/BAT на рабочем HDD: они рассчитаны на конкретную машину и могут изменять разметку и данные.
