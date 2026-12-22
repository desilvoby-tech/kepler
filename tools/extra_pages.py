# -*- coding: utf-8 -*-
"""Разделы «Телефоны, Планшеты, Ноутбуки, Компьютеры, Гаджеты и приставки» и страницы по брендам (22.12.2026).
Тексты и рисунки свои. Цены берутся из таблиц страниц /remont-telefonov/, /remont-noutbukov/, /remont-kompyuterov/ —
поменяли цену там, поменяется и здесь. Для планшетов и гаджетов цен нет: «после диагностики».
Вызывает tools/mirror.py: pages(read) -> [(адрес, html)], inject(path, html) — ссылки на бренды в старых разделах."""
import os, html as H, json, re

import model_pages as M

DOMAIN = 'https://kepler.by'
TEL, PH = '+375293213333', '+375 (29) 321-33-33'
POPUP = '#elementor-action%3Aaction%3Dpopup%3Aopen%26settings%3DeyJpZCI6IjE1NzkiLCJ0b2dnbGUiOmZhbHNlfQ%3D%3D'
E = H.escape
DATE = '2026-12-22'        # дата последней правки этих страниц, для sitemap

ART = {
    'phone': '<rect x="70" y="14" width="80" height="162" rx="14"/><path d="M98 26h24M102 164h16"/><path class="g" d="M84 60l22 26-14 14 26 34"/>',
    'tablet': '<rect x="42" y="18" width="136" height="156" rx="12"/><path d="M102 162h16"/><path class="g" d="M66 52h88M66 72h60M66 92h74"/>',
    'laptop': '<rect x="46" y="34" width="128" height="88" rx="8"/><path d="M22 146h176l-12 16H34z"/><path class="g" d="M110 56l-18 26h34l-18 26"/>',
    'pc': '<rect x="66" y="14" width="88" height="162" rx="8"/><circle cx="110" cy="114" r="28"/><path d="M84 36h52M84 52h30"/><path class="g" d="M110 90v48M86 114h48"/>',
    'pad': '<path d="M66 60h88c30 0 40 82 20 88-14 4-24-28-40-28H86c-16 0-26 32-40 28-20-6-10-88 20-88z"/><path class="g" d="M72 78v24M60 90h24"/><circle class="g" cx="142" cy="82" r="5"/><circle class="g" cx="156" cy="96" r="5"/>',
    'console': '<rect x="30" y="62" width="160" height="66" rx="12"/><path d="M46 128v12M174 128v12M48 96h60"/><circle class="g" cx="156" cy="95" r="12"/>',
    'speaker': '<rect x="62" y="22" width="96" height="146" rx="24"/><path d="M62 128h96"/><circle class="g" cx="110" cy="66" r="18"/><path class="g" d="M96 148h28"/>'}

# раздел: (название в меню, адрес, рисунок, откуда цены)
GROUPS = [('Телефоны', '/remont-telefonov/', 'phone', 'remont-telefonov'), ('Планшеты', '/remont-planshetov/', 'tablet', ''),
          ('Ноутбуки', '/remont-noutbukov/', 'laptop', 'remont-noutbukov'), ('Компьютеры', '/remont-kompyuterov/', 'pc', 'remont-kompyuterov'),
          ('Гаджеты и приставки', '/gadzhety-i-pristavki/', 'pad', '')]

# (раздел, адрес внутри, имя в меню, заголовок «Ремонт …», рисунок, вступление, модели, [(признак, что делаем)], абзац, [(вопрос, ответ)])
P = [
 (0, 'realme', 'Realme', 'телефонов Realme', '', 'Меняем экраны, аккумуляторы и разъёмы на Realme. Подбираем детали под точную модель.',
  'Realme C11–C55, Realme 8 и 8i, Narzo 50 и 50i',
  [('Разбит экран', 'Уточняем код модели, проверяем наличие дисплея и называем срок до начала ремонта.'),
   ('Плохо держит заряд', 'Меняем аккумулятор и проверяем, нет ли утечки тока на плате.'),
   ('Не заряжается, шатается кабель', 'Меняем нижнюю плату с разъёмом, вместе с ней обновляется и микрофон.'),
   ('Не ловит сеть', 'Проверяем антенный кабель и межплатный шлейф: после падения они часто отходят.')],
  'У Realme похожие названия у разных телефонов: C30, C30s и C31 — не одно и то же. Код модели есть в настройках в разделе «О телефоне», по нему мы и заказываем деталь.',
  [('Есть ли запчасти на редкие модели?', 'На ходовые обычно есть. На редкие привозим под заказ и заранее называем срок.'), ('Можно узнать цену по телефону?', 'Да, ориентир назовём по модели и описанию поломки. Точную сумму — после бесплатной диагностики при заказе ремонта.')]),

 (0, 'tecno', 'Tecno', 'телефонов Tecno', '', 'Ремонтируем Tecno Spark, Camon и Pova: экраны, батареи, разъёмы. Деталь подбираем под точную модель.',
  'Tecno Spark, Spark Go, Camon и Pova',
  [('Разбит экран', 'Уточняем код модели, проверяем наличие дисплея и называем срок до начала ремонта.'),
   ('Плохо держит заряд', 'Меняем аккумулятор и проверяем, нет ли утечки тока на плате.'),
   ('Не заряжается, шатается кабель', 'Меняем нижнюю плату с разъёмом, вместе с ней обновляется и микрофон.'),
   ('Не ловит сеть', 'Проверяем антенный кабель и межплатный шлейф: после падения они часто отходят.')],
  'Spark Go 2023 и Spark Go 2024 — разные телефоны с разными экранами. Код модели есть в настройках в разделе «О телефоне», по нему мы и заказываем деталь.',
  [('Есть ли запчасти на редкие модели?', 'На ходовые обычно есть. На редкие привозим под заказ и заранее называем срок.'), ('Можно узнать цену по телефону?', 'Да, ориентир назовём по модели и описанию поломки. Точную сумму — после бесплатной диагностики при заказе ремонта.')]),

 (0, 'infinix', 'Infinix', 'телефонов Infinix', '', 'Ремонтируем Infinix Hot, Note и Smart: экраны, батареи, разъёмы. Деталь подбираем под точную модель.',
  'Infinix Hot, Note и Smart',
  [('Разбит экран', 'Уточняем код модели, проверяем наличие дисплея и называем срок до начала ремонта.'),
   ('Плохо держит заряд', 'Меняем аккумулятор и проверяем, нет ли утечки тока на плате.'),
   ('Не заряжается, шатается кабель', 'Меняем нижнюю плату с разъёмом, вместе с ней обновляется и микрофон.'),
   ('Не ловит сеть', 'Проверяем антенный кабель и межплатный шлейф: после падения они часто отходят.')],
  'У Infinix варианты с приставками i, Pro и HD часто требуют разных дисплеев. Код модели есть в настройках в разделе «О телефоне».',
  [('Есть ли запчасти на редкие модели?', 'На ходовые обычно есть. На редкие привозим под заказ и заранее называем срок.'), ('Можно узнать цену по телефону?', 'Да, ориентир назовём по модели и описанию поломки. Точную сумму — после бесплатной диагностики при заказе ремонта.')]),

 (0, 'oppo', 'Oppo', 'телефонов Oppo и Vivo', '', 'Ремонтируем Oppo и Vivo: экраны, батареи, разъёмы. Детали на эти модели часто везём под заказ.',
  'Oppo A и Reno, Vivo Y и V',
  [('Разбит экран', 'Уточняем код модели, проверяем наличие дисплея и называем срок до начала ремонта.'),
   ('Плохо держит заряд', 'Меняем аккумулятор и проверяем, нет ли утечки тока на плате.'),
   ('Не заряжается, шатается кабель', 'Меняем нижнюю плату с разъёмом, вместе с ней обновляется и микрофон.'),
   ('Не ловит сеть', 'Проверяем антенный кабель и межплатный шлейф: после падения они часто отходят.')],
  'У Oppo и Vivo одно название может носить версия 4G и 5G с разными деталями. Сверяем код модели из настроек до заказа.',
  [('Есть ли запчасти на редкие модели?', 'На ходовые обычно есть. На редкие привозим под заказ и заранее называем срок.'), ('Можно узнать цену по телефону?', 'Да, ориентир назовём по модели и описанию поломки. Точную сумму — после бесплатной диагностики при заказе ремонта.')]),

 (1, '', 'Все планшеты', 'планшетов', 'tablet', 'Чиним планшеты с разбитым стеклом, севшей батареей и сломанным разъёмом. Работаем с iPad и планшетами на Android.',
  'Apple iPad, Samsung Galaxy Tab, Lenovo Tab, Huawei MatePad и MediaPad, Xiaomi Pad',
  [('Стекло треснуло, но картинка есть', 'На многих планшетах стекло и матрица раздельные: меняем только стекло с сенсором.'),
   ('Заряжается очень медленно', 'Проверяем кабель, блок, разъём и батарею. Планшету нужен более мощный блок, чем телефону.'),
   ('Не включается после долгого простоя', 'Батарея могла уйти в глубокий разряд. Пробуем оживить её, если не выходит — меняем.'),
   ('Тормозит и зависает', 'Чистим систему и память, при необходимости переустанавливаем прошивку.')],
  'Перед ремонтом планшета полезно сравнить цену работы и его стоимость. Если чинить невыгодно, скажем прямо, ещё до начала работ.',
  [('Сколько стоит ремонт планшета?', 'Цена зависит от модели и типа экрана. Диагностика при заказе ремонта бесплатна, сумму согласуем заранее.'), ('Чините детские планшеты?', 'Да, если под модель есть запчасти. Пришлите фото наклейки сзади, проверим.')]),
 (1, 'ipad', 'iPad', 'iPad', 'tablet', 'Меняем стёкла, дисплеи, батареи и разъёмы на iPad, iPad Air, mini и Pro.',
  'iPad 5–11 поколения, iPad Air, iPad mini, iPad Pro 11 и 12,9',
  [('Разбито стекло iPad', 'На обычных iPad стекло меняется отдельно от матрицы. На Air, mini и Pro они склеены, нужен модуль.'),
   ('Не работает Touch ID после чужого ремонта', 'Проверяем шлейф кнопки: датчик привязан к плате, поэтому родную кнопку важно сохранить.'),
   ('iPad отключён, не подходит пароль', 'Поможем сбросить пароль владельцу. Данные без резервной копии при этом не сохранятся.'),
   ('Погнут корпус', 'Выравниваем рамку перед установкой стекла, иначе новое треснет от напряжения.')],
  'Модель iPad проще всего узнать по номеру на задней крышке: он начинается с буквы A, например A2602. По нему сразу видно, какое стекло нужно.',
  [('Сколько занимает замена стекла?', 'Клею нужно время, чтобы застыть, поэтому iPad лучше оставить в сервисе. Срок назовём при приёме.'), ('Поможете с Apple ID?', 'Подскажем, как восстановить доступ через Apple. Обойти блокировку чужого устройства нельзя.')]),
 (1, 'samsung', 'Samsung Galaxy Tab', 'планшетов Samsung Galaxy Tab', 'tablet', 'Ремонтируем Galaxy Tab A, Tab S и Tab Active: экраны, батареи, разъёмы, кнопки.',
  'Galaxy Tab A7–A9, Tab S6 Lite, Tab S7–S10, более ранние Tab A и Tab E',
  [('Не реагирует часть экрана', 'Проверяем шлейф сенсора и модуль. На Tab S6 Lite меняем стекло вместе с матрицей.'),
   ('Не заряжается', 'Чистим и меняем плату с разъёмом. Проверяем и блок: слабый блок показывает зарядку, но процент не растёт.'),
   ('Не работает S Pen', 'Проверяем перо на другом планшете, затем слой дигитайзера под экраном.'),
   ('Сам включается и выключается', 'Проверяем кнопку питания и батарею.')],
  'У версий с Wi-Fi и с SIM-картой разные платы и иногда разные рамки экрана. Назовите полный код, например SM-T505 или SM-X200.',
  [('Есть смысл менять батарею?', 'Если планшет устраивает по скорости, то да: новая батарея обычно дешевле нового планшета.'), ('Сохранятся данные?', 'При замене экрана, батареи и разъёма память не затрагиваем.')]),
 (1, 'lenovo-huawei', 'Lenovo, Huawei, Xiaomi', 'планшетов Lenovo, Huawei и Xiaomi', 'tablet', 'Чиним Lenovo Tab, Huawei MatePad и MediaPad, Xiaomi Pad и Redmi Pad.',
  'Lenovo Tab M8, M10, P11, P12, Yoga Tab; Huawei MatePad, MediaPad T3, T5; Xiaomi Pad 5–7, Redmi Pad',
  [('Разбит экран Lenovo Tab M10', 'У M10 несколько поколений с разными экранами. Сверяем код на крышке, затем заказываем модуль.'),
   ('MediaPad завис на логотипе', 'Восстанавливаем прошивку, при исправной памяти стараемся сохранить данные.'),
   ('Нет звука', 'Чистим и проверяем динамики, меняем повреждённый.'),
   ('Пропадает Wi-Fi', 'Проверяем антенны и настройки, затем модуль связи на плате.')],
  'Для таких планшетов решает точный код: TB-X606, TB328, AGS2-L09. Он напечатан мелко на задней крышке или есть в настройках.',
  [('Привезёте экран под заказ?', 'Да. Сначала согласуем цену и срок, затем заказываем.'), ('Можно сдать планшет через курьера?', 'Да, курьер заберёт его в Гомеле. Оставьте заявку или позвоните.')]),

 (2, 'macbook', 'MacBook', 'MacBook', '', 'Чиним MacBook Air и Pro: не включается, залит, быстро разряжается, не работает клавиатура или экран.',
  'MacBook Air и Pro 13, 14, 15, 16 на процессорах Intel и Apple M',
  [('Залили MacBook', 'Выключите его и не заряжайте. Разбираем, чистим плату от окислов и проверяем цепи питания.'),
   ('Не горит индикатор зарядки', 'Проверяем блок, разъём и плату питания. На моделях с USB-C смотрим все порты.'),
   ('«Требуется обслуживание» батареи', 'Меняем аккумулятор, после замены проверяем число циклов и ёмкость.'),
   ('Экран тёмный или с полосами снизу', 'Проверяем шлейф матрицы: на части Pro он перетирается от открывания крышки.')],
  'Память и накопитель в новых MacBook распаяны на плате. Поэтому после залития дорога каждая минута: чем раньше начать чистку, тем выше шанс сохранить и компьютер, и файлы.',
  [('Сколько стоит чистка MacBook?', 'Цена есть в таблице выше: чистка MacBook считается отдельно от обычных ноутбуков.'), ('Можно увеличить память?', 'На старых моделях можно заменить накопитель, на новых память распаяна. Проверим вашу модель.')]),
 (2, 'asus', 'Asus', 'ноутбуков Asus', '', 'Ремонтируем Asus VivoBook, ZenBook, TUF и ROG: перегрев, экраны, клавиатуры, петли, питание.',
  'VivoBook, ZenBook, X и K серии, TUF Gaming, ROG Strix и Zephyrus',
  [('Игровой Asus шумит и сбрасывает частоты', 'Чистим систему охлаждения, меняем термопасту, проверяем оба вентилятора.'),
   ('Отваливается крышка у петли', 'Восстанавливаем крепления и меняем петли, пока не порвался шлейф матрицы.'),
   ('Не работают отдельные клавиши', 'Проверяем шлейф. Если вышла из строя сама клавиатура, меняем её.'),
   ('Не включается, но горит индикатор', 'Проверяем память, матрицу и питание платы.')],
  'У VivoBook клавиатура часто приклёпана к верхней крышке. Из-за этого её замена дольше, чем на старых ноутбуках: скажем об этом до ремонта, чтобы цена не стала сюрпризом.',
  [('Как часто чистить игровой ноутбук?', 'Примерно раз в год, а если дома есть животные или пыльно — чаще.'), ('Можно добавить SSD?', 'Чаще всего да. Проверим свободный разъём и подберём накопитель.')]),
 (2, 'hp', 'HP', 'ноутбуков HP', '', 'Чиним HP Pavilion, ProBook, EliteBook, Omen и Victus: питание, перегрев, матрицы, петли.',
  'HP 15 и 250, Pavilion, Envy, ProBook, EliteBook, Omen, Victus',
  [('Мигает Caps Lock, экран чёрный', 'HP кодирует ошибку числом миганий. Считываем код и проверяем память, процессор и BIOS.'),
   ('Не заряжается от родного блока', 'Проверяем центральный контакт штекера: через него ноутбук узнаёт блок.'),
   ('Скрипят и туго идут петли', 'Смазываем или меняем петли, проверяем крепления в корпусе.'),
   ('Шумит на простых задачах', 'Чистим кулер, меняем термопасту, проверяем фоновые программы.')],
  'Модель HP легко перепутать: на крышке написано просто Pavilion. Нужен код с нижней наклейки, например 15-eh1000ur, по нему подбираем матрицу и клавиатуру.',
  [('Чините после скачка напряжения?', 'Да. Проверяем блок и цепь питания, затем говорим, поможет ли ремонт платы.'), ('Ставите Windows?', 'Да, вместе с драйверами. Нужные файлы сохраним, если накопитель исправен.')]),
 (2, 'lenovo', 'Lenovo', 'ноутбуков Lenovo', '', 'Ремонтируем IdeaPad, ThinkPad, Legion и Yoga: от замены разъёма питания до ремонта платы.',
  'IdeaPad 3 и 5, V15, G50, B50, ThinkPad E, L и T, Legion 5, Yoga',
  [('Расшатался разъём питания', 'На старых G и B разъём стоит на кабеле, меняем его. На новых часто нужен паяльник.'),
   ('Не включается после разряда', 'Сбрасываем питание, проверяем батарею и кнопку Novo.'),
   ('Мерцает экран при движении крышки', 'Меняем шлейф матрицы, саму матрицу проверяем отдельно.'),
   ('Не работает тачпад', 'Проверяем, не отключён ли он клавишей, затем драйвер и шлейф.')],
  'ThinkPad обычно выгодно чинить даже через несколько лет: детали доступны, корпус разборный. С недорогими IdeaPad сначала сравниваем цену ремонта и ноутбука.',
  [('Можно увеличить оперативную память?', 'На многих моделях да, но часть памяти бывает распаяна. Проверим и скажем предел.'), ('Сколько занимает чистка?', 'Обычно её можно сделать в день обращения. Срок подтвердим при записи.')]),
 (2, 'acer-dell-msi', 'Acer, Dell, MSI', 'ноутбуков Acer, Dell и MSI', '', 'Чиним Acer Aspire и Nitro, Dell Inspiron и Latitude, игровые MSI, а также Samsung, Sony и Toshiba.',
  'Acer Aspire, Extensa, Nitro, Swift; Dell Inspiron, Vostro, Latitude, XPS; MSI GF, Katana, Modern',
  [('Acer Nitro перегревается в играх', 'Чистим оба радиатора и меняем термопасту. Проверяем, не остановился ли один из кулеров.'),
   ('Dell пишет, что блок питания не распознан', 'Проверяем блок и разъём: при плохом контакте Dell перестаёт заряжать батарею.'),
   ('MSI выключается под нагрузкой', 'Проверяем температуру, питание и батарею.'),
   ('Синий экран', 'Тестируем память и накопитель, затем драйверы.')],
  'У игровых моделей слабое место — охлаждение. Если температура в играх поднялась, а производительность упала, не ждите выключений: чистка дешевле ремонта видеокарты.',
  [('Берёте старые Toshiba и Sony?', 'Да, если есть смысл чинить и доступны детали.'), ('Можно вызвать мастера домой?', 'Да, по Гомелю. Сложный ремонт платы делаем в сервисе.')]),

 (3, 'igrovye-pk', 'Игровые ПК', 'игровых компьютеров', '', 'Находим причину вылетов, низкого FPS и перегрева. Собираем и обновляем игровые компьютеры под ваш бюджет.',
  'Компьютеры на Intel Core и AMD Ryzen с видеокартами GeForce и Radeon',
  [('Компьютер выключается в играх', 'Проверяем блок питания под нагрузкой и температуру: чаще всего дело в них.'),
   ('Упал FPS', 'Смотрим температуру видеокарты, режим памяти и драйверы. Начинаем с того, что не требует покупок.'),
   ('Артефакты на экране', 'Проверяем кабель и монитор, затем видеокарту на стенде.'),
   ('Гудит как пылесос', 'Чистим, меняем термопасту, настраиваем обороты вентиляторов.')],
  'Перед обновлением проверяем, что ограничивает систему: процессор, видеокарта или память. Иногда второй модуль памяти даёт больше, чем дорогая видеокарта.',
  [('Соберёте компьютер из моих деталей?', 'Да. Проверим совместимость, соберём, настроим и проверим под нагрузкой.'), ('Нужно везти монитор?', 'Нет, достаточно системного блока. Монитор берите, если проблема с изображением.')]),
 (3, 'imac-monobloki', 'iMac и моноблоки', 'iMac и моноблоков', '', 'Чиним iMac и моноблоки HP, Lenovo, Asus, Acer: не включаются, тормозят, греются, гаснет экран.',
  'iMac 21,5, 24 и 27; моноблоки HP, Lenovo, Asus, Acer, MSI',
  [('Моноблок тормозит', 'Меняем жёсткий диск на SSD: для старых моноблоков это самое заметное ускорение.'),
   ('Не включается', 'Проверяем блок питания. У iMac он внутри корпуса, у многих моноблоков внешний.'),
   ('Экран тёмный, но звук есть', 'Проверяем подсветку и шлейф матрицы.'),
   ('Перегрев и шум', 'Аккуратно снимаем экран, чистим охлаждение и меняем термопасту.')],
  'Экран большинства iMac приклеен к корпусу. Чтобы добраться до диска или кулера, его снимают и клеят на новую ленту, поэтому работу лучше доверить сервису.',
  [('Можно ли ускорить старый iMac?', 'Да, обычно SSD и чистка дают хороший результат. Проверим модель и память.'), ('Заберёте моноблок из дома?', 'Да, по Гомелю работает курьер. Коробка не обязательна.')]),

 (4, '', 'Все гаджеты', 'гаджетов и приставок', 'pad', 'Чиним игровые приставки, геймпады и умные колонки. Если вашего устройства нет в списке, позвоните: скажем, возьмёмся ли.',
  'PlayStation, Xbox, Nintendo Switch, Steam Deck, DualSense, Joy-Con, Яндекс Станция',
  [('Устройство не включается', 'Проверяем питание, батарею и плату. Начинаем с простого: блок и кабель.'),
   ('Попала вода', 'Не включайте и не заряжайте. Чем раньше почистить плату, тем больше шансов.'),
   ('Не держит заряд', 'Меняем аккумулятор, проверяем зарядку.'),
   ('Сломан разъём', 'Перепаиваем HDMI, USB-C и micro-USB.')],
  'Мелкая электроника часто неразборная на вид, но это не значит, что её нельзя починить. Мастер посмотрит устройство и честно скажет, есть ли смысл в ремонте.',
  [('Сколько стоит ремонт?', 'Цена зависит от устройства и поломки. Назовём её после диагностики, до начала работ.'), ('Можно прийти без записи?', 'Да, но онлайн-запись удобнее: мастер будет вас ждать.')]),
 (4, '/remont-igrovyh-pristavok/', 'Игровые приставки', 'игровых приставок', 'console', 'Ремонтируем PlayStation, Xbox, Nintendo Switch и Steam Deck: перегрев, HDMI, привод, питание.',
  'PlayStation 4 и 5, Xbox One и Series, Nintendo Switch, Steam Deck',
  [('Нет изображения на телевизоре', 'Проверяем кабель и разъём HDMI. Погнутый разъём на PS4 и PS5 перепаиваем.'),
   ('Приставка шумит и выключается', 'Разбираем, чистим радиатор и вентилятор, меняем термопасту.'),
   ('Не читает диски', 'Чистим или меняем лазер. Привод PS5 привязан к плате, учитываем это при ремонте.'),
   ('Switch не заряжается', 'Проверяем порт USB-C и цепь питания на плате.')],
  'На PS5 между процессором и радиатором жидкий металл. Разбирать её дома рискованно: капля металла на плате может замкнуть контакты.',
  [('Как часто чистить приставку?', 'Раз в год-полтора, а если она стала громче — раньше.'), ('Сохранятся игры и сохранения?', 'При чистке и ремонте разъёмов накопитель не трогаем.')]),
 (4, '/remont-gejmpadov/', 'Геймпады', 'геймпадов', 'pad', 'Убираем дрейф стиков, меняем кнопки, батареи и разъёмы на геймпадах PlayStation, Xbox и Nintendo.',
  'DualShock 4, DualSense, Xbox One и Series, Joy-Con, Switch Pro Controller',
  [('Персонаж идёт сам', 'Это дрейф стика. Чистим механизм, если износ сильный — меняем стик.'),
   ('Западают или не срабатывают кнопки', 'Чистим от грязи и напитков, меняем проводящие резинки и шлейф.'),
   ('Не заряжается', 'Меняем разъём или плату зарядки, проверяем батарею.'),
   ('Не подключается к консоли', 'Сбрасываем связь, проверяем антенну и обновляем прошивку.')],
  'При замене можно поставить стики с датчиками Холла: в них нет трущегося слоя, поэтому дрейф появляется намного реже. Скажем, подходит ли такой вариант вашему геймпаду.',
  [('Выгоднее чинить или купить новый?', 'Замена стика обычно дешевле нового оригинального геймпада. Цену назовём сразу после осмотра.'), ('Можно ли починить оба стика сразу?', 'Да, и часто так разумнее: износ у них похожий.')]),
 (4, '/remont-yandeks-stancij/', 'Яндекс Станция', 'Яндекс Станций', 'speaker', 'Чиним умные колонки: нет звука, не включается, не слышит Алису, теряет Wi-Fi.',
  'Яндекс Станция, Станция 2, Макс, Мини, Лайт, Миди',
  [('Колонка не включается', 'Проверяем блок питания: у Станций он своей мощности, другой может не подойти. Затем смотрим разъём.'),
   ('Хрипит или молчит', 'Проверяем динамик и усилитель, меняем повреждённую деталь.'),
   ('Алиса не слышит', 'Проверяем кнопку отключения микрофонов, чистим отверстия, проверяем плату.'),
   ('Не подключается к Wi-Fi', 'Настраиваем сеть. Если дело в модуле связи, скажем, можно ли его восстановить.')],
  'Если колонку залили, отключите её от розетки и не проверяйте, «работает ли ещё». Плата под напряжением окисляется намного быстрее.',
  [('Сбросятся ли настройки?', 'После ремонта питания или динамика — нет. После сброса колонку легко снова добавить в приложении.'), ('Берёте другие колонки?', 'Да, посмотрим JBL и другие. Позвоните и назовите модель.')]),
]


# страницы брендов телефонов, которые уже есть на сайте (из WordPress): только ссылки, дубли не делаем
HAVE = [('iPhone', 'remont-aifonov-v-gomele'), ('Samsung', 'samsung'), ('Xiaomi и Redmi', 'xiaomi'), ('Poco', 'roso'), ('Huawei', 'huawei'), ('Honor', 'honor'),
        ('Lenovo', 'lenovo'), ('Meizu', 'meizu'), ('Sony', 'sony'), ('ZTE', 'zte')]


def links(gi, skip=''):
    old = [(n, GROUPS[0][1] + u + '/') for n, u in HAVE] if gi == 0 else []
    return [x for x in old + [(p[2], url(p)) for p in P if p[0] == gi] if x[1] not in (skip, GROUPS[gi][1])]


def url(p):
    s = p[1]
    return s if s.startswith('/') else GROUPS[p[0]][1] + (s + '/' if s else '')


def prices(read, src):
    """Строки таблицы цен со старой страницы: (работа, цена)."""
    s = re.sub(r'<(script|style|svg).*?</\1>', '', read(src), flags=re.S)
    out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', s, re.S):
        td = [re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', x))).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
        if len(td) >= 2 and re.search(r'\d+ BYN|Бесплатно', td[1]):
            out.append((td[0], re.search(r'(от )?\d+ BYN|Бесплатно', td[1])[0]))
    return list(dict.fromkeys(out))


CSS = '''<style id="kpc-css">.kpc{max-width:1200px;margin:0 auto;padding:24px 16px 48px;color:#1f2230;font-size:17px;line-height:1.6}.kpc *{box-sizing:border-box}.kpc h2{font-size:28px;font-weight:800;margin:44px 0 16px;color:#1f2230;padding:0}.kpc h3{font-size:18px;font-weight:700;margin:0 0 6px;padding:0;color:#1f2230}.kpc p{margin:0 0 12px;max-width:75ch}.kpc a{color:#08791f}
.kpc-c{font-size:14px;color:#5b6472;margin-bottom:16px}.kpc-h{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:24px;align-items:center;background:#1f2230;color:#fff;border-radius:28px;padding:40px 44px}.kpc-h h1{font-size:42px;line-height:1.15;font-weight:800;color:#fff;margin:0 0 16px;padding:0}.kpc-h p{font-size:18px;color:#dfe3ea}.kpc-h svg{width:100%;height:auto;fill:none;stroke:#fff;stroke-width:5;stroke-linecap:round;stroke-linejoin:round}.kpc-h svg .g{stroke:#2fc552}
.kpc-b{display:flex;flex-wrap:wrap;gap:12px;margin-top:20px}.kpc a.kpc-a{display:inline-flex;align-items:center;min-height:48px;padding:10px 24px;border-radius:10px;font-weight:700;background:#088023;color:#fff;text-decoration:none;box-shadow:none}.kpc a.kpc-a.o{background:#fff;color:#1f2230}
.kpc-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}.kpc-g>*{background:#f3f5f8;border-radius:14px;padding:18px}.kpc-g a{display:block;color:#1f2230;font-weight:700;text-decoration:none;box-shadow:none}.kpc-g a:hover{background:#e4f4e7}.kpc-g p{margin:0;font-size:16px}
.kpc table{width:100%;max-width:820px;border-collapse:collapse;margin:0 0 12px}.kpc td{padding:10px 8px;border:0;border-bottom:1px solid #e3e7ee;background:none}.kpc td:last-child{text-align:right;white-space:nowrap;font-weight:700}.kpc details{border:1px solid #dfe3ea;border-radius:12px;padding:14px 18px;margin:0 0 10px;max-width:820px}.kpc summary{cursor:pointer;font-weight:700}.kpc details p{margin:10px 0 0}
@media(max-width:760px){.kpc{font-size:16px;padding-top:14px}.kpc-h{grid-template-columns:1fr;padding:24px 20px;border-radius:20px}.kpc-h h1{font-size:28px}.kpc-h svg{max-width:150px;margin:0 auto}.kpc h2{font-size:23px;margin-top:32px}}</style>'''


# фото устройств для плиток разделов — из медиатеки самого сайта
BRAND_PHOTO = {'remont-aifonov-v-gomele': 'iphone-12-pro', 'samsung': 'galaxy-s25', 'xiaomi': 'xiaomi', 'huawei': 'huawei', 'honor': 'honor-90-lite',
               'asus': 'asus', 'acer-dell-msi': 'dell', 'igrovye-pk': 'pc', 'imac-monobloki': 'monoblock'}


def cards(gi, skip=''):
    """Плитки с картинкой: у брендов телефонов — фото модели, у остальных — рисунок раздела."""
    art = {url(p): p[4] for p in P}
    def pic(u):
        r = M.by.get(u.rstrip('/').rsplit('/', 1)[1]) if gi == 0 else None
        k = u.rstrip('/').rsplit('/', 1)[1]
        ph = BRAND_PHOTO.get(k) if gi in (0, 2, 3) else None
        if ph: return f'<img src="/assets/dev/{ph}.webp" width="160" height="160" loading="lazy" alt="">'
        if gi == 0 and os.path.exists(os.path.join(M.ROOT, 'assets', 'dev', f'd-{k}.svg')): return M.dev(k, k, '', 160)
        return M.TH(r[0], '', 160) if r else f'<svg viewBox="0 0 220 190" aria-hidden="true">{ART[art.get(u) or GROUPS[gi][2]]}</svg>'
    return M.CSS + '<div class="kpm-g">' + ''.join(f'<a class="kpm" href="{DOMAIN}{u}">{pic(u)}<b>{E(n)}</b></a>' for n, u in links(gi, skip)) + '</div>'


# списки моделей для остальной техники: (серия, названия через «;»)
_IPAD = [('iPad', ';'.join(f'iPad {n} ({y})' for n, y in ((11, 2025), (10, 2022), (9, 2021), (8, 2020), (7, 2019), (6, 2018), (5, 2017)))),
         ('iPad Air', 'iPad Air 11 (M2, M3);iPad Air 13 (M2, M3);iPad Air 5;iPad Air 4;iPad Air 3;iPad Air 2;iPad Air'),
         ('iPad mini', 'iPad mini 7;iPad mini 6;iPad mini 5;iPad mini 4;iPad mini 3;iPad mini 2'),
         ('iPad Pro', 'iPad Pro 13;iPad Pro 12,9;iPad Pro 11;iPad Pro 10,5;iPad Pro 9,7')]
_LENOVO = 'Lenovo Tab M8;Lenovo Tab M9;Lenovo Tab M10;Lenovo Tab M11;Lenovo Tab P11;Lenovo Tab P12;Lenovo Yoga Tab'
LAPTOPS = {
    'macbook': [('MacBook Air', 'MacBook Air 11;MacBook Air 13 (Intel);MacBook Air 13 (M1);MacBook Air 13 (M2–M4);MacBook Air 15'),
                ('MacBook Pro', 'MacBook Pro 13 (Intel);MacBook Pro 13 (M1, M2);MacBook Pro 14;MacBook Pro 15;MacBook Pro 16')],
    'asus': [('Asus', 'Asus VivoBook;Asus ZenBook;Asus X-серия;Asus K-серия;Asus ExpertBook;Asus TUF Gaming;Asus ROG Strix;Asus ROG Zephyrus')],
    'hp': [('HP', 'HP 14, 15, 17;HP 250 и 255;HP Pavilion;HP Envy;HP Spectre;HP ProBook;HP EliteBook;HP ZBook;HP Omen;HP Victus')],
    'lenovo': [('Lenovo', 'Lenovo IdeaPad 1 и 3;Lenovo IdeaPad 5;Lenovo V14 и V15;Lenovo G и B серии;Lenovo ThinkPad E;Lenovo ThinkPad L;Lenovo ThinkPad T и X;Lenovo Legion;Lenovo LOQ;Lenovo Yoga')],
    'acer-dell-msi': [('Acer', 'Acer Aspire;Acer Extensa;Acer Nitro;Acer Swift;Acer Predator'), ('Dell', 'Dell Inspiron;Dell Vostro;Dell Latitude;Dell XPS;Dell G-серия'),
                      ('MSI', 'MSI GF;MSI Katana;MSI Modern;MSI Prestige'), ('Другие', 'Samsung;Sony Vaio;Toshiba;Huawei MateBook;Xiaomi RedmiBook;Honor MagicBook')]}
OTHER = {(3, 'imac-monobloki'): [('iMac', 'iMac 21,5;iMac 24;iMac 27'), ('Моноблоки', 'Моноблок HP;Моноблок Lenovo;Моноблок Asus;Моноблок Acer;Моноблок MSI')],
         (4, '/remont-igrovyh-pristavok/'): [('PlayStation', 'PlayStation 5 Pro;PlayStation 5 Slim;PlayStation 5;PlayStation 4 Pro;PlayStation 4 Slim;PlayStation 4'),
                                              ('Xbox', 'Xbox Series X;Xbox Series S;Xbox One X;Xbox One S;Xbox One'),
                                              ('Nintendo', 'Nintendo Switch 2;Nintendo Switch OLED;Nintendo Switch Lite;Nintendo Switch'), ('Steam Deck', 'Steam Deck OLED;Steam Deck')],
         (4, '/remont-gejmpadov/'): [('PlayStation', 'DualSense;DualSense Edge;DualShock 4'), ('Xbox', 'Геймпад Xbox Series;Геймпад Xbox One'), ('Nintendo', 'Joy-Con;Switch Pro Controller')],
         (4, '/remont-yandeks-stancij/'): [('Яндекс', 'Яндекс Станция;Станция 2;Станция Макс;Станция Миди;Станция Дуо Макс;Станция Мини;Станция Мини 3;Станция Лайт;Станция Лайт 2;Станция Стрит')]}

# фото серий планшетов/ноутбуков/моноблоков/приставок/геймпадов/станций — из catalog.onliner.by (22.12.2026, владелец:
# не должно быть фото запчастей). Реальное фото модели, если есть, иначе рисунок категории (ART).
_IPAD_PHOTO = {'iPad': 'ipad', 'iPad Air': 'ipad-air', 'iPad mini': 'ipad-mini', 'iPad Pro': 'ipad-pro'}
_LENOVO_TAB_PHOTO = {'Lenovo': 'lenovo-tab'}
TAB_SHOP_PHOTO = {'Samsung': 'samsung-tab', 'Huawei и Honor': 'huawei-tab', 'Xiaomi': 'xiaomi-tab', 'Другие': 'other-tab'}
LAPTOP_PHOTO = {'macbook': {'MacBook Air': 'macbook-air', 'MacBook Pro': 'macbook-pro'}, 'asus': {'Asus': 'asus-laptop'}, 'hp': {'HP': 'hp-laptop'},
                'lenovo': {'Lenovo': 'lenovo-laptop'}, 'acer-dell-msi': {'Acer': 'acer-laptop', 'Dell': 'dell-laptop', 'MSI': 'msi-laptop', 'Другие': 'other-laptop'}}
OTHER_PHOTO = {(3, 'imac-monobloki'): {'iMac': 'imac', 'Моноблоки': 'monoblock'},
               (4, '/remont-igrovyh-pristavok/'): {'PlayStation': 'ps5', 'Xbox': 'xbox', 'Nintendo': 'nintendo', 'Steam Deck': 'steamdeck'},
               (4, '/remont-gejmpadov/'): {'PlayStation': 'ps-pad', 'Xbox': 'xbox-pad', 'Nintendo': 'nintendo-pad'},
               (4, '/remont-yandeks-stancij/'): {'Яндекс': 'yandex-station'}}


def _photo(key, n=96):
    """<img> реальным фото серии (assets/dev/<key>.webp), если файл существует, иначе пусто."""
    if key and os.path.exists(os.path.join(M.ROOT, 'assets', 'dev', f'{key}.webp')):
        return f'<img src="/assets/dev/{key}.webp" width="{n}" height="{n}" loading="lazy" alt="">'
    return ''


def lists(gi, slug):
    """Поиск по моделям на страницах планшетов, ноутбуков и гаджетов (у телефонов — M.grid)."""
    def plain(groups, art=None, photos=None):
        art = art or {1: 'tablet', 2: 'laptop', 3: 'pc'}.get(gi) or {'/remont-gejmpadov/': 'pad', '/remont-yandeks-stancij/': 'speaker'}.get(slug, 'console')
        icon = f'<svg class="kpm-ph" viewBox="0 0 220 190" aria-hidden="true" style="width:64px;stroke-width:8">{ART[art]}</svg>'
        def pic(s): return _photo((photos or {}).get(s)) or icon
        return [(n, s, False, M.card(n, POPUP, pic=pic(s))) for s, t in groups for n in t.split(';')]
    def shop(pat, s, photo=None):
        L = sorted((r for r in M.TABS if re.match(pat, r['n'])), key=lambda r: M.nat(r['n']), reverse=True)
        pic = _photo(photo, 160)
        return [(r['n'], s, False, M.extra(r, POPUP, pic or None)) for r in L]
    items = []
    if gi == 1:
        ipad, sam = plain(_IPAD, photos=_IPAD_PHOTO), shop('Samsung', 'Samsung', TAB_SHOP_PHOTO['Samsung'])
        rest = (shop('Huawei|Honor', 'Huawei и Honor', TAB_SHOP_PHOTO['Huawei и Honor']) + shop('Xiaomi|Redmi|Poco', 'Xiaomi', TAB_SHOP_PHOTO['Xiaomi'])
                + shop('(?!Samsung|Huawei|Honor|Xiaomi|Redmi|Poco)', 'Другие', TAB_SHOP_PHOTO['Другие']) + plain([('Lenovo', _LENOVO)], photos=_LENOVO_TAB_PHOTO))
        if slug == 'ipad': items = ipad
        elif slug == 'samsung': items = [(n, 'Samsung', p, h) for n, _, p, h in sam]
        elif slug == 'lenovo-huawei': items = rest
        else: items = [(n, 'iPad', p, h) for n, _, p, h in ipad] + sam + rest
    elif gi == 2 and slug in LAPTOPS: items = plain(LAPTOPS[slug], photos=LAPTOP_PHOTO.get(slug))
    elif (gi, slug) in OTHER: items = plain(OTHER[gi, slug], photos=OTHER_PHOTO.get((gi, slug)))
    return ('<h2>Выберите модель</h2>' + M.CSS + M.picker(items)) if items else ''


def inject(path, h):
    """Ссылки на бренды внизу старых страниц «Телефоны», «Ноутбуки», «Компьютеры»."""
    if path == '/remont-telefonov/remont-aifonov-v-gomele/':  # 22.12.2026: смарт-часы не ремонтируем
        h, n = re.subn(r'<li><strong>Ремонт Apple Watch:</strong>.{0,3}Восстановление работоспособности умных часов\.</li>', '', h)
        h = h.replace('MacBook, Apple Watch и AirPods', 'MacBook и AirPods')
        if n != 1 or 'Apple Watch' in h:
            raise SystemExit('ОШИБКА: на странице iPhone изменился текст про Apple Watch')
    b = path[len(M.T):].strip('/') if path.startswith(M.T) else ''
    if b in M.by:                                        # страница бренда: выбор модели с фото, перед «Частыми поломками»
        i = h.index('Частые поломки')
        i = [m.start() for m in re.finditer(r'<(?:section|div) class="elementor-(?:section elementor-top-section|element [^"]*e-parent)', h[:i])][-1]
        h = h[:i] + f'{CSS}{M.CSS}<div class="kpc"><h2>Выберите модель</h2>{M.grid(b, popup=POPUP)}</div>' + h[i:]
    for gi, g in enumerate(GROUPS):
        if g[3] and path == g[1]:
            m = re.search(r'<footer\s[^>]*data-elementor-type="footer"', h)
            t = {0: 'Ремонт телефонов по брендам', 2: 'Ремонт ноутбуков по брендам', 3: 'Что ещё ремонтируем'}[gi]
            return h[:m.start()] + f'{CSS}<div class="kpc"><h2>{t}</h2>{cards(gi)}</div>' + h[m.start():]
    return h


def make(tpl, a, b, u, h1, title, desc, body, chain, what):
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': DOMAIN + u, 'url': DOMAIN + u, 'name': title, 'description': desc, 'inLanguage': 'ru-RU', 'isPartOf': {'@id': DOMAIN + '/#website'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': DOMAIN + x} for i, (n, x) in enumerate(chain, 1)]},
        {'@type': 'Service', 'name': h1, 'serviceType': 'Ремонт ' + what, 'areaServed': 'Гомель', 'provider': {'@type': 'LocalBusiness', 'name': 'Сервисный центр Кеплер', 'telephone': TEL,
         'url': DOMAIN + '/', 'address': {'@type': 'PostalAddress', 'streetAddress': 'ул. Рогачёвская, 13', 'addressLocality': 'Гомель', 'postalCode': '246022', 'addressCountry': 'BY'}}}]}
    h = tpl[:a] + body + tpl[b:]
    h = re.sub(r'<title>.*?</title>', lambda m: f'<title>{E(title)}</title>', h, count=1, flags=re.S)
    for k, v in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:url"', DOMAIN + u)):
        h, n = re.subn(rf'<meta {k} content="[^"]*"', lambda m: f'<meta {k} content="{E(v)}"', h, count=1)
        assert n == 1, k
    h = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{DOMAIN}{u}" />', h, count=1)
    h = re.sub(r'<script type="application/ld\+json" class="yoast-schema-graph">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>', h, count=1, flags=re.S)
    h = re.sub(r'<link rel="alternate" title="[^>]*(?:oembed|/pages/)[^>]*>|<meta property="article:modified_time"[^>]*>|<meta name="twitter:(?:label|data)1"[^>]*>', '', h)
    h = re.sub(r'<link rel=.shortlink.[^>]*>', '', h)
    return h


def pages(read):
    tpl = read('remont-monitorov')
    a = tpl.index('<div data-elementor-type="wp-page"')
    b = re.search(r'<footer\s[^>]*data-elementor-type="footer"', tpl).start()
    out = []
    for p in P:
        gi, _, name, what, art, lead, models, faults, note, faq = p
        g, u = GROUPS[gi], url(p)
        h1 = f'Ремонт {what} в Гомеле'
        title = h1 + ' | Kepler' if len(h1) > 44 else h1 + ' — цены, гарантия | Kepler'
        desc = f'{h1}. {lead.split(". ")[0].rstrip(".")}. Диагностика бесплатна при заказе ремонта. {PH}'
        chain = [('Главная', '/')] + ([(g[0], g[1])] if u != g[1] else []) + [(name if u != g[1] else g[0], u)]
        crumbs = ' › '.join(f'<a href="{DOMAIN}{x}">{E(n)}</a>' for n, x in chain[:-1]) + f' › {E(chain[-1][0])}'
        rows = prices(read, g[3]) if g[3] else []
        if g[3] and not rows:
            raise SystemExit(f'ОШИБКА: не нашёл таблицу цен на странице {g[3]}')
        if gi == 2 and name != 'MacBook':
            rows = [r for r in rows if 'MacBook' not in r[0]]
        if name == 'MacBook':
            rows = [r for r in rows if r[0] != 'Чистка ноутбука от пыли']
        pr = ('<table>' + ''.join(f'<tr><td>{E(x)}</td><td>{E(y)}</td></tr>' for x, y in rows) + '</table><p>Это базовые цены. Итог зависит от модели и запчасти, его согласуем до начала работ.</p>') if rows else \
            '<p>Цена зависит от модели и поломки. Диагностика бесплатна при заказе ремонта: мастер найдёт причину и назовёт сумму до начала работ. Ориентир можно узнать по телефону.</p>'
        body = f'''{CSS}<div class="kpc" role="main"><nav class="kpc-c" aria-label="Путь">{crumbs}</nav>
<div class="kpc-h"><div><h1>{E(h1)}</h1><p>{E(lead)}</p><div class="kpc-b"><a class="kpc-a" href="{POPUP}">Заказать ремонт</a><a class="kpc-a o" href="tel:{TEL}">{PH}</a></div></div><svg viewBox="0 0 220 190" aria-hidden="true">{ART[art or g[2]]}</svg></div>
{('<h2>Выберите модель</h2>' + M.CSS + M.grid(p[1], popup=POPUP)) if gi == 0 and (p[1] in M.by or any(r['b'] == p[1] for r in M.MORE)) else ''}
{lists(gi, p[1])}
<h2>Частые поломки</h2><div class="kpc-g">{''.join(f'<div><h3>{E(x)}</h3><p>{E(y)}</p></div>' for x, y in faults)}</div>
<h2>Какие модели ремонтируем</h2><p>{E(models)}.</p><p>{E(note)}</p>
<h2>Сколько стоит</h2>{pr}
<h2>Как проходит ремонт</h2><p>1. Позвоните или <a href="#online-zapis">запишитесь онлайн</a>. 2. Привезите устройство на ул. Рогачёвскую, 13 (Пн–Пт 10:00–18:30, Сб–Вс 10:00–16:00) или вызовите курьера. 3. Мастер находит причину, вы согласуете цену. 4. Ремонтируем, проверяем и выдаём с гарантией до 2 лет, срок зависит от вида работ.</p>
<h2>Вопросы и ответы</h2>{''.join(f'<details><summary>{E(q)}</summary><p>{E(x)}</p></details>' for q, x in faq)}
<h2>{'Выберите устройство' if u == g[1] else 'Другие разделы'}</h2>{cards(gi, u)}</div>'''
        h = make(tpl, a, b, u, h1, title, desc, body, chain, what)
        out.append((u, h))
    rows = prices(read, 'remont-telefonov')
    for r in M.DB['items']:
        h1, title, desc, body, chain = M.body(r, rows, ART['phone'], POPUP, TEL, PH, DOMAIN)
        out.append((M.path(r), make(tpl, a, b, M.path(r), h1, title, desc, CSS + M.CSS + body, chain, r['n'])))
        for k in M.SVC:
            if k in r['k']:
                h1, title, desc, body, chain = M.service(r, k, rows, POPUP, TEL, PH, DOMAIN)
                out.append((M.spath(r, k), make(tpl, a, b, M.spath(r, k), h1, title, desc, CSS + M.CSS + body, chain, r['n'])))
    return out


def menu():
    """Меню для kepler-extra.js: [[раздел, адрес, [[имя, адрес], …]], …]"""
    return [[g[0], g[1], [list(x) for x in links(gi)]] for gi, g in enumerate(GROUPS)]
