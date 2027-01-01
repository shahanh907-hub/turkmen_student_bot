from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup

import database as db

RU_TO_TK = {
    "🚫 ЧС": "🚫 Gara sanaw",
    "✅ Проверить": "✅ Barla",
    "🚗 Поездки": "🚗 Ýolagçylar",
    "🏠 Жильё": "🏠 Jaý",
    "💰 Обмен валют": "💰 Pul çalşygy",
    "📢 Объявления": "📢 Bildirişler",
    "🏢 Организации": "🏢 Edaralar",
    "📢 Канал": "📢 Kanal",
    "🌆 Город и встречи": "🌆 Şäher we duşuşyklar",
    "⏰ Напоминания": "⏰ Ýatlatmalar",
    "🎓 Вузы Перми": "🎓 Permiň ýokary okuw jaýlary",
    "📰 Новости вузов": "📰 Ýokary okuw jaýlarynyň täzelikleri",
    "➕ Предложить новость вузу": "➕ Ýokary okuw jaýy barada täzelik teklip etmek",
    "📣 Пригласить друзей": "📣 Dostlary çagyrmak",
    "🔗 Открыть источник": "🔗 Çeşmäni açmak",
    "🛂 Виза и документы": "🛂 Wiza we resminamalar",
    "💼 Работа и подработка": "💼 Iş we goşmaça iş",
    "🌐 Язык / Dil": "🌐 Dil / Язык",
    "🌐 Dil": "🌐 Dil",
    "❓ Вопросы и ответы": "❓ Sorag-jogap",
    "ℹ️ Помощь": "ℹ️ Kömek",
    "🔙 Назад": "⬅️ Yza",
    "🔙 Главное меню": "⬅️ Esasy menýu",
    "❌ Отмена": "❌ Ýatyr",
    "📋 Посмотреть ЧС": "📋 Gara sanawy görmek",
    "➕ Добавить в ЧС": "➕ Gara sana goşmak",
    "📋 Все поездки": "📋 Ähli saparlar",
    "➕ Добавить поездку": "➕ Sapary goşmak",
    "📋 Все объявления": "📋 Ähli bildirişler",
    "➕ Добавить жильё": "➕ Jaý barada bildiriş goşmak",
    "📋 Белый список": "📋 Ak sanaw",
    "🚫 Чёрный список обменников": "🚫 Pul çalşyjylaryň gara sanawy",
    "➕ Добавить обменник": "➕ Pul çalşyjyny goşmak",
    "⭐ Оценить обменник": "⭐ Pul çalşyjyny bahalandyrmak",
    "📋 Найти подработку": "📋 Goşmaça iş gözlemek",
    "➕ Разместить вакансию": "➕ Iş bildirişini ýerleşdirmek",
    "🌐 Официальные источники": "🌐 Resmi çeşmeler",
    "🛂 Виза и срок пребывания": "🛂 Wiza we bolmagyň möhleti",
    "🪪 Миграционный учет": "🪪 Migrasiýa hasaby",
    "💼 Работа и документы": "💼 Iş we resminamalar",
    "📅 Ближайшие события": "📅 Ýakyn wagtda geçiriljek çäreler",
    "➕ Предложить событие": "➕ Çäräni teklip etmek",
    "📇 Контакты сообщества": "📇 Jemgyýetiň kontaktlary",
    "➕ Предложить контакт": "➕ Kontakty teklip etmek",
    "⚠️ Сообщить об устаревшем": "⚠️ Könelişen maglumat barada habar bermek",
    "➕ Добавить напоминание": "➕ Ýatlatma goşmak",
    "📋 Мои напоминания": "📋 Ýatlatmalarym",
    "🇷🇺 Русский": "🇷🇺 Rus dili",
    "🇹🇲 Türkmençe": "🇹🇲 Türkmençe",
    "Товар/Услуга": "Haryt/Hyzmat",
    "Ищу/Предлагаю": "Gözleýärin/Teklif edýärin",
    "Событие": "Çäre",
    "👋 Привет,": "👋 Salam,",
    "👋 Салам,": "👋 Salam,",
    "🇹🇲 Я бот-помощник для туркменов в Перми": "🇹🇲 Men Perm şäherindäki türkmenler üçin kömekçi bot.",
    "🇹🇲 Твой личный кабинет": "🇹🇲 Şahsy otagyň",
    "📌 Что я умею:": "📌 Men näme edip bilýärin:",
    "• 🚫 Добавлять мошенников в ЧС": "• 🚫 Aldawçylary gara sana goşmak",
    "• ✅ Проверять людей": "• ✅ Adamlary barlamak",
    "• 🚗 Искать попутчиков": "• 🚗 Ýoldaş gözlemek",
    "• 🏠 Находить жильё": "• 🏠 Jaý gözlemek",
    "• 💰 Безопасный обмен валют": "• 💰 Ygtybarly pul çalşygy",
    "• 📢 Доска объявлений": "• 📢 Bildirişler tagtasy",
    "• 🏢 Давать контакты организаций": "• 🏢 Guramalaryň kontaktlary",
    "• 📢 Новости и канал": "• 📢 Täzelikler we kanal",
    "• 📢 Канал с новостями": "• 📢 Täzelikler kanaly",
    "• 🛂 Официальные источники по визе и документам": "• 🛂 Wiza we resminamalar boýunça resmi çeşmeler",
    "• 💼 Искать и публиковать подработку": "• 💼 Goşmaça iş gözlemek we bildiriş ýerleşdirmek",
    "• 🌆 Афиша и контакты сообщества": "• 🌆 Çäreler we jemgyýetiň kontaktlary",
    "• ⏰ Напоминания о выбранных датах": "• ⏰ Saýlanan seneler barada ýatlatmalar",
    "👇 Нажимай на кнопки внизу!": "👇 Aşakdaky düwmeleri bas!",
    "👋 Главное меню": "👋 Esasy menýu",
    "📅 Пока нет проверенных событий.": "📅 Häzirlikçe barlanan çäre ýok.",
    "📇 Пока нет проверенных контактов сообщества.": "📇 Häzirlikçe barlanan jemgyýet kontaktlary ýok.",
    "🏠 Пока нет объявлений": "🏠 Häzirlikçe bildiriş ýok.",
    "🚗 Пока нет поездок": "🚗 Häzirlikçe sapar ýok.",
    "📢 Пока нет объявлений.": "📢 Häzirlikçe bildiriş ýok.",
    "📢 У тебя пока нет объявлений.": "📢 Häzirlikçe seniň bildirişiň ýok.",
    "💼 Пока нет объявлений о работе.\nБудь первым — нажми «➕ Разместить вакансию».": "💼 Häzirlikçe iş bildirişi ýok.\nIlkinji bol — «➕ Iş bildirişini ýerleşdirmek» düwmesine bas.",
    "✅ Объявление о работе опубликовано.": "✅ Iş bildirişi ýerleşdirildi.",
    "🎓 ВУЗЫ ПЕРМИ\n\nЗдесь публикуются новости вузов после проверки источника. Для важных сроков и решений всегда сверяйся с официальным сайтом своего вуза.": "🎓 PERMIŇ ÝOKARY OKUW JAÝLARY\n\nBu ýerde çeşmesi barlanylandan soň ýokary okuw jaýlarynyň täzelikleri ýerleşdirilýär. Möhüm möhletler we kararlar üçin öz ýokary okuw jaýyňyň resmi sahypasyny barla.",
    "📰 Проверенных новостей вузов пока нет. Не полагайся на слухи — проверь информацию на официальном сайте своего вуза.": "📰 Häzirlikçe barlanan ýokary okuw jaýy täzelikleri ýok. Myş-myşlara ynanma — maglumaty öz ýokary okuw jaýyňyň resmi sahypasynda barla.",
    "Отправь одним сообщением четыре части, каждую с новой строки:\n1) название вуза\n2) заголовок\n3) краткое описание\n4) ссылка на официальный источник (http:// или https://).\n\nПубликация появится только после проверки. Не отправляй личные данные. Для отмены отправь /cancel.": "Bir habarda dört bölümi iber, her birini täze setirden ýaz:\n1) ýokary okuw jaýynyň ady\n2) sözbaşy\n3) gysgaça düşündiriş\n4) resmi çeşmäniň baglanyşygy (http:// ýa-da https://).\n\nMaglumat barlanandan soň ýerleşdiriler. Şahsy maglumatlary iberme. Ýatyrmak üçin /cancel iber.",
    "Нужны вуз, заголовок, описание и ссылка на источник — каждое с новой строки.": "Ýokary okuw jaýynyň ady, sözbaşy, düşündiriş we çeşmäniň baglanyşygy gerek — her birini täze setirden ýaz.",
    "Сократи название вуза до 120, а заголовок до 180 символов.": "Ýokary okuw jaýynyň adyny 120, sözbaşyny 180 simwola çenli gysgalt.",
    "Описание должно быть от 1 до 2500 символов.": "Düşündiriş 1-den 2500-e çenli simwol bolmaly.",
    "Ссылка должна начинаться с http:// или https:// и вести на источник.": "Baglanyşyk http:// ýa-da https:// bilen başlamaly we çeşmä alyp barmaly.",
    "✅ Новость отправлена модератору. Она появится в разделе вузов после проверки источника.": "✅ Täzelik barlag üçin iberildi. Çeşmesi barlanandan soň ýokary okuw jaýlary bölüminde peýda bolar.",
    "✅ Новость проверена и опубликована.": "✅ Täzelik barlanyp, çap edildi.",
    "Новость не была опубликована.": "Täzelik çap edilmedi.",
    "👉 Подпишись на канал сообщества": "👉 Jemgyýet kanalyna ýazyl.",
    "Не удалось получить ссылку на бота. Попробуй позже.": "Botuň baglanyşygyny alyp bolmady. Soňrak synanyş.",
    "Пригласи друзей, которым может пригодиться помощь и проверенная информация.": "Kömege we barlanan maglumata mätäç bolup biljek dostlaryňy çagyr.",
    "✅ Событие отправлено на проверку. Оно появится в афише после одобрения.": "✅ Çäre barlaga iberildi. Makullanylandan soň afişada peýda bolar.",
    "✅ Контакт отправлен на проверку и появится в каталоге после одобрения.": "✅ Kontakt barlaga iberildi we makullanylandan soň katalogda peýda bolar.",
    "Спасибо! Сообщение сохранено и отправлено на проверку.": "Sag bol! Habaryň saklandy we barlaga iberildi.",
    "❓ ВОПРОСЫ И ОТВЕТЫ\n\n🚀 Как начать пользоваться ботом?\nВыбери нужный раздел в меню — бот подскажет, что делать дальше.\n\n💼 Как найти подработку или разместить вакансию?\nОткрой «Работа и подработка», чтобы посмотреть объявления или добавить своё.\n\n🏠 Как разместить жильё или найти попутчика?\nОткрой «Жильё» или «Поездки» и выбери добавление либо просмотр объявлений.\n\n📢 Как подать обычное объявление?\nОткрой раздел «Объявления» и следуй подсказкам бота.\n\n🛂 Где уточнить правила по визе и миграционному учету?\nОткрой «Виза и документы»: там есть общие памятки и ссылки на официальные источники. Точные требования уточняй для своего статуса.\n\n⏰ Как поставить напоминание?\nОткрой «Напоминания» и укажи короткое название и дату. Бот напомнит за 7 и 1 день.\n\n🌐 Как переключить язык?\nНажми «Язык / Dil» и выбери русский или Türkmençe.\n\n🔒 Как безопасно пользоваться объявлениями?\nПроверяй условия напрямую, не отправляй незнакомым людям деньги и не публикуй паспортные данные, коды подтверждения или банковские реквизиты.": "❓ SORAG-JOGAPLAR\n\n🚀 Boty nähili ulanyp başlamaly?\nMenýudan gerekli bölümi saýla — bot indiki ädimleri görkezer.\n\n💼 Goşmaça işi nähili tapmaly ýa-da iş bildirişini nähili ýerleşdirmeli?\nBildirişleri görmek ýa-da öz bildirişiňi goşmak üçin «Iş we goşmaça iş» bölümine gir.\n\n🏠 Jaýy ýa-da ýoldaşy nähili tapmaly?\n«Jaý» ýa-da «Ýolagçylar» bölümini açyp, bildirişleri gör ýa-da täzesini goş.\n\n📢 Adaty bildirişi nähili ýerleşdirmeli?\n«Bildirişler» bölümine gir we botyň görkezmelerine eýer.\n\n🛂 Wiza we migrasiýa hasaby barada nireden bilmeli?\n«Wiza we resminamalar» bölüminde umumy maglumatlar we resmi çeşmelere baglanyşyklar bar. Takyk talaplary öz ýagdaýyň boýunça anykla.\n\n⏰ Ýatlatmany nähili goýmaly?\n«Ýatlatmalar» bölüminde gysga at we senäni giriz. Bot 7 we 1 gün öň ýatladar.\n\n    🌐 Dili nähili üýtgetmeli?\n«Dil» düwmesine basyp, rus ýa-da türkmen dilini saýla.\n\n🔒 Bildirişleri nähili howpsuz ulanmaly?\nŞertleri gönüden-göni barla, nätanyş adamlara pul iberme we pasport maglumatlaryny, tassyklama kodlaryny ýa-da bank maglumatlaryny çap etme.",
    "События и новые контакты появляются в каталоге только после проверки. Если заметил устаревшую информацию — сообщи нам.": "Çäreler we täze kontaktlar barlagdan soň katalogda görkezilýär. Könelişen maglumat gören bolsaň, bize habar ber.",
    "Выбери тему. Требования зависят от цели въезда, твоего статуса и документов — сверяй важные решения с официальными источниками.": "Mowzugy saýla. Talaplar giriş maksadyna, statusyňa we resminamalaryňa bagly — möhüm kararlary resmi çeşmelerden barla.",
    "Правила могут отличаться в зависимости от основания въезда и твоего текущего статуса. Не ориентируйся на сроки из чужих историй.\n\nПеред обращением проверь свои документы и уточни порядок продления в подразделении по вопросам миграции МВД. Если ты учишься — также обратись в международный отдел своего вуза; если работаешь — уточни у работодателя, какие документы оформляются именно в твоём случае.\n\nНе отправляй боту номер паспорта, фото документов или другие личные данные.": "Düzgünler ýurda gelmegiň maksadyna we häzirki statusyňa baglylykda tapawutlanyp biler. Başgalaryň tejribesindäki möhletlere daýanma.\n\nHabarlaşmazdan öň resminamalaryňy barla we möhleti uzaltmak tertibini МВД-niň migrasiýa bölümi bilen anykla. Okuwda bolsaň, ýokary okuw jaýyňyň halkara bölümine; işleýän bolsaň, iş berijiňe ýüz tut.\n\nBota pasport belgiňi, resminamalaryň suratyny ýa-da beýleki şahsy maglumatlary iberme.",
    "Порядок зависит от обстоятельств въезда и принимающей стороны. Уточни у хозяина жилья, общежития, работодателя или вуза, кто помогает с оформлением и как получить подтверждение подачи документов.\n\nЕсли меняешь адрес или статус, заранее проверь дальнейшие действия у принимающей стороны и в подразделении по вопросам миграции МВД. Не полагайся на универсальный срок из чата — он может не подходить к твоей ситуации.": "Tertip ýurda gelmegiň ýagdaýlaryna we kabul edýän tarapa bagly. Jaý eýesinden, umumy ýaşaýyş jaýyndan, iş berijiden ýa-da okuw jaýyndan resmileşdirmäge kimiň kömek edýändigini we resminamalaryň tabşyrylandygyny tassyklaýan resminamany nähili almalydygyny anykla.\n\nSalgyňy ýa-da statusyňy üýtgedýän bolsaň, indiki ädimleri öňünden kabul edýän tarap we МВД-niň migrasiýa bölümi bilen anykla. Çatdaky umumy möhlete daýanma — ol seniň ýagdaýyňa gabat gelmezligi mümkin.",
    "До начала работы уточни, разрешает ли твой текущий статус работать и какие документы нужны именно тебе. Проверь условия у работодателя и сверяй требования с официальной информацией МВД.\n\nНе передавай работодателю оригинал паспорта, коды подтверждения или деньги за обещание «гарантированно оформить» документы.": "Işe başlamazdan öň häzirki statusyň boýunça işlemäge rugsat berilýändigini we saňa haýsy resminamalaryň gerekdigini anykla. Şertleri iş beriji bilen barla we talaplary МВД-niň resmi maglumatlary bilen deňeşdir.\n\nIş berijä pasportyň asyl nusgasyny, tassyklama kodlaryny ýa-da resminamalary «kepillendirilen» resmileşdirmegi wada edendigi üçin pul berme.",
    "Проверяй требования на официальных сайтах. За разъяснением по своей ситуации обращайся в подразделение по вопросам миграции МВД, а также в международный отдел вуза или к работодателю, если это относится к тебе.": "Talaplary resmi saýtlardan barla. Öz ýagdaýyň barada düşündiriş üçin МВД-niň migrasiýa bölümine, şeýle hem degişli bolsa ýokary okuw jaýyňyň halkara bölümine ýa-da iş berijiňe ýüz tut.",
    "Напомню за 7 и за 1 день до выбранной тобой даты, в 09:00 по Перми. Это только напоминание по введённой дате — бот не проверяет миграционные сроки. Не указывай номера документов или другие личные данные.": "Saýlan senäňden 7 gün we 1 gün öň, Perm wagty bilen sagat 09:00-da ýatladaryn. Bu diňe seniň girizen senäň boýunça ýatlatma — bot migrasiýa möhletlerini barlamaýar. Resminama belgilerini ýa-da beýleki şahsy maglumatlary ýazma.",
    "Напиши описание вакансии или подработки.": "Boş iş ýa-da goşmaça iş barada maglumat ýaz.",
    "Для отмены отправь /cancel.": "Ýatyrmak üçin /cancel iber.",
    "Укажи дату в формате ДД.ММ.ГГГГ. Я напомню за 7 и 1 день до неё, в 09:00 по Перми.": "Senäni GG.AA.ÝÝÝÝ görnüşinde giriz. Perm wagty bilen sagat 09:00-da, 7 we 1 gün öň ýatladaryn.",
    "Не понял дату. Используй формат ДД.ММ.ГГГГ.": "Senä düşünmedim. GG.AA.ÝÝÝÝ görnüşini ulan.",
    "Не понял дату. Используй формат ДД.ММ.ГГГГ ЧЧ:ММ.": "Senä düşünmedim. GG.AA.ÝÝÝÝ SS:MM görnüşini ulan.",
    "Укажи будущую дату.": "Geljekki senäni giriz.",
    "Укажи будущую дату события.": "Çäräniň geljekki senesini giriz.",
    "У тебя пока нет напоминаний.": "Häzirlikçe ýatlatmalaryň ýok.",
    "Напоминание отменено.": "Ýatlatma ýatyryldy.",
    "Удалено.": "Pozuldy.",
    "Напоминание уже удалено.": "Ýatlatma eýýäm pozuldy.",
    "Укажи короткое название напоминания, без паспортных номеров и других личных данных.": "Ýatlatma üçin gysga at ýaz; pasport belgilerini ýa-da beýleki şahsy maglumatlary goşma.",
    "Можно хранить не больше 20 активных напоминаний.": "Işjeň ýatlatmalaryň sany 20-den köp bolup bilmez.",
    "Достигнут лимит в 20 активных напоминаний. Удали одно и попробуй снова.": "20 işjeň ýatlatma çägine ýetdiň. Birini pozup, täzeden synanyş.",
    "Название должно быть от 1 до 100 символов.": "At 1-den 100-e çenli harp bolmaly.",
    "✅ Напоминание сохранено на": "✅ Ýatlatma şu senä goýuldy:",
    "Напиши название события. Для отмены отправь /cancel.": "Çäräniň adyny ýaz. Ýatyrmak üçin /cancel iber.",
    "Теперь отправь дату и время по Перми в формате ДД.ММ.ГГГГ ЧЧ:ММ, затем с новой строки — адрес, описание и способ связи.": "Indi Perm wagty bilen senäni we wagty GG.AA.ÝÝÝÝ SS:MM görnüşinde ýaz, indiki setirde bolsa salgyny, düşündirişi we habarlaşmak usulyny görkez.",
    "Название должно быть от 1 до 100 символов.": "At 1-den 100-e çenli harp bolmaly.",
    "Добавь адрес или краткое описание события.": "Salgyny ýa-da çäräniň gysgaça beýanyny goş.",
    "Сократи описание до 2500 символов.": "Düşündirişi 2500 simwola çenli gysgalt.",
    "✅ Событие отправлено на проверку. Оно появится в афише после одобрения.": "✅ Çäre barlaga iberildi. Makullanylandan soň afişada peýda bolar.",
    "Отправь одним сообщением название места/организации, чем оно полезно и его адрес или ссылку. Не присылай чужие личные данные. Для отмены — /cancel.": "Bir habarda ýeriň/edaranyň adyny, peýdasyny we salgysyny ýa-da baglanyşygyny ýaz. Başga adamlaryň şahsy maglumatlaryny iberme. Ýatyrmak üçin /cancel iber.",
    "Сообщение должно быть от 5 до 2500 символов.": "Habar 5-den 2500-e çenli simwoldan ybarat bolmaly.",
    "Опиши проблему от 5 до 1500 символов.": "Meseläni 5-den 1500-e çenli simwolda düşündir.",
    "Напиши название контакта и что именно устарело. Не отправляй личные документы или данные. Для отмены — /cancel.": "Kontaktyň adyny we haýsy maglumatyň könelendigini ýaz. Şahsy resminamalary ýa-da maglumatlary iberme. Ýatyrmak üçin /cancel iber.",
    "Не удалось отправить объявление в канал.\nПопробуйте позже или напишите в личку боту.": "Bildiriş kanala iberilmedi.\nSoňrak synanyş ýa-da botuň şahsy hatyna ýaz.",
    "✅ Ваше объявление отправлено в канал!\n\nОно появится в @turkmen_student_perm": "✅ Bildirişiň kanala iberildi!\n\nOl @turkmen_student_perm kanalyna çykar.",
    "✅ Поездка добавлена!": "✅ Sapar goşuldy!",
    "✅ Объявление добавлено!": "✅ Bildiriş goşuldy!",
    "✅ Добавлено в ЧС!": "✅ Gara sana goşuldy!",
    "⚠️ Внимание,": "⚠️ Üns ber,",
    "чист. Жалоб нет.": "arassa. Şikaýat ýok.",
    "🚫 ЧС пока пуст.": "🚫 Gara sanaw häzirlikçe boş.",
    "💰 ОБМЕН ВАЛЮТ": "💰 PUL ÇALŞYGY",
    "🚗 ПОЕЗДКИ И ПОПУТЧИКИ": "🚗 SAPARLAR WE ÝOLDAŞLAR",
    "🏠 ЖИЛЬЁ": "🏠 JAÝ",
    "🚫 ЧЁРНЫЙ СПИСОК": "🚫 GARA SANAW",
    "🏢 ОРГАНИЗАЦИИ ПЕРМИ": "🏢 PERM ŞÄHERINIŇ EDARALARY",
    "📢 ДОСКА ОБЪЯВЛЕНИЙ": "📢 BILDIRIŞLER TAGTASY",
    "💼 РАБОТА И ПОДРАБОТКА": "💼 IŞ WE GOŞMAÇA IŞ",
    "💼 РАБОТА И ДОКУМЕНТЫ": "💼 IŞ WE RESMINAMALAR",
    "🛂 ВИЗА И ДОКУМЕНТЫ": "🛂 WIZA WE RESMINAMALAR",
    "🛂 ВИЗА И СРОК ПРЕБЫВАНИЯ": "🛂 WIZA WE BOLMAGYŇ MÖHLETI",
    "🪪 МИГРАЦИОННЫЙ УЧЕТ": "🪪 MIGRASIÝA HASABY",
    "🌆 ГОРОД И ВСТРЕЧИ": "🌆 ŞÄHER WE DUŞUŞYKLAR",
    "⏰ НАПОМИНАНИЯ": "⏰ ÝATLATMALAR",
    "📍 Адрес:": "📍 Salgy:",
    "📞 Телефон:": "📞 Telefon:",
    "📱 Telegram:": "📱 Telegram:",
    "🕒 Часы:": "🕒 Iş wagty:",
    "📋 Услуги:": "📋 Hyzmatlar:",
    "💰 Цена:": "💰 Bahasy:",
    "🌐 Сайт:": "🌐 Saýt:",
}

RU_TO_TK.update({
    "👇 Нажимай на кнопки внизу!": "👇 Aşakdaky düwmeleri bas!",
    "Что хочешь сделать?": "Näme etmek isleýärsiň?",
    "🚫 ЧЁРНЫЙ СПИСОК\n\nЧто хочешь сделать?": "🚫 GARA SANAW\n\nNäme etmek isleýärsiň?",
    "👤 Введи ник мошенника:\n\nНапример: @badman\n\nИли нажми ❌ Отмена": "👤 Aldawçynyň adyny giriz:\n\nMysal: @badman\n\nÝa-da ❌ Ýatyr düwmesine bas.",
    "📝 Введи причину:\n\nНапример: кинул на 5000 рублей, не отдал долг\n\nИли нажми ❌ Отмена": "📝 Sebäbini ýaz:\n\nMysal: 5000 rubl aldy, bergisini gaýtarmady.\n\nÝa-da ❌ Ýatyr düwmesine bas.",
    "❌ Напиши никнейм": "❌ Ulanyjy adyny ýaz.",
    "❌ Напиши причину": "❌ Sebäbini ýaz.",
    "❌ Напиши информацию о поездке": "❌ Sapar barada maglumat ýaz.",
    "❌ Напиши информацию о жильё": "❌ Jaý barada maglumat ýaz.",
    "🔍 Введи никнейм человека, которого хочешь проверить:\n\nНапример: @durov\n\nИли нажми ❌ Отмена": "🔍 Barlaýan adamyň ulanyjy adyny giriz:\n\nMysal: @durov\n\nÝa-da ❌ Ýatyr düwmesine bas.",
    "🚗 ПОЕЗДКИ И ПОПУТЧИКИ\n\nЧто хочешь сделать?": "🚗 SAPARLAR WE ÝOLDAŞLAR\n\nNäme etmek isleýärsiň?",
    "📝 Напиши информацию о поездке:\n\nНапример: завтра еду в Казань, есть 2 места\nИли: 28 февраля ищу попутчика в Москву\n\nИли нажми ❌ Отмена": "📝 Sapar barada maglumat ýaz:\n\nMysal: ertir Kazana gidýärin, 2 boş ýer bar.\nÝa-da: 28-nji fewralda Moskwa gitmek üçin ýoldaş gözleýärin.\n\nÝatyrmak üçin ❌ Ýatyr düwmesine bas.",
    "🏠 ЖИЛЬЁ\n\nЧто хочешь сделать?": "🏠 JAÝ\n\nNäme etmek isleýärsiň?",
    "📝 Напиши информацию о жильё:\n\nНапример: ищу комнату в Перми до 15000 рублей\nИли: сдаю квартиру в Казани 20000 рублей, 2 комнаты\n\nИли нажми ❌ Отмена": "📝 Jaý barada maglumat ýaz:\n\nMysal: Permde 15000 rubla çenli otag gözleýärin.\nÝa-da: Kazanda 2 otagly kwartirany 20000 rubla kärendesine berýärin.\n\nÝatyrmak üçin ❌ Ýatyr düwmesine bas.",
    "💰 ОБМЕН ВАЛЮТ\n\nЧто хочешь сделать?\n• 📋 Белый список - проверенные обменники\n• 🚫 Чёрный список - мошенники\n• ➕ Добавить обменник - если знаешь надёжный\n• ⭐ Оценить обменник - поделись опытом": "💰 PUL ÇALŞYGY\n\nNäme etmek isleýärsiň?\n• 📋 Ak sanaw — barlanan pul çalşyjylar\n• 🚫 Gara sanaw — aldawçylar\n• ➕ Ygtybarly pul çalşyjyny goş\n• ⭐ Tejribäň bilen paýlaş we baha ber",
    "📋 Белый список пока пуст.\n\nНажми '➕ Добавить обменник' чтобы добавить первый!": "📋 Ak sanaw häzirlikçe boş.\n\nIlkinji pul çalşyjyny goşmak üçin «➕ Pul çalşyjyny goşmak» düwmesine bas!",
    "🏢 ОРГАНИЗАЦИИ ПЕРМИ\n\nВыбери категорию:": "🏢 PERM ŞÄHERINIŇ EDARALARY\n\nBölümi saýla:",
    "📢 ДОСКА ОБЪЯВЛЕНИЙ\n\nЧто хочешь сделать?\n• 📋 Посмотреть все объявления\n• ➕ Подать своё объявление\n• 📊 Мои объявления": "📢 BILDIRIŞLER TAGTASY\n\nNäme etmek isleýärsiň?\n• 📋 Ähli bildirişleri görmek\n• ➕ Öz bildirişiňi ýerleşdirmek\n• 📊 Bildirişlerim",
    "📢 НОВОЕ ОБЪЯВЛЕНИЕ\n\nНапиши текст объявления в одном сообщении.\n\nНапример:\nПродаю iPhone 12, состояние идеальное, 40000 руб\n\nИли отправь /cancel": "📢 TÄZE BILDIRIŞ\n\nBildirişi bir habarda ýaz.\n\nMysal:\niPhone 12 satýaryn, ýagdaýy gowy, 40000 rubl.\n\nÝa-da /cancel iber.",
    "📢 Выбери тип объявления:": "📢 Bildirişiň görnüşini saýla:",
    "📢 Пока нет объявлений.\n\nНажми '➕ Подать объявление' чтобы быть первым!": "📢 Häzirlikçe bildiriş ýok.\n\nIlkinji bolmak üçin «➕ Bildiriş ýerleşdirmek» düwmesine bas!",
    "📢 У тебя пока нет объявлений.": "📢 Häzirlikçe bildirişleriň ýok.",
    "💼 РАБОТА И ПОДРАБОТКА\n\nИщи предложения от сообщества или опубликуй вакансию/услугу.\nНе отправляй предоплату и личные документы незнакомым работодателям.": "💼 IŞ WE GOŞMAÇA IŞ\n\nJemgyýetdäki teklipleri gözle ýa-da iş/hyzmat bildirişini ýerleşdir.\nNätanyş iş berijilere öňünden pul ýa-da şahsy resminamalary iberme.",
    "📝 Напиши объявление: какая работа нужна/предлагается, город, график и оплату.\nЕсли у тебя есть Telegram username, он добавится автоматически.\n\nДля отмены нажми «❌ Отмена».": "📝 Haýsy işiň gerekdigini ýa-da teklip edilýändigini, şäheri, iş tertibini we hakyny ýaz.\nTelegram ulanyjy adyň bar bolsa, ol awtomatik goşular.\n\nÝatyrmak üçin «❌ Ýatyr» düwmesine bas.",
    "🛂 ВИЗА И ДОКУМЕНТЫ\n\nВыбери тему. Требования зависят от цели въезда, твоего статуса и документов — сверяй важные решения с официальными источниками.": "🛂 WIZA WE RESMINAMALAR\n\nMowzugy saýla. Talaplar ýurda gelmegiň maksadyna, statusyňa we resminamalaryňa bagly — möhüm kararlary resmi çeşmelerden barla.",
    "🌐 Официальные источники\n\nПроверяй требования на официальных сайтах. За разъяснением по своей ситуации обращайся в подразделение по вопросам миграции МВД, а также в международный отдел вуза или к работодателю, если это относится к тебе.": "🌐 Resmi çeşmeler\n\nTalaplary resmi saýtlardan barla. Öz ýagdaýyň barada düşündiriş üçin МВД-niň migrasiýa bölümine, şeýle hem degişli bolsa ýokary okuw jaýyňyň halkara bölümine ýa-da iş berijiňe ýüz tut.",
    "📌 **ДОСТУПНЫЕ КОМАНДЫ:**\n\n🚫 **ЧС:**\n  /chs добавить @ник причина\n  /chs список\n  /check @ник\n\n🚗 **Поездки:**\n  /trip добавить текст\n  /trips\n\n🏠 **Жильё:**\n  /house добавить текст\n  /housing\n\n🏢 **Организации:**\n  /org\n\n📢 **Новости:**\n  /news": "📌 **ELÝETERLI BUÝRUKLAR:**\n\n🚫 **Gara sanaw:**\n  /chs goş @ulanyjy sebäp\n  /chs sanaw\n  /check @ulanyjy\n\n🚗 **Saparlar:**\n  /trip goş maglumat\n  /trips\n\n🏠 **Jaý:**\n  /house goş maglumat\n  /housing\n\n🏢 **Edaralar:**\n  /org\n\n📢 **Täzelikler:**\n  /news",
    "📌 КАК ПОЛЬЗОВАТЬСЯ БОТОМ:\n\n🚫 ЧЁРНЫЙ СПИСОК\n• Нажми кнопку 🚫 ЧС\n• Выбери ➕ Добавить в ЧС\n• Введи ник и причину\n\n✅ ПРОВЕРКА\n• Нажми кнопку ✅ Проверить\n• Введи никнейм человека\n• Бот покажет, есть ли на него жалобы\n\n🚗 ПОЕЗДКИ\n• Нажми кнопку 🚗 Поездки\n• Выбери ➕ Добавить поездку\n• Напиши куда и когда едешь\n\n🏠 ЖИЛЬЁ\n• Нажми кнопку 🏠 Жильё\n• Выбери ➕ Добавить жильё\n• Напиши что ищешь или сдаёшь\n\n💰 ОБМЕН ВАЛЮТ\n• Нажми кнопку 💰 Обмен валют\n• Смотри белый и чёрный списки\n\n📢 ОБЪЯВЛЕНИЯ\n• Нажми кнопку 📢 Объявления\n• Смотри все объявления\n• Добавляй свои\n\n🏢 ОРГАНИЗАЦИИ\n• Нажми кнопку 🏢 Организации\n• МФЦ, страховка, медкнижка, фитнес\n\n📢 КАНАЛ\n• Нажми кнопку 📢 Канал\n• Перейди в канал и подпишись\n\n❓ Если что-то непонятно - просто нажимай на кнопки!\nБот сам подскажет что делать 👌": "📌 BOTY NÄHILI ULANMALY:\n\n🚫 GARA SANAW\n• 🚫 Gara sanaw düwmesine bas\n• ➕ Goşmak düwmesini saýla\n• Ulanyjy adyny we sebäbini ýaz\n\n✅ BARLAG\n• ✅ Barla düwmesine bas\n• Adamyň ulanyjy adyny giriz\n• Bot onuň barada şikaýatlaryň bardygyny görkezer\n\n🚗 SAPARLAR\n• 🚗 Ýolagçylar düwmesine bas\n• Sapar goşmak düwmesini saýla\n• Nirä we haçan gidýäniňi ýaz\n\n🏠 JAÝ\n• 🏠 Jaý düwmesine bas\n• Jaý barada bildiriş goş\n• Gözleýän ýa-da kärendesine berýän jaýyňy ýaz\n\n💰 PUL ÇALŞYGY\n• 💰 Pul çalşygy düwmesine bas\n• Ak we gara sanawlary gör\n\n📢 BILDIRIŞLER\n• 📢 Bildirişler düwmesine bas\n• Ähli bildirişleri gör ýa-da özüňkini goş\n\n🏢 EDARALAR\n• 🏢 Edaralar düwmesine bas\n• Kömek merkezleri, ätiýaçlandyryş, saglyk kitaby, sport zaly\n\n📢 KANAL\n• 📢 Kanal düwmesine bas\n• Kanala girip ýazyl\n\n❓ Düşnüksiz bolsa, düwmeleri basyp gör!\nBot saňa kömek eder 👌",
    "Нажми на кнопку, и я отвечу в личке 👇": "Düwmä bas, men şahsy hatda jogap bererin 👇",
    "👋 Проверка отменена": "👋 Barlag ýatyryldy.",
    "👋 Главное меню": "👋 Esasy menýu",
    "✅ Отправил в личку!": "✅ Şahsy hata iberdim!",
    "❌ Отменено": "❌ Ýatyryldy.",
    "❌ Не удалось отправить объявление в канал.\nПопробуйте позже или напишите в личку боту.": "❌ Bildiriş kanala iberilmedi.\nSoňrak synanyş ýa-da botuň şahsy hatyna ýaz.",
    "❌ Напиши так:\n/жильё текст\n\nПример: /жильё ищу комнату в Перми до 15000": "❌ Şeýle ýaz:\n/жильё tekst\n\nMysal: /жильё Permde 15000-e çenli otag gözleýärin",
    "❌ Напиши так:\n/поездка текст\n\nПример: /поездка завтра в Казань": "❌ Şeýle ýaz:\n/поездка tekst\n\nMysal: /поездка ertir Kazana",
    "❌ Напиши: /check @ник\n\nПример: /check @durov": "❌ Şeýle ýaz: /check @ulanyjy\n\nMysal: /check @durov",
    "❌ Как использовать:\n\n/чс добавить @ник причина - добавить в ЧС\n/чс список - посмотреть ЧС\n\nПример: /чс добавить @badman кинул на 5000 рублей": "❌ Ulanylyşy:\n\n/чс добавить @ulanyjy sebäp - gara sanawa goşmak\n/чс список - gara sanawy görmek\n\nMysal: /чс добавить @ulanyjy sebäbi ýaz",
    "❌ Напиши: /чс добавить @ник причина": "❌ Şeýle ýaz: /чс добавить @ulanyjy sebäp",
    "❌ Используй: /чс добавить или /чс список": "❌ Şu buýruklaryň birini ulan: /чс добавить ýa-da /чс список.",
    "❌ Укажи @ник": "❌ @ulanyjy adyny görkez.",
    "Организация не найдена": "Edara tapylmady.",
    "Очередь модерации пуста.": "Barlag nobaty boş.",
    "Недостаточно прав.": "Rugsat ýok.",
    "Неизвестное действие.": "Näbelli hereket.",
    "Запись уже обработана или не найдена.": "Ýazgy eýýäm işlenildi ýa-da tapylmady.",
    "Сообщение уже просмотрено или не найдено.": "Habar eýýäm görüldi ýa-da tapylmady.",
    "Отмечено.": "Bellik edildi.",
    "Одобрено.": "Makullandy.",
    "Отклонено.": "Ret edildi.",
    "✅ Событие отправлено на проверку. Оно появится в афише после одобрения.": "✅ Çäre barlaga iberildi. Makullanylandan soň afişada peýda bolar.",
    "🌆 ГОРОД И ВСТРЕЧИ\n\nСобытия и новые контакты появляются в каталоге только после проверки. Если заметил устаревшую информацию — сообщи нам.": "🌆 ŞÄHER WE DUŞUŞYKLAR\n\nÇäreler we täze kontaktlar barlagdan soň katalogda görkezilýär. Könelişen maglumat gören bolsaň, bize habar ber.",
    "Выбери язык / Dil saýла:": "Dil saýla:",
    "Dili saýla / Выбери язык:": "Dil saýla:",
    "Твой Telegram ID:": "Telegram ID-iň:",
    "🔎 Проверено:": "🔎 Barlanan senesi:",
    "📝 Причина:": "📝 Sebäp:",
    "Это предупреждение": "Bu duýduryş.",
    "Напиши короткое название напоминания, без паспортных номеров и других личных данных. Для отмены отправь /cancel.": "Ýatlatma üçin gysga at ýaz; pasport belgilerini ýa-da beýleki şahsy maglumatlary goşma. Ýatyrmak üçin /cancel iber.",
    "Напиши публичный контакт, который можно показать в объявлении (например, номер телефона или @username).": "Bildirişde görkezmäge boljak açyk kontakty ýaz (mysal üçin telefon belgisi ýa-da @username).",
    "Теперь отправь дату и время по Перми в формате ДД.ММ.ГГГГ ЧЧ:ММ, затем с новой строки — адрес, описание и контакт для связи.": "Indi Perm wagty bilen senäni we wagty GG.AA.ÝÝÝÝ SS:MM görnüşinde ýaz, indiki setirde bolsa salgyny, düşündirişi we habarlaşmak üçin kontakty görkez.",
    "У тебя не указан Telegram username. Напиши контакт, который можно публично показать в объявлении (например, номер телефона или @username).": "Telegram ulanyjy adyň görkezilmedik. Bildirişde açyk görkezmäge boljak kontakty ýaz (mysal üçin telefon belgisi ýa-da @username).",
    "Напиши публичный контакт или нажми «❌ Отмена».": "Açyk kontakty ýaz ýa-da «❌ Ýatyr» düwmesine bas.",
    "Сократи объявление до 3000 символов, пожалуйста.": "Bildirişi 3000 simwola çenli gysgalt.",
    "Публикация отменена.": "Ýerleşdirmek ýatyryldy.",
    "Предложение отменено.": "Teklip ýatyryldy.",
    "Сообщение отменено.": "Habar ýatyryldy.",
    "Новая публикация ждёт проверки": "Täze ýazgy barlaga garaşýar.",
    "Новое событие": "Täze çäre",
    "Новое предложение контакта": "Täze kontakt teklibi",
    "Жалоба на контакт #": "Kontakt barada şikaýat #",
    "На проверку:": "Barlaga iberildi:",
    "новость вуза #": "ýokary okuw jaýynyň täzeligi #",
    "Источник:": "Çeşme:",
    "Контакт:": "Kontakt:",
    "📞 Контакт:": "📞 Kontakt:",
    "Меню напоминаний:": "Ýatlatmalar menýusy:",
    "Некорректный номер напоминания.": "Ýatlatmanyň belgisi nädogry.",
    "Ошибка": "Ýalňyşlyk",
    "❌ Ошибка": "❌ Ýalňyşlyk",
    "❌ Не удалось отправить объявление в канал.\nПопробуйте позже или напишите в личку боту.": "❌ Bildiriş kanala iberilmedi.\nSoňrak synanyş ýa-da botuň şahsy hatyna ýaz.",
    "👋 Хочешь разместить рекламу?\n\nУ нас есть специальная доска объявлений!\nНажми на кнопку и добавь своё объявление 👇": "👋 Bildiriş ýerleşdirmek isleýärsiňmi?\n\nBizde ýörite bildirişler tagtasy bar!\nDüwmä basyp, bildirişiňi goş 👇",
    "📢 НАШ КАНАЛ": "📢 BIZIŇ KANALYMYZ",
    "🔹 Новости вузов\n🔹 Изменения в законах\n🔹 Проверенные контакты\n🔹 Скидки для студентов\n🔹 Рекламные объявления\n\n👇 Подписывайся, чтобы ничего не пропустить!": "🔹 Ýokary okuw jaýlarynyň täzelikleri\n🔹 Kanunlardaky üýtgeşmeler\n🔹 Barlanan kontaktlar\n🔹 Talyplar üçin arzanladyşlar\n🔹 Mahabat bildirişleri\n\n👇 Hiç zady sypdyrmazlyk üçin ýazyl!",
    "🔹 Новости вузов\n🔹 Изменения в законах\n🔹 Проверенные контакты\n🔹 Скидки для студентов\n🔹 Рекламные объявления\n\nПодписывайся! 👇": "🔹 Ýokary okuw jaýlarynyň täzelikleri\n🔹 Kanunlardaky üýtgeşmeler\n🔹 Barlanan kontaktlar\n🔹 Talyplar üçin arzanladyşlar\n🔹 Mahabat bildirişleri\n\nÝazyl! 👇",
    "🚫 Чёрный список обменников пока пуст.": "🚫 Pul çalşyjylaryň gara sanawy häzirlikçe boş.",
    "жалоб!\n📋 Причины:": "şikaýat bar!\n📋 Sebäpler:",
    "⚠️ На @": "⚠️ @",
    "✅ @": "✅ @",
    "💰 ОБМЕН ВАЛЮТ\n\nЧто хочешь сделать?": "💰 PUL ÇALŞYGY\n\nNäme etmek isleýärsiň?",
    "💼 Товар/Услуга": "💼 Haryt/Hyzmat",
    "🔍 Ищу/Предлагаю": "🔍 Gözleýärin/Teklif edýärin",
    "🎉 Событие": "🎉 Çäre",
    "📋 Все объявления": "📋 Ähli bildirişler",
    "➕ Подать объявление": "➕ Bildiriş ýerleşdirmek",
    "📊 Мои объявления": "📊 Bildirişlerim",
    "➕ Ещё объявление": "➕ Ýene bildiriş goşmak",
    "➕ Новое объявление": "➕ Täze bildiriş",
    "📢 Перейти в канал": "📢 Kanala geçmek",
    "📣 Поделиться ботом": "📣 Boty paýlaşmak",
    "⚠️ Контакт устарел?": "⚠️ Kontakt köneldimi?",
    "✅ Одобрить": "✅ Makullamak",
    "✅ Отметить просмотренным": "✅ Görüldi diýip bellemek",
    "❌ Отклонить": "❌ Ret etmek",
    "👤 Связаться с автором": "👤 Awtor bilen habarlaşmak",
    "💰 Обмен": "💰 Pul çalşygy",
    "💰 Перейти к обмену": "💰 Pul çalşygyna geçmek",
    "📢 Подать объявление": "📢 Bildiriş ýerleşdirmek",
    "📢 Подписаться": "📢 Ýazylmak",
    "🗑 Удалить": "🗑 Pozmak",
    "🏛 МФЦ Перми": "🏛 Perm şäheriniň köpugurly merkezi",
    "📄 Страхование": "📄 Ätiýaçlandyryş",
    "📋 Медкнижка": "📋 Saglyk kitaby",
    "💪 Фитнес для студентов ПНИПУ": "💪 PНИПУ talyplary üçin fitnes",
    "МВД России": "Russiýanyň Içeri işler ministrligi",
    "Госуслуги для иностранных граждан": "Daşary ýurt raýatlary üçin döwlet hyzmatlary",
    "🌐 Язык / Dil": "🌐 Dil",
    "Язык не поддерживается.": "Bu dil goldanylmaýar.",
    "✅ Язык изменён на русский. Для смены языка нажми «🌐 Язык / Dil» или отправь /language.": "✅ Dil rusça üýtgedildi. Dili üýtgetmek üçin «🌐 Dil / Язык» düwmesine bas ýa-da /language iber.",
    "✅ Язык изменён на русский. Для смены языка нажми «🌐 Dil» или отправь /language.": "✅ Dil rusça üýtgedildi. Üýtgetmek üçin «🌐 Dil» düwmesine bas ýa-da /language iber.",
    "✅ Türkmen dili saýlandy. Dili çalyşmak üçin «🌐 Dil» düwmesine bas ýa-da /language buýrugyny iber.": "✅ Türkmen dili saýlandy. Dili üýtgetmek üçin «🌐 Dil» düwmesine bas ýa-da /language buýrugyny iber.",
    "• 🚫 ЧС": "• 🚫 Gara sanaw",
    "• ✅ Проверить": "• ✅ Barla",
    "• 🚗 Поездки": "• 🚗 Saparlar",
    "• 🏠 Жильё": "• 🏠 Jaý",
    "• 💰 Обмен валют": "• 💰 Pul çalşygy",
    "• 📢 Объявления": "• 📢 Bildirişler",
    "• 🏢 Организации": "• 🏢 Edaralar",
    "• 📢 Новости и канал": "• 📢 Täzelikler we kanal",
    "• 💼 Работа и подработка": "• 💼 Iş we goşmaça iş",
    "• 🛂 Виза и документы": "• 🛂 Wiza we resminamalar",
    "• 🌆 Город и встречи": "• 🌆 Şäher we duşuşyklar",
    "• ⏰ Напоминания": "• ⏰ Ýatlatmalar",
    "👇 Нажимай на кнопки внизу!": "👇 Aşakdaky düwmeleri bas!",
})

BUTTON_TRANSLATIONS = {
    ru: tk for ru, tk in RU_TO_TK.items()
    if ru.startswith(("🚫", "✅", "🚗", "🏠", "💰", "📢", "🏢", "🌆", "⏰", "🎓", "📰", "📣", "🛂", "💼", "🌐", "❓", "ℹ️", "🔙", "❌", "📋", "➕", "🪪", "📅", "📇", "⚠️", "⭐", "🇷🇺", "🇹🇲", "🔗"))
    or ru in {"МВД России", "Госуслуги для иностранных граждан"}
}
TK_BUTTON_TO_RU = {tk: ru for ru, tk in BUTTON_TRANSLATIONS.items()}
CALLBACK_LANGUAGES: dict[str, str] = {}


def translate_text(text: str, language: str) -> str:
    if language != "tk":
        return text
    for source in sorted(RU_TO_TK, key=len, reverse=True):
        text = text.replace(source, RU_TO_TK[source])
    return text


def normalize_button(text: str, language: str) -> str:
    if language == "tk":
        if text == "🌐 Dil":
            return "🌐 Язык / Dil"
        return TK_BUTTON_TO_RU.get(text, text)
    return text


def translate_markup(markup, language: str):
    if language != "tk":
        return markup
    if isinstance(markup, ReplyKeyboardMarkup):
        return markup.model_copy(update={
            "keyboard": [
                [
                    button.model_copy(update={
                        "text": translate_text(button.text, language),
                    })
                    for button in row
                ]
                for row in markup.keyboard
            ]
        })
    if isinstance(markup, InlineKeyboardMarkup):
        return markup.model_copy(update={
            "inline_keyboard": [
                [
                    button.model_copy(update={
                        "text": translate_text(button.text, language),
                    })
                    for button in row
                ]
                for row in markup.inline_keyboard
            ]
        })
    return markup


async def localize_outgoing(make_request, bot, method):
    callback_query_id = getattr(method, "callback_query_id", None)
    if callback_query_id is not None:
        language = CALLBACK_LANGUAGES.pop(callback_query_id, "ru")
        text = getattr(method, "text", None)
        if language == "tk" and isinstance(text, str):
            method.text = translate_text(text, language)
        return await make_request(bot, method)

    chat_id = getattr(method, "chat_id", None)
    if not isinstance(chat_id, int):
        return await make_request(bot, method)
    language = db.get_user_language(chat_id)
    if language == "tk":
        text = getattr(method, "text", None)
        if isinstance(text, str):
            method.text = translate_text(text, language)
        caption = getattr(method, "caption", None)
        if isinstance(caption, str):
            method.caption = translate_text(caption, language)
        markup = getattr(method, "reply_markup", None)
        if markup is not None:
            method.reply_markup = translate_markup(markup, language)
    return await make_request(bot, method)


async def normalize_incoming(handler, event, data):
    user = getattr(event, "from_user", None)
    text = getattr(event, "text", None)
    if user is not None and isinstance(text, str):
        event.text = normalize_button(text, db.get_user_language(user.id))
    return await handler(event, data)


async def remember_callback_language(handler, event, data):
    user = getattr(event, "from_user", None)
    callback_id = getattr(event, "id", None)
    if user is not None and callback_id is not None:
        if len(CALLBACK_LANGUAGES) > 2000:
            CALLBACK_LANGUAGES.pop(next(iter(CALLBACK_LANGUAGES)))
        CALLBACK_LANGUAGES[callback_id] = db.get_user_language(user.id)
    return await handler(event, data)
