# MFS Scorpion / Pentagon — лаборатории 01–20

Отдельный исследовательский каталог проекта zx_is_dos. Содержит сохранённые архивы этапов, открытые для просмотра текстовые исходники и отчёты. Экспериментальные материалы не являются готовой прошивкой и не заменяют рабочий ROM Pentagon.

## Последний результат (Lab20)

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

Всего 20 архивов (12 156 576 байт), 279 текстовых файлов для просмотра в Git. Архивы прежних этапов сохранены как есть; [SHA256SUMS](SHA256SUMS) и [manifest.json](manifest.json) фиксируют контрольные суммы.

## Воспроизведение

`sha256sum -c SHA256SUMS` из этого каталога проверяет архивы. `python3 materialize_labs.py /path/to/new/mfs-lab` распаковывает архивы в новый каталог с соседними stage1…stage20 (никаких перезаписей). На отдельных этапах нужны исходные пользовательские файлы, Xpeccy, ProfROM, исходный BIN, сборки и результаты предыдущих этапов. В README каждого этапа описаны зависимости. Структура для оригинальных файлов должна соответствовать путям в скриптах; дополнительные оригинальные архивы и рабочий BIN здесь отдельно не дублируются. Не подключать реальные диски к опытным скриптам записи. Использовать только тестовые образы.
