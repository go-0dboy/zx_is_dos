# TASiS 5.41 ZX-Evolution, 0.90.01, диск 1

Источник: distributions/tas_541_090evo.zip::tasis541_v090_01_evo_disk1.fdi

SHA-256 образа: 3284c2a9a78e844a580b39fac590e7690b31c62e5220b80ad51e5aed60acbe4f

Восстановлено 539 из 539 прочитанных файлов. Каждый проверен по SHA-256 и размеру. Это дерево файлов, не загрузочный образ; пустые каталоги и физические секторы здесь не представлены.

## Состав

| Каталог | Файлов | Назначение |
|---|---:|---|
| (корень) | 2 | Общие файлы и настройки |
| BOOT | 25 | Загрузчики и системные образы |
| EDIT | 21 | Редактор |
| HELP | 10 | Справочные материалы |
| INSTALL | 87 | Сценарии установки |
| MY_DOCS | 2 | Документы |
| MY_PROGS | 30 | Дополнительные приложения |
| MY_SOFT | 4 | Дополнительное ПО |
| PRINT | 1 | Печать |
| RES | 133 | Резиденты и системные компоненты |
| SERVICE | 71 | Обслуживание системы и устройств |
| SHELL | 107 | Оболочка и её настройки |
| UTIL | 46 | Утилиты |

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
