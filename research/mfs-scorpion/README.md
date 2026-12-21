# MFS Scorpion / Pentagon — лаборатории 01–26

Отдельный исследовательский каталог проекта zx_is_dos. Содержит сохранённые архивы этапов, открытые для просмотра текстовые исходники и отчёты. Экспериментальные материалы не являются готовой прошивкой и не заменяют рабочий ROM Pentagon.

## Последний результат (Lab26): переключаемая RAM и конфликт с RAM-диском D

- [Отчёт Lab26](stage26/README.md), [результаты](stage26/tests/results.json), [карта RAM-диска](stage26/ramdisk-audit.json). Два целевых запуска: существующий MFS-сканер из RAM6, возврат в меню, HDD BOOT в валидном случае. Код и результат совпали; 3638 байт RAM6 изменены, прочая RAM на контрольном выходе совпала.
- Оригинальный BIOS прочитал дорожку 124, сектор 0 из RAM8; прочитанные данные совпали, 0 записей в банк8. Банк6 пока не доказан свободным. Исходные ROM0/1/3 и рабочая прошивка неизменны; интерфейс ProfROM пока не перенесён, реальные платы не проверены.

## Исторический результат (Lab25): исходные меню ProfROM и загрузка FATALLx

- [Отчёт](stage25/README.md), [измерения](stage25/results.json). Два целевых опыта с оригинальными ROM. Найдены меню в ROM6, подтверждены зависимости от других банков и RAM8. У FATALLx подтверждено копирование 15586 байт в #5B00–#97E1 и исполнение с #5D87, побайтное совпадение.
- По уточнению пользователя предполагается использование оригинальных интерфейсных процедур ProfROM при подтверждении прав; лицензии в пользовательском архиве нет. Исследовать RAM-исполнение и восстановление карты, не изменять FATALLx. Новая ROM не создана, существующая прошивка не изменена.

## Исторический результат (Lab24): общий модуль ROM2

- [Отчёт Lab24](stage24/README.md), [меню](stage24/menu-tests/results.json), [создание разделов](stage24/creator-tests/results.json), [аудит ссылок](stage24/audit-remaining.json). Общий экранный ATA/проверочный блок 476 байт. Экономия сжатых модулей 667 байт; read-only ROM2 2624 байта против 2908.
- Шесть целевых прогонов: три меню и три standalone creator. Без добавления адресов в ROM за пределами прежнего Lab22. Creator пока не хранится в ROM. Статически подтверждён путь команды PLAY к #0985; один ложный кандидат исключён, остаются семь статических ссылок. Полная безопасность не подтверждена. FATALLx и рабочая ROM неизменны.

## Исторический результат (Lab23): создатель разделов в экранной RAM

- [Отчёт Lab23](stage23/README.md), [результаты](stage23/tests/results.json), [профили тестирования](test-policy/README.md). Перенесён существующий Z80-создатель Lab16 (1735 байт, 1416 байт сжатых) в #4000–#57FF без новой ROM.
- Три целевых прогона: предварительная проверка без записи, создание коллекции TRD (3 metadata writes), выделение пустого iS-DOS раздела во второй половине таблицы (1 write). Прочие байты HDI и RAM вне bitmap совпали. Не реализованы интерфейс, форматирование iS-DOS из меню и возврат из нового overlay. Исходная прошивка и FATALLx не изменены.

## Исторический результат (Lab22): сжатые модули ROM2

- [Отчёт Lab22](stage22/README.md), [результаты](stage22/results.json), [проверка](stage22/verify.py). Исходные банки ROM0 (FATALLx), ROM1 (TR-DOS) и ROM3 (BASIC48) сохранены побайтно.
- Раздельная упаковка уже существующих модулей занимает 2908 байт вместо 3556; 1444 байта исходного окна ROM2 оставлены неизменными. Сохранены пять из шести исходных целей JP; три восстановленных вектора проверены синтетическими вызовами. Восемь статических кандидатов переходов ещё требуют анализа.
- 59 запусков стенда: 58 штатных и один ожидаемый останов защитой на варианте Lab21. Проверены BASIC48, TR-DOS, RAM-диск D, чтение FDD, HDD BOOT, FATALLx и входы/выходы менеджера. Записи на HDD/FDD не было. Реальное оборудование и функции создания разделов/копирования TRD ещё не проверены; не прошивать.

## Исторический результат (Lab21): только ROM2

- [Отчёт Lab21](stage21/README.md), [результаты](stage21/results.json), [проверка](stage21/verify.py). По решению пользователя FATALLx не модифицируется; исходные ROM0 (FATALLx), ROM1 (TR-DOS), ROM3 (BASIC48) сохранены побайтно.
- Штатный пункт HDD MFS реально загружает в экранную RAM два модуля: сканер Lab18 и read-only браузер Lab12. В окне ROM2 #0600–#16FF занято 3556 из 4352 байт, оставлено неизменным 796. Никакой записи через менеджер нет.
- 6 API-результатов совпали с эталоном, 12 проверенных входов/выходов без изменения неэкранной RAM. Проверены HDD BOOT, TR-DOS/CAT, BASIC48, FATALLx после выхода. 22 статических кандидата переходов в заменённые области, включая шесть подтверждённых JP исходной таблицы; полная безопасность не доказана.
- Архив Lab21 сохраняет первоначальный неудачный тест с пропуском клавиши и успешные повторные тесты. Не прошивать.

## Исторический результат (Lab20, не переносится в рабочую прошивку)

- [Отчёт Lab20](stage20/README.md), [машиночитаемые результаты](stage20/results.json), [проверка](stage20/verify.py).
- FATALLx (bank0): 504 байта тестового размещения в ранее не читавшихся FF; 953 байта с 42-байтной процедурой восстановления исходных RAM-буферов. Вариант восстановления вместе с 4352 байтами ROM2 прошёл 11 сценариев, 83 экрана совпали с базой. После передачи управления FATALLx совпала вся 1 МиБ RAM на контрольной точке #015C; HDD BOOT сохранился, операций записи ATA не было.
- ROM2: [Lab19](stage19/README.md), диапазон #0600–#16FF, 4352 байта. Совместное тестовое размещение 5305 байт; из них 3517 занимает сохранённый manager Lab18, остаток 1788 байт. Это не доказательство безопасности всех ветвей. Manager Lab18 в этом эксперименте не запускался из ROM2.
- Не проверены все операции FATALLx и реальная плата. Рабочая прошивка не менялась.

## Архивы и отчёты

- Lab 01 — [README](stage1/README.md), [ZIP](stage1/MFS-Scorpion-Lab-01.zip)
- Lab 02 — [README](stage2/README.md), [ZIP](stage2/MFS-Scorpion-Lab-02.zip)
- Lab 03 — [README](stage3/README.md), [ZIP](stage3/MFS-Scorpion-Lab-03.zip)
- Lab 04 — [README](stage4/README.md), [ZIP](stage4/MFS-Scorpion-Lab-04.zip)
- Lab 05 — [README](stage5/README.md), [ZIP](stage5/MFS-Scorpion-Lab-05.zip)
- Lab 06 — [README](stage6/README.md), [ZIP](stage6/MFS-Scorpion-Lab-06.zip)
- Lab 07 — [README](stage7/README.md), [ZIP](stage7/MFS-Scorpion-Lab-07.zip)
- Lab 08 — [README](stage8/README.md), [ZIP](stage8/MFS-Scorpion-Lab-08.zip)
- Lab 09 — [README](stage9/README.md), [ZIP](stage9/MFS-Scorpion-Lab-09.zip)
- Lab 10 — [README](stage10/README.md), [ZIP](stage10/MFS-Scorpion-Lab-10.zip)
- Lab 11 — [README](stage11/README.md), [ZIP](stage11/MFS-Scorpion-Lab-11.zip)
- Lab 12 — [README](stage12/README.md), [ZIP](stage12/MFS-Scorpion-Lab-12.zip)
- Lab 13 — [README](stage13/README.md), [ZIP](stage13/MFS-Scorpion-Lab-13.zip)
- Lab 14 — [README](stage14/README.md), [ZIP](stage14/MFS-Scorpion-Lab-14.zip)
- Lab 15 — [README](stage15/README.md), [ZIP](stage15/MFS-Scorpion-Lab-15.zip)
- Lab 16 — [README](stage16/README.md), [ZIP](stage16/MFS-Scorpion-Lab-16.zip)
- Lab 17 — [README](stage17/README.md), [ZIP](stage17/MFS-Scorpion-Lab-17.zip)
- Lab 18 — [README](stage18/README.md), [ZIP](stage18/MFS-Scorpion-Lab-18.zip)
- Lab 19 — [README](stage19/README.md), [ZIP](stage19/MFS-Scorpion-Lab-19.zip)
- Lab 20 — [README](stage20/README.md), [ZIP](stage20/MFS-Scorpion-Lab-20.zip)
- Lab 21 — [README](stage21/README.md), [ZIP](stage21/MFS-Scorpion-Lab-21.zip)
- Lab 22 — [README](stage22/README.md), [ZIP](stage22/MFS-Scorpion-Lab-22.zip)
- Lab 23 — [README](stage23/README.md), [ZIP](stage23/MFS-Scorpion-Lab-23.zip)
- Lab 24 — [README](stage24/README.md), [ZIP](stage24/MFS-Scorpion-Lab-24.zip)
- Lab 25 — [README](stage25/README.md), [ZIP](stage25/MFS-Scorpion-Lab-25.zip)
- Lab 26 — [README](stage26/README.md), [ZIP](stage26/MFS-Scorpion-Lab-26.zip)

Всего 26 архивов (13 807 675 байта), 391 текстовых файла для просмотра в Git. Архивы прежних этапов сохранены как есть; [SHA256SUMS](SHA256SUMS) и [manifest.json](manifest.json) фиксируют контрольные суммы.

## Воспроизведение

`sha256sum -c SHA256SUMS` из этого каталога проверяет архивы. `python3 materialize_labs.py /path/to/new/mfs-lab` распаковывает архивы в новый каталог с соседними stage1…stage26 (никаких перезаписей). На отдельных этапах нужны исходные пользовательские файлы, Xpeccy, ProfROM, исходный BIN, сборки и результаты предыдущих этапов. В README каждого этапа описаны зависимости. Структура для оригинальных файлов должна соответствовать путям в скриптах; дополнительные оригинальные архивы и рабочий BIN здесь отдельно не дублируются. Не подключать реальные диски к опытным скриптам записи. Использовать только тестовые образы.
