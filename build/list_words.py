# -*- coding: utf-8 -*-
"""The words the two lists of the main page understand beside the names the register prints (2 Jan 2027, build/lists.py).

Only for search, except CITY: nothing here states a fact about a machine or a company.
  CITY    a city as Russian and Hebrew write it; the lists and the cards print it in the page's language
  SAID    how an organisation's name is said or typed in Russian and in Hebrew, its usual abbreviations
  TYPED   the same for the words of the machines' names («виллоу» is Willow)
  OF      the adjectives and the other names of a country
  REGION  the part of the world a country is looked for under
  FAM     the other names of a hardware family
  SKIP    words of a question that name no row («машины из Германии» asks for Germany)
"""
CITY = {
    'Albuquerque': ('Альбукерке', 'אלבקרקי'), 'Ann Arbor': ('Анн-Арбор', 'אן ארבור'), 'Barcelona': ('Барселона', 'ברצלונה'), 'Beijing': ('Пекин', 'בייג׳ינג'),
    'Bengaluru': ('Бенгалуру', 'בנגלורו'), 'Berkeley': ('Беркли', 'ברקלי'), 'Boston': ('Бостон', 'בוסטון'), 'Boulder': ('Боулдер', 'בולדר'), 'Braunschweig': ('Брауншвейг', 'בראונשווייג'),
    'Broomfield': ('Брумфилд', 'ברומפילד'), 'Burnaby': ('Бернаби', 'ברנבי'), 'Vancouver': ('Ванкувер', 'ונקובר'), 'Cambridge': ('Кембридж', 'קיימברידג׳'), 'Castelldefels': ('Кастельдефельс', 'קסטלדפלס'),
    'College Park': ('Колледж-Парк', 'קולג׳ פארק'), 'Daejeon': ('Тэджон', 'דג׳ון'), 'Delft': ('Делфт', 'דלפט'), 'Dresden': ('Дрезден', 'דרזדן'), 'Dublin': ('Дублин', 'דבלין'), 'Durham': ('Дарем', 'דורהאם'),
    'Elmsford': ('Элмсфорд', 'אלמספורד'), 'Enschede': ('Энсхеде', 'אנסחדה'), 'Espoo': ('Эспоо', 'אספו'), 'Freiburg': ('Фрайбург', 'פרייבורג'), 'Garching': ('Гархинг', 'גרכינג'), 'Gothenburg': ('Гётеборг', 'גטבורג'),
    'Grenoble': ('Гренобль', 'גרנובל'), 'Hangzhou': ('Ханчжоу', 'האנגג׳ואו'), 'Haywards Heath': ('Хейвордс-Хит', 'הייוורדס הית׳'), 'Hefei': ('Хэфэй', 'חפיי'), 'Innsbruck': ('Инсбрук', 'אינסברוק'), 'Leipzig': ('Лейпциг', 'לייפציג'),
    'London': ('Лондон', 'לונדון'), 'Louisville': ('Луисвилл', 'לואיסוויל'), 'Malibu': ('Малибу', 'מאליבו'), 'Massy': ('Масси', 'מאסי'), 'Montreal': ('Монреаль', 'מונטריאול'), 'Moscow': ('Москва', 'מוסקבה'), 'Mountain View': ('Маунтин-Вью', 'מאונטיין ויו'),
    'Mumbai': ('Мумбаи', 'מומבאי'), 'Ness Ziona': ('Нес-Циона', 'נס ציונה'), 'Ostrava': ('Острава', 'אוסטרבה'), 'Oxford': ('Оксфорд', 'אוקספורד'), 'Palaiseau': ('Палезо', 'פלזו'), 'Palo Alto': ('Пало-Алто', 'פאלו אלטו'), 'Paris': ('Париж', 'פריז'),
    'Pasadena': ('Пасадина', 'פסדינה'), 'Poznań': ('Познань', 'פוזנן'), 'Princeton': ('Принстон', 'פרינסטון'), 'Ramat Gan': ('Рамат-Ган', 'רמת גן'), 'Reading': ('Рединг', 'רדינג'), 'Redmond': ('Редмонд', 'רדמונד'),
    'Rome': ('Рим', 'רומא'), 'San Sebastián': ('Сан-Себастьян', 'סן סבסטיאן'), 'Santa Clara': ('Санта-Клара', 'סנטה קלרה'), 'Seattle': ('Сиэтл', 'סיאטל'), 'Shanghai': ('Шанхай', 'שנגחאי'), 'Shenzhen': ('Шэньчжэнь', 'שנג׳ן'),
    'Sherbrooke': ('Шербрук', 'שרברוק'), 'Siegen': ('Зиген', 'זיגן'), 'Stuttgart': ('Штутгарт', 'שטוטגרט'), 'Sydney': ('Сидней', 'סידני'), 'Taipei': ('Тайбэй', 'טאיפיי'), 'Tel Aviv': ('Тель-Авив', 'תל אביב'),
    'Tokyo': ('Токио', 'טוקיו'), 'Toronto': ('Торонто', 'טורונטו'), 'Wako': ('Вако', 'ואקו'), 'Wuhan': ('Ухань', 'ווהאן'), 'Yorktown Heights': ('Йорктаун-Хайтс', 'יורקטאון הייטס'), 'Zurich': ('Цюрих', 'ציריך')}
SAID = {
    'academia-sinica': 'академия синика тайвань אקדמיה סיניקה', 'alice-bob': 'алис боб элис אליס בוב', 'alpine-quantum-technologies': 'aqt альпин квантум אלפיין קוונטום',
    'amazon-web-services': 'aws amazon braket амазон авс אמזון', 'anyon-systems': 'эньон энион аньон אניון', 'arque-systems': 'арке арк ארקה', 'atom-computing': 'атом компьютинг אטום קומפיוטינג',
    'barcelona-supercomputing-center': 'bsc барселонский суперкомпьютерный центр מרכז מחשוב העל ברצלונה', 'beijing-academy-of-quantum-information-sciences': 'baqis пекинская академия האקדמיה של בייג׳ינג',
    'california-institute-of-technology': 'caltech калтех калифорнийский технологический институт קלטק', 'chalmers-university-of-technology': 'чалмерс технологический университет צ׳למרס',
    'd-wave-quantum': 'dwave дивейв двейв ди-вейв די-וייב דיוייב', 'diraq': 'дирак דיראק', 'donostia-international-physics-center': 'dipc доностия דונוסטיה', 'duke-university': 'университет дьюка дюк אוניברסיטת דיוק',
    'eleqtron': 'электрон אלקטרון', 'equal1': 'equal one икуал иквал איקוול', 'eth-zurich': 'eth эт цюрих швейцарская высшая техническая школа המכון הטכנולוגי של ציריך', 'etri': 'этри אטרי',
    'fraunhofer-gesellschaft-iaf-iao-ipms': 'фраунгофер פראונהופר', 'fujitsu': 'фуджицу фудзицу פוג׳יטסו', 'google-quantum-ai': 'гугл גוגל', 'groove-quantum': 'грув גרוב', 'harvard-university': 'гарвард гарвардский университет הרווארד',
    'hitachi': 'хитачи היטאצ׳י', 'hrl-laboratories-ibm': 'hughes эйчарэл хьюз', 'ibm': 'айбиэм ибм айбием איי-בי-אם יבמ', 'icfo-institut-de-ciencies-fotoniques': 'институт фотонных наук המכון למדעי הפוטוניקה',
    'infleqtion': 'coldquanta инфлекшн инфлексион колдкванта אינפלקשן', 'intel': 'интел אינטל', 'ionq': 'ион кью ионкью айонкью איון קיו', 'iqm': 'айкьюэм איי-קיו-אם', 'israeli-quantum-computing-center': 'iqcc израильский квантовый центр המרכז הישראלי למחשוב קוונטי',
    'it4innovations-national-supercomputing-center-vsb-tu-ostrava': 'острава чешский суперкомпьютерный центр', 'kriss': 'крисс корейский институт стандартов קריס', 'lawrence-berkeley-national-laboratory': 'lbnl lbl лаборатория лоуренса беркли מעבדת לורנס ברקלי',
    'massachusetts-institute-of-technology': 'mit мит массачусетский технологический институт מכון טכנולוגי מסצ׳וסטס', 'microsoft': 'майкрософт микрософт מיקרוסופט', 'moscow-state-university': 'msu мгу московский государственный университет אוניברסיטת מוסקבה',
    'nec-corporation': 'нек нэк', 'nord-quantique': 'норд квантик נורד קוונטיק', 'optqc': 'оптикьюси אופטקיוסי', 'orca-computing': 'орка אורקה', 'origin-quantum': 'ориджин benyuan бэньюань אוריג׳ין', 'oxford-quantum-circuits-oqc': 'oqc оксфорд квантум סירקיטס אוקספורד',
    'pasqal': 'паскаль паскал פסקל', 'peking-university': 'pku пекинский университет אוניברסיטת פקין', 'photonic-inc': 'фотоник фотоникс פוטוניק', 'planqc': 'планк планкьюси פלאנק', 'poznan-supercomputing-and-networking-center-pcss': 'pcss psnc познанский суперкомпьютерный центр פוזנן',
    'princeton-university': 'принстонский университет принстон אוניברסיטת פרינסטון', 'psiquantum': 'псиквантум псайквантум сайквантум פסיי קוונטום סייקוונטום', 'qilimanjaro-quantum-tech': 'килиманджаро קילימנג׳רו', 'qolab': 'колаб кьюлаб קיולאב', 'qpiai': 'кьюпиай кьюпиэйай קיופיאיי',
    'quandela': 'кандела кванделла квандела קוונדלה', 'quantinuum': 'квантинуум honeywell хоневелл קוונטינואום', 'quantum-art': 'квантум арт קוונטום ארט', 'quantum-brilliance': 'квантум бриллианс קוונטום ברייליאנס', 'quantum-motion': 'квантум моушн קוונטום מושן',
    'quantum-science-center-of-guangdong-hong-kong-macao-greater-bay-area': 'гуандун гонконг макао גואנגדונג הונג קונג', 'quantum-x-labs': 'квантум икс лабс קוונטום אקס לאבס', 'quantumctek': 'квантумситек цтек 国盾 קוונטום סיטק', 'quantware': 'квантвер квантвэр קוונטוור',
    'qudoor': 'кудор кьюдор 启科 קיודור', 'qudora-technologies': 'кудора קודורה', 'quera-computing': 'куэра квера куера קוורה', 'quix-quantum': 'квикс קוויקס', 'quobly': 'квобли קוובלי', 'qutech': 'кутек кьютек קיוטק',
    'rigetti-computing': 'ригетти риджетти ריגטי', 'riken-center-for-quantum-computing': 'рикен ריקן', 'russian-quantum-center': 'rqc ркц российский квантовый центр המרכז הקוונטי הרוסי', 'sandia-national-laboratories': 'сандия национальные лаборатории סנדיה',
    'sapienza-university-of-rome': 'сапиенца римский университет ספיינזה', 'saxonq': 'саксонкью саксон סקסון', 'seeqc': 'сикьюси сиик סיקיוסי', 'silicon-quantum-computing': 'sqc силикон квантум סיליקון קוונטום', 'southern-university-of-science-and-technology': 'sustech южный университет науки и технологий',
    'spinq-technology': 'спинкью спинк ספינקיו', 'tata-institute-of-fundamental-research': 'tifr институт тата טאטא', 'toshiba': 'тошиба тосиба טושיבה', 'tsinghua-university': 'цинхуа университет צינגהואה', 'turingq': 'тьюрингкью тьюринг טיורינג', 'universal-quantum': 'универсал квантум יוניברסל קוונטום',
    'university-of-innsbruck': 'инсбрукский университет инсбрук אוניברסיטת אינסברוק', 'university-of-maryland-college-park': 'umd jqi мэриленд мэрилендский университет אוניברסיטת מרילנד', 'university-of-oxford': 'оксфордский университет אוניברסיטת אוקספורד',
    'university-of-science-and-technology-of-china': 'ustc цзючжан zuchongzhi jiuzhang китайский университет науки и технологий האוניברסיטה למדע וטכנולוגיה של סין', 'vtt-technical-research-centre-of-finland': 'втт финский центр технических исследований המרכז הפיני למחקר טכני',
    'xanadu': 'занаду ксанаду קסנדו זנאדו', 'yaqumo': 'якумо יאקומו', 'zhejiang-university': 'чжэцзянский университет чжэцзян ג׳ג׳יאנג', 'zhongke-kuyuan': 'cas cold atom чжункэ куюань 中科酷原', 'zhongqi-wuliang': 'чжунци улян 中气无量'}
TYPED = {
    'ankaa': 'анкаа אנקאה', 'apollo': 'аполло אפולו', 'aquila': 'аквила אקווילה', 'aria': 'ария אריה', 'ascella': 'асцелла אסצלה', 'athena': 'афина אתנה', 'atlas': 'атлас אטלס', 'aurora': 'аврора אורורה',
    'belenos': 'беленос בלנוס', 'bell': 'белл בל', 'borealis': 'бореалис בוריאליס', 'boson': 'бозон בוזון', 'canopus': 'канопус קנופוס', 'carina': 'карина קרינה', 'cat': 'кот кошачий חתול', 'centaurus': 'центавр кентавр קנטאורוס', 'cepheus': 'цефей קפאוס',
    'chicago': 'чикаго שיקגו', 'cockatoo': 'какаду קקדו', 'condor': 'кондор קונדור', 'contralto': 'контральто קונטרלטו', 'crystal': 'кристалл קריסטל', 'deneb': 'денеб דנב', 'eagle': 'игл орёл איגל', 'egret': 'эгрет цапля אגרט', 'emerald': 'эмеральд изумруд אמרלד',
    'enterprise': 'энтерпрайз אנטרפרייז', 'falcon': 'фалкон сокол פלקון', 'falls': 'фоллс פולס', 'flamingo': 'фламинго פלמינגו', 'fluxonium': 'флуксониум פלקסוניום', 'forte': 'форте פורטה', 'garnet': 'гарнет гранат גארנט', 'gemini': 'джемини близнецы ג׳מיני',
    'genesis': 'генезис ג׳נסיס', 'halocene': 'голоцен הלוקן', 'helios': 'гелиос хелиос הליוס', 'helix': 'хеликс спираль הליקס', 'heron': 'херон герон цапля הרון', 'jiuzhang': 'цзючжан ג׳יוז׳אנג', 'kookaburra': 'кукабарра קוקבורה', 'libra': 'либра весы ליברה',
    'loon': 'лун гагара לון', 'lucy': 'люси לוסי', 'lynx': 'линкс рысь לינקס', 'lyra': 'лира ליירה', 'majorana': 'майорана מיורנה', 'maryland': 'мэриленд מרילנד', 'nighthawk': 'найтхок козодой נייטהוק', 'ocelot': 'оцелот אוצלוט', 'omega': 'омега אומגה',
    'orion': 'орион אוריון', 'osprey': 'оспри оспрей скопа אוספרי', 'parametron': 'параметрон פרמטרון', 'pathfinder': 'патфайндер פאת׳פיינדר', 'phoenix': 'феникс פניקס', 'pioneer': 'пионер פיוניר', 'radiance': 'рейдианс רדיאנס', 'ruby': 'руби рубин רובי',
    'soprano': 'сопрано סופרנו', 'spark': 'спарк искра ספארק', 'star': 'стар звезда סטאר', 'starling': 'старлинг скворец סטארלינג', 'superion': 'суперион סופריון', 'sycamore': 'сикамор סיקמור', 'tempo': 'темпо טמפו', 'tenor': 'тенор טנור', 'tianyan': 'тяньянь טיאניאן',
    'titan': 'титан טיטאן', 'toshiko': 'тосико тошико טושיקו', 'transmon': 'трансмон טרנסמון', 'tunnel': 'туннель טאנל', 'vela': 'вела ולה', 'willow': 'виллоу уиллоу ива וילו', 'wukong': 'укун вуконг ווקונג', 'zuchongzhi': 'цзучунчжи זו צ׳ונגג׳י',
    'advantage': 'адвантедж אדוונטג׳'}
OF = {
    'US': 'usa us u.s. america american америка американские соединённые штаты אמריקה אמריקאי אמריקאית ארה״ב', 'GB': 'uk u.k. britain british england english англия английские британия британские соединённое королевство אנגליה אנגלי אנגלית בריטי בריטית',
    'CN': 'chinese prc кнр китайские סיני סינית', 'FR': 'french французские צרפתי צרפתית', 'JP': 'japanese японские יפני יפנית', 'DE': 'german немецкие германские גרמני גרמנית', 'NL': 'dutch holland голландия голландские нидерландские הולנדי הולנדית',
    'FI': 'finnish финские פיני פינית', 'CA': 'canadian канадские קנדי קנדית', 'AT': 'austrian австрийские אוסטרי אוסטרית', 'IN': 'indian индийские הודי הודית', 'ES': 'spanish испанские ספרדי ספרדית', 'IL': 'israeli израильские ישראלי ישראלית',
    'KR': 'korean корея корейские южнокорейские קוריאני קוריאנית', 'CH': 'swiss швейцарские שווייצרי שווייצרית', 'AU': 'australian австралийские אוסטרלי אוסטרלית', 'RU': 'russian российские русские רוסי רוסית', 'TW': 'taiwanese тайваньские טאיוואני טאיוואנית',
    'SE': 'swedish шведские שוודי שוודית', 'BR': 'brazilian бразильские ברזילאי ברזילאית', 'CZ': 'czech чешские צ׳כי צ׳כית', 'PL': 'polish польские פולני פולנית', 'DK': 'danish датские דני דנית', 'IT': 'italian итальянские איטלקי איטלקית',
    'IE': 'irish ирландские אירי אירית', 'BE': 'belgian бельгийские בלגי בלגית', 'SG': 'singaporean сингапурские סינגפורי סינגפורית', 'NO': 'norwegian норвежские נורווגי נורווגית', 'HU': 'hungarian венгерские הונגרי הונגרית', 'PT': 'portuguese португальские פורטוגלי פורטוגלית',
    'AE': 'uae emirates эмираты эмиратские האמירויות'}
REGION = {
    'europe european европа европейские אירופה אירופי אירופית': 'GB FR DE NL FI AT ES CH SE CZ PL DK IT IE BE NO HU PT', 'asia asian азия азиатские אסיה אסייתי אסייתית': 'CN JP IN KR TW SG'}
FAM = {
    'SC': 'superconductor суперпроводниковые сверхпроводящие трансмон transmon fluxonium מוליך על טרנסמון', 'ION': 'ion ionic ионные ионная יון יוני', 'ATOM': 'rydberg atomic атомные атом ридберг ридберговские אטום אטומי רידברג',
    'PHOTON': 'photon photonic optical light фотонные фотоны оптические свет פוטון פוטוני אופטי אור', 'SPIN': 'silicon quantum dot dots спиновые спин кремниевые кремний квантовые точки סיליקון צורן ספין נקודות קוונטיות',
    'DEFECT': 'nv diamond colour color centre center алмаз алмазные вакансии центры окраски יהלום', 'TOPO': 'majorana майорана топологический מיורנה', 'ANNEAL': 'annealing annealer отжиг аннилер הרפיה'}
SKIP = ('the a an of in on at from by with and or for to all list quantum computer computers machine machines company companies firm firms startup startups vendor vendors '
        'из в во на от по с со у и или для все всё список квантовый квантовые квантовая компьютер компьютеры компьютеров машина машины машин компания компании компаний фирма фирмы стартап стартапы '
        'את של על עם או כל רשימה רשימת קוונטי קוונטית קוונטיים מחשב מחשבים מכונה מכונות חברה חברות סטארטאפ')
