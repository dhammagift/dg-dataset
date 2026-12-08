# Датасет dukkha: передача работы (из облачной сессии «Tula», 2026-12-09)

Черновик, не публиковать. Решения ниже — владельца, по разговору 2026-12-07…09.

## Что это

Все строки Сутт и Винаи (три слоя), где есть dukkh- или dukh-, с контекстом, текстом изданий, существующими
переводами и (дальше) переводом с пали и английским с заменой одного слова. Для рецензентов статьи о dukkha:
показать, что смотрели всё и ничего не отфильтровали.

## Слои (решение владельца)

1. Сутты и Виная: DN, MN, SN, AN, Snp, Виная (pli-tv-*).
2. Дхамма (допущение): Ud, Iti, Ja (стихи), Dhp, Thag, Thig, Kp.
3. Поздние книги: Vv, Pv, Ap (tha-ap, thi-ap), Bv, Cp.

## Отбор и основной текст (решения владельца)

- Строка входит, если dukkh-/dukh- есть хотя бы в одном из шести текстов: SR (Siam Rath 1927), BJT, VRI (CST),
  MS05 (Mahāsaṅgīti 2005 печатная), PTS, MS (SuttaCentral). Ничего не выкидывать.
- Тип: `dukkha` / `not-dukkha` (udukkhala «ступа», dukkhama и т.п. остаются, с пометкой: видно, что смотрели и
  отметили) / `heading`.
- Основной текст пали: тайское (SR). Где строки нет, по очереди BJT, VRI, MS05, PTS; колонка «Издание» говорит,
  откуда. Пятимоккха: в SR её нет, там Махамакута (это в root/pli/th), так и оставить.
- Адрес строки: id SuttaCentral (к нему привязаны переводы и ссылки dhamma.gift). Это номер, не текст MS.

## Разночтения (решение владельца)

- В датасете: текст всех шести изданий в каждой строке (поле `editions`) и пометка, где число dukkha у изданий
  разное (`dukkha_counts`, 503 строки). Классифицировать каждое расхождение НЕ нужно (владелец: «пусть сами
  разбираются»). Колонку называть «Разночтения изданий» — ни слова, которое можно прочесть как расхождение нашего
  перевода с пали.
- Помечать опечатки издания, дающие другое слово (SR mn36:9.5 `dakkhā`, ja524:12.3 `dakkho`; BJT an9.13 `sukhavedanīyaṁ`,
  thag16.2:6.4 `mukkhā`, thig2.9:2.1 `dikkha-`; PTS thig16.1:63.1 `sukkhaṃ`, an4.49:1.4, sn35.29:1.6 `bukkhaṃ`,
  mn139:4.6). Таблица и смысловые разночтения уже на странице https://dhamma.gift/ru/docs/compare
  (раздел «Расхождения по смыслу и порядку строф» и «Опечатки в слове dukkha»).
- sn22.149:2.4 `dve dukā` (BJT, VRI, MS) — не опечатка: uddāna, «две пары»; скорее ошибка в SR/PTS `dukkhā`.
- review/review_*_out.json: разбор агентами 129 спорных строк (alignment / abbreviation / other_word /
  missing_word / typo / title) — для справки, в датасет не обязателен.

## Переводы в датасете

- Русский: наш (dhammagift/translation/ru: ru-o, sv+edited+o …) и чистый (ru_other: SV, Нарин-Евменко,
  Кхантибало). ru_other теперь синхронизируется с SuttaCentral еженедельно (offline-data
  .github/workflows/sync-ru-other.yml).
- Английский с заменой слова: ТОЛЬКО на основе Суджато (сутты) и Брахмали (Виная), CC0 (SuttaCentral
  translation/en/sujato, en/brahmali; в каркасе поле `en_sc`, есть у 4882 из 5973 строк).
- Бодхи (CC BY-NC-ND: никаких производных) и Таниссаро (владелец просит не трогать) в датасет НЕ включать,
  даже дословно. Анандаджоти — без его разрешения не менять.
- Где английского SC нет: наш перевод строки с пали (как в proto/kn5.json, поле `en_from_pali`).

## Правила английской замены (решение владельца 2026-12-09)

- Основа — чистый перевод как есть. Меняется ТОЛЬКО слово, которым переводчик передал dukkha
  (suffering / suffer / stress / unsatisfactory …). Всё остальное у переводчика не трогать: samudaya «origin»,
  nirodha «cessation» и т.д. остаются как у него («the origin of suffering» → «the origin of pain»).
- Вокруг заменённого слова править только то, без чего фраза станет неграмматичной (артикль, число, глагол).
- Матрица (только для слова dukkha):
  - существительное: pain (сильное, телесное) / discomfort (мягкое: желания, эмоции, быт);
  - прилагательное: painful / uncomfortable;
  - «подвержено боли» (jātipi dukkhā …): liable to pain (НЕ subject to: занято под -dhamma, «subject to aging»);
  - наречие (dukkhaṃ seti, viharati): uncomfortably; painfully только где идиоматично;
  - dukkhī / dukkhita: experiencing pain / experiencing discomfort (по контексту);
  - «suffering» нигде не оставлять.
- Спорное помечать (`flag`), не угадывать.
- Русские правила: rules/RULES.md, rules/REGISTER.md (матрица боль / боль-дискомфорт / дискомфорт, «дискомфортно»
  для наречия, «испытывающий боль-дискомфорт» для dukkhī, никогда «страдание»).

## Что готово

- data/skeleton.json.gz: каркас, 5973 строки (слой 1: 5074 dukkha + 52 not-dukkha + 70 заголовков; слой 2:
  574 + 33 + 2; слой 3: 167 + 1). Поля: id, layer, book, kind, pali, pali_source, pali_prev, pali_next,
  dukkha_in, dukkha_not_in_main, variants (шумная, не использовать как есть), editions (все шесть), dukkha_counts,
  edition_variants (автоматическая классификация, грубая), ru_dg, ru_dg_translator, ru_pure, ru_pure_translator,
  en_dg, en_other(+translator: Бодхи/Таниссаро — выкинуть), en_sc, en_sc_translator, link.
- scripts/skeleton.py: как собран (источники: bilara-data root/pli/ms, offline-data dhammagift/root/pli/{th,bjt,my,mso,pts},
  translation/ru, ru_other, en, sc-data translation/en/{sujato,brahmali}).
- Таблица для просмотра владельцем: https://docs.google.com/spreadsheets/d/1Q6AGMF3SqspmJr2F6D2CEs_J53b9t-8vXsSHbBZjNFE/edit
  (каркас; пробная по поздним книгам: https://docs.google.com/spreadsheets/d/1qv5v6L1-hS1YIEnAALCh8zK9mIQq2L5yM1MSEPzKHfc/edit).
- proto/: пробы (kn5.json — 151 строка поздних книг с переводом с пали, грамматикой, регистром, самопроверкой;
  verse10.json — 10 стихов со статусами translated / skipped / moved / replaced; dukkha_pali_only.jsonl — первая
  версия, 546 строк без русского перевода).

## Что дальше

1. 663 строки без русского перевода: перевод строки с пали (ru_from_pali), грамматика (grammar_ru), регистр —
   как в proto/kn5.json.
2. Английский: en_swap по правилам выше на основе en_sc; где en_sc нет — en_from_pali.
3. Стихи: статус перевода строки и счёт dukkha по строфе (окно = вся строфа), как в proto/verse10.json.
4. Проверка: 33 строки с написанием dukh- в переведённых книгах; dukkhita, группы Б и Г (решение владельца не принято).
5. Выкладка — только после просмотра владельцем. Репозиторий dg-pali-trn-dataset (публичный, 1 коммит с пробой,
   0 просмотров) владелец думал закрыть до готовности; v1.0 — новым чистым репозиторием или с очищенной историей,
   потом DOI (обсуждали Hugging Face: просмотрщик + DOI; или Zenodo). На время публикации статьи — страница
   для рецензентов.
