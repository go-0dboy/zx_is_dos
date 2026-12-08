# Импорт исторического архива

По указанию владельца от 8 декабря 2026 года весь архив предназначен для размещения в публичном репозитории. Независимая юридическая проверка статуса каждого исторического компонента не проводилась; оригинальные уведомления об авторстве и лицензиях сохраняются. Общая лицензия на чужой код не назначается.

Канонический архив: `zx_is_dos-source-archive-2026-12-08.zip`
SHA-256: `85344d94ca9422867e61aaedbf08ca0f64bc9ddd49744894ab0816ad326fe39b`
2557 файлов, 2549 уникальных объектов каталога.

Загрузите ZIP в корень ветки main. Workflow Import iS-DOS archive проверяет весь архив, извлекает оригинальные файлы и добавляет их отдельным коммитом. Если Actions отключены, выполните локально:

    python3 tools/import_archive.py zx_is_dos-source-archive-2026-12-08.zip
    python3 tools/verify.py catalog
    git add -f catalog README.md inventory.md source-index.md source-index.tsv tools/extract.py tools/verify.py tools/restore_tree.py zx_is_dos-source-archive-2026-12-08.zip
    git commit -m "Import verified iS-DOS and TASiS archival snapshot"
    git push origin main

README.md в архиве сохраняется в исходном виде, поэтому его прежнее замечание о локальном хранении отражает состояние на момент формирования архива, а не последующее решение владельца. Исторический код и бинарники не исполняются при импорте.
