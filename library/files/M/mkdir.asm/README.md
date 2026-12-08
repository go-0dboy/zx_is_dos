# mkdir.asm

Тип: ассемблерный текст (по расширению).
Имена в источниках: mkdir.asm.

Одинаковое имя не доказывает одинаковое назначение или совместимость. Варианты сгруппированы по SHA-256, не по предполагаемым версиям.

Создание подкаталогов. Утилита создаёт каталоги в интерактивном режиме или из командных файлов. Справка Classic описывает ключи /p, /h, /c, /s и /f; последний отключает flush. Исходник резидента вызывает #23 crfil, затем #06 и #28 для работы с дескриптором; #22 в изученном ядре — RET.

Карточка программы: [mkdir](../../../programs/mkdir/README.md)

## Варианты

| № | Оригинал | Размер | Текст / состояние |
|---|---|---:|---|
| 1 | [mkdir.asm](variant-01-Classic-demo-sources/mkdir.asm) | 8418 | [машинный текст, не вычитан](../../../../documentation/processed/text/7e/7e83f760e30a0666df3cdb5f9895cf5a97cee2853f67689268199e871b6ec8ee.txt) |
| 2 | [mkdir.asm](variant-02-Classic-demo-sources/mkdir.asm) | 4092 | [машинный текст, не вычитан](../../../../documentation/processed/text/b7/b7a3403bd818ab28873f5c16b8bcab9a1600e95c900ded95b9bcaf68a8684a82.txt) |
| 3 | [mkdir.asm](variant-03-Ilyasov-4/mkdir.asm) | 3326 | [машинный текст, не вычитан](../../../../documentation/processed/text/95/957834076518a8e0778736dc9616cdc97d4806fde1852feebb058d8c00d14930.txt) |

### Вариант 1 — Classic-demo-sources

SHA-256: 7e83f760e30a0666df3cdb5f9895cf5a97cee2853f67689268199e871b6ec8ee

Происхождение:
- isdos-classisc-demo-src.fdi::SOURCES/MKDIR/mkdir.asm

### Вариант 2 — Classic-demo-sources

SHA-256: b7a3403bd818ab28873f5c16b8bcab9a1600e95c900ded95b9bcaf68a8684a82

Происхождение:
- isdos-classisc-demo-src.fdi::SOURCES/MKDIRRES/mkdir.asm

### Вариант 3 — Ilyasov-4

SHA-256: 957834076518a8e0778736dc9616cdc97d4806fde1852feebb058d8c00d14930

Происхождение:
- isdos_Ilyasov_old.zip::4.TD0::=ПОДАРОК/mkdir.asm
- isdos_Ilyasov_old.zip::4B.TD0::=ПОДАРОК/mkdir.asm
