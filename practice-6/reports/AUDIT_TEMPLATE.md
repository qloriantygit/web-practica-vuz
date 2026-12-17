# 01. Аудит CSS-архитектуры

Автор / группа: __________________ · Репозиторий: __________________ · Commit до правок: `3532c15`

## Гипотеза
Vendor подключён вне слоёв и содержит глобальные селекторы; normal-декларации без слоя выше всех именованных normal-слоёв. Важность сравнивается раньше слоя, а для важных правил приоритет слоёв обратный. Слой не заменяет ограничение области селектора, нативную семантику и валидацию.

## Инвентаризация дефектов
Строки файлов относятся к baseline. Mxx — идентификатор строки браузерной матрицы (без заголовка). Вычисленные значения и совпавшие объявления получены из Chromium CDP, а не из вручную нарисованных скриншотов DevTools.

| ID | Симптом и воспроизведение | Файл:строка | Правило и каскад | Первопричина | Исправление | Проверка |
|---|---|---|---|---|---|---|
| A-01 | Все варианты внутри workbench синие; открыть кнопки | css/app.css:3; css/legacy.css:3 | `#workbench .ui-button` background #2939a8, unlayered, 1-1-0; выше normal components/states независимо от ID. | Импорт без слоя и захват чужого API | Импорт layer(legacy); убрать чужой селектор | M01, M29, M36, M58 |
| A-02 | Danger не реагирует на hover | css/legacy.css:4 | `#workbench .ui-button.is-danger` background #a41e24 important, 1-2-0; важность раньше слоя. | Важное правило подрядчика для чужой кнопки | Удалить конфликтное объявление, сохранить vendor-widget; токены danger | M03, M28 |
| A-03 | Прямоугольные кнопки | css/legacy.css:2 | `button` border-radius:0, unlayered, 0-0-1; сильнее `.ui-button` в components. | Глобальное правило тега | Ограничить `.legacy-widget button` | M56 |
| A-04 | Кнопка вне workbench не меняет цвет при смене темы | css/components.css:4,7 | `.ui-button--primary` background #3659d9 и `.ui-button--danger` #b42336, components, 0-1-0; значения не зависят от темы. | Жёсткая палитра | Семантические токены accent/danger-action/ink | M27, M28, M58 |
| A-05 | Два блока базового селектора кнопки | css/components.css:2–3 | `.ui-button` padding-inline:1.25rem во втором блоке меняет часть padding первого; равны слой и вес 0-1-0, позднее правило. | Дублирование базы | Объединить padding и letter-spacing | npm test 11 |
| A-06 | Фокус кнопки пропадает при Tab | css/states.css:6 | `.ui-button:focus` outline:none, states, 0-2-0; выше base :where(:focus-visible), 0-0-0. | Удаление outline без замены | Видимый outline для focus-visible | M02 |
| A-07 | Поле без видимого фокуса | css/legacy.css:7 | `input` outline:none, unlayered, 0-0-1; выше base :where(:focus-visible). | Глобальное отключение фокуса | Убрать правило, добавить focus-visible поля | M59 |
| A-08 | Пустое required поле красное при загрузке | css/states.css:9–10 | `.ui-field:has(input:invalid) input` border-color:#b42336; states, 0-2-2; выше `.ui-field input` в components. | Псевдокласс :invalid активен до действия | Связать CSS с aria-invalid после blur/submit | M05, M06, M32–34 |
| A-09 | Ошибочная подсказка остаётся общей | js/app.js:18–34; index.html, #user-name | JS меняет aria-invalid, но не содержание hint; name не связан с hint. Каскад не решает содержание. | Семантическая связь и UX-логика не завершены | aria-describedby, validate(), понятный текст, фокус первой ошибки | M06, M32–35 |
| A-10 | На 320 px поля выходят за трек | css/components.css:12 | `.ui-field input, .ui-field textarea` min-width:20rem, components, 0-1-1; min-width ограничивает width:100%. | Жёсткая минимальная ширина поля | min-width:0, max-width:100%; minmax(0,1fr) | M15, M21 |
| A-11 | Карточка шире контейнера | css/components.css:17 | `.ui-card` min-width:22rem, components, 0-1-0; минимальный размер сильнее доступной ширины трека. | Неадаптивное ограничение карточки | min-width:0, перенос длинного текста | M07, M37 |
| A-12 | Абзац внутри warning в карточке серый и мелкий | css/components.css:21; css/legacy.css:6 | `.ui-card p` color:var(--color-muted) (components); font-size:.69rem (unlayered legacy) сильнее .ui-alert p (components). Прямой color сильнее наследуемого. | Карточка захватывает чужих потомков | Собственные прямые дочерние элементы; убрать legacy-захват | M08 |
| A-13 | Danger tag выглядит как залитая кнопка | css/states.css:11; css/legacy.css:5 | `.is-danger` background:#c12236, states, 0-1-0; выше components `.ui-tag--danger`; unlayered `.is-danger` color:#fff сильнее обоих. | Глобальное состояние разных семейств | Убрать is-danger из HTML и CSS, использовать модификаторы | M09, M38 |
| A-14 | Тег получает чужой padding | css/states.css:12 | `:is(.ui-card, #workbench) .ui-tag` padding-inline:1rem, states, 1-1-0; :is берёт максимальную специфичность ID. | Контекстная зависимость и ID в :is | Оставить padding только в базе тега | npm test 13, M09 |
| A-15 | Неинтерактивная метка ведёт себя как кнопка | css/states.css:13 | `.ui-tag:hover` cursor:pointer, filter:brightness(.94), states, 0-2-0; активируется без действия. | Ложное состояние взаимодействия | Убрать hover у меток | M09 |
| A-16 | Текст уведомления нечитаем в dark | css/components.css:29,32–35 | `.ui-alert` color:#111827, components; варианты меняют фон, но не текст. | Жёсткий общий цвет поверх тёмной подложки | Для каждого варианта собственные semantic color и bg | M10, M43–50 |
| A-17 | Switch недоступен клавиатурой | css/components.css:44 | `.ui-switch input` display:none, components, 0-1-1; исключает input из фокуса. | Неверное визуальное скрытие | Абсолютное позиционирование, clip-path; фокус на track | M11, M52 |
| A-18 | Окно не модальное, Escape не закрывает | js/app.js:15 | `dialog.show()` создаёт немодальное окно; CSS backdrop не заменяет top layer. | Ошибочный нативный API | showModal(), сохранить form method=dialog | M13, M14, M54, M55, M60 |
| A-19 | Движение не учитывает системный режим | css/components.css:2,45–46; css/states.css:2,14 | transition и transform применяются всегда; нет условия prefers-reduced-motion. | Нет адаптации к предпочтениям | Условный states-блок отключает движение | M57 |
| A-20 | Disabled блокируется только указателем | css/states.css:8 | `.ui-button:disabled` pointer-events:none; состояние disabled уже нативное, но курсор не показывает запрет. Hover-правила не исключают disabled. | Смешение визуального и нативного состояния | :not(:disabled) для hover/active; cursor:not-allowed | M04 |

## Три трассировки каскада

1. Primary в #workbench → background-color. Author normal: `.ui-button--primary` (components, 0-1-0, components.css:4) задаёт #3659d9; `#workbench .ui-button` (unlayered, 1-1-0, legacy.css:3) задаёт #2939a8. Побеждает unlayered независимо от порядка импорта и веса. На hover states также проигрывает unlayered. CDP: до rgb(41,57,168), после rgb(54,89,217). Теперь `.ui-button--primary` использует --color-accent; legacy не совпадает. См. evidence/buttons-before.png, buttons-after.png.
2. Danger tag внутри карточки → background-color и color. Author normal `.ui-tag--danger` (components, 0-1-0, components.css:28) использует danger-bg; `.is-danger` (states, 0-1-0, states.css:11) позднее по слою и задаёт #c12236; unlayered `.is-danger` (0-1-0, legacy.css:5) отдельно задаёт белый color. `:is(.ui-card, #workbench) .ui-tag` (states, 1-1-0) меняет padding, а не фон. CDP: фон до rgb(193,34,54), после rgb(255,240,242). Удалён общий класс, сохранён ui-tag--danger. См. evidence/cards-before.png, cards-after.png.
3. #user-email до взаимодействия → border-top-color. Author normal `.ui-field input` (components, 0-1-1, components.css:12) задаёт --color-border; `.ui-field:has(input:invalid) input` (states, 0-2-2, states.css:9) задаёт #b42336. Required пустое уже invalid; states выше components. CDP: до rgb(180,35,54), после rgb(104,119,142). После исправления states совпадает только после JS aria-invalid=true, а начальная граница берётся из --color-control-border. См. evidence/fields-before.png, fields-after.png.

Полный вывод совпавших правил: evidence/cascade-before.json и cascade-after.json. Это машиночитаемые CSS traces через протокол DevTools; скриншоты интерфейса приложены отдельно. Для сдачи именно скриншотов панели DevTools откройте исходную ветку main и повторите три трассировки вручную.

## Вывод
Слои, локальные модификаторы и токены устраняют каскадные утечки. Валидация, диалог и переключатели потребовали также корректного HTML/JS. CSS не подменяет семантику.
