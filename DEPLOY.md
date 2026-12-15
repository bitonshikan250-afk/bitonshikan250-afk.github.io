# USMON APPS — Марҳилаи №3

## Боргузорӣ ба GitHub Pages (бо китобхонаи худкор)

Барои репозиторийи амалкунанда бастаи UPDATE ва қадамҳои `README-AUTO-LIBRARY-TJ.txt`-ро истифода баред. Бастаи FULL нусхаи барқароршудаи анбори қаблӣ аст. Синфҳои 5–11 аз рӯйи журналҳо омода шудаанд; папкаҳои синфҳои 1–4 пурра хориҷ шудаанд. Дар репозиторийи амалкунанда скрипти setup_subject_folders.py-ро иҷро кунед ва ҳазфҳои Git-ро commit кунед.
1. ZIP-и пурраро кушоед. Ба репозиторийи мавҷудаи `bitonshikan250-afk.github.io` гузаред (репозиторийи нави Android насозед).
2. Ҳамаи файлҳо ва папкаҳои ZIP, аз ҷумла `.github/`, `teacher-library/`, `tools/` ва `teacher-library-settings.json`-ро дар решаи `main` бор кунед. `README.md` ва сиёсати махфияти мавҷударо нест накунед.
3. `apps.json` ва `app-ads.txt` дар ин баста нусхаи файлҳои пешинаи шумо мебошанд. Агар нусхаи сервер навтар бошад, онро иваз накунед. Агар вуҷуд надошта бошанд, бор кунед.
4. `Commit changes`-ро пахш кунед. Settings → Pages → Build and deployment → Source: GitHub Actions. Сипас Actions → Teacher Library - Auto Publish → Run workflow (main).
5. Санҷед: https://bitonshikan250-afk.github.io/ , https://bitonshikan250-afk.github.io/apps.json , https://bitonshikan250-afk.github.io/app-ads.txt .

Феҳристи ҳуҷҷатҳо `documents.json` дар вақти нашр худкор сохта мешавад. Дастури муфассал: [README-AUTO-LIBRARY-TJ.txt](README-AUTO-LIBRARY-TJ.txt).

## Илова кардани барномаи нашршуда
Дар массиви `apps` дар `apps.json` объекти нав илова кунед: `name`, `packageName`, `description`, `published: true`. Номи пакет бояд номи воқеии Google Play бошад. Ихтиёрӣ: `descriptionRu`, `descriptionTg`, `icon` (HTTPS URL ё роҳи нисбӣ ба тасвир, барои барномаҳои Android беҳтараш URL-и пурраи HTTPS). Барои барномаи нашрнашуда `published: false` гузоред. Версияи Android-ро барои нав кардани феҳрист сохтан лозим нест.

Сомона JS/CSS-и маҳаллӣ, феҳристи динамикӣ, ҷустуҷӯ, TJ/RU, ҳолати равшан/торик ва нусхаи захиравии феҳристро дорад. Дар сомона SDK-и реклама ё аналитика нест. Пайванди сиёсати махфияти барномаи Маошат чанд? аз коди қаблии он гирифта шудааст; пас аз нашр дастрасиро санҷед. Барои тамос mailto истифода мешавад. Сомона мустақил аз барномаи Android аст.
