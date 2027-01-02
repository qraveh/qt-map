# -*- coding: utf-8 -*-
"""The courses beside the Atlas: every way to them, and the page that lists them (2 Jan 2027, the editor's request: the courses are to be
seen from the Atlas's main page, not as its centre, but reachable and found without fail).

A course follows one architecture. Its chapters are written and built in the repository qt-course and published, as a preview in English,
under <site>/course/<architecture id>/ (build/DEPLOY.md, step 9). data/course.json holds what the Atlas says about them: the facts in it are
read from the chapters' own pages and compared with them at every export, so no figure is typed here and a new chapter changes that file only.

  a main page          the card in the masthead (door), the entry of the contents (into_toc), the link on an open architecture's card (js)
  a record page        «Courses» among the kinds in its bar (pages.KINDS); on an architecture's page the link on its card (card_link) and the
                       list of the open chapters (block); the mark in the index of architectures (mark)
  course/index.html    the page of all courses in every language (landing); the export of the chapters leaves this address to the Atlas

The chapters' pages are not part of this build: they are linked by their public address (the file's `base`), the Atlas's own pages by
relative ones.
"""
import html, json, os, re

import regvocab
from editions import data_cutoff_text
from langs import FOLDER, LANGS, direction, pick, spans, up

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'course.json')
GRAPH = os.path.join(ROOT, 'data', 'graph.json')
PAGE = 'course/index.html'   # below a language's folder

NAME = ('Courses', 'Курсы', 'קורסים')
TITLE = ('Courses on the architectures', 'Курсы по архитектурам', 'קורסים על הארכיטקטורות')
IN_ENGLISH = ('', ', на английском', ', באנגלית')   # the chapters are in English only: said wherever the reader reads another language
BOOK = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M12 6.2C9.8 4.6 6.6 4.1 3 4.5v14c3.6-.4 6.8.1 9 1.7 2.2-1.6 5.4-2.1 9-1.7v-14c-3.6-.4-6.8.1-9 1.7zM12 6.2v14"/></svg>')
esc = html.escape

_cache = {}


def data():
    """data/course.json with its modules in the order of the graph's architectures: [(architecture, module), …]"""
    if not _cache:
        C = json.load(open(DATA, encoding='utf-8')) if os.path.exists(DATA) else {'base': '', 'modules': {}}
        paths = json.load(open(GRAPH, encoding='utf-8'))['paths']
        unknown = set(C['modules']) - {p['id'] for p in paths}
        if unknown: raise SystemExit('data/course.json: no such architecture: %s' % ', '.join(sorted(unknown)))
        _cache.update(base=C['base'], paths=paths, open=[(p, C['modules'][p['id']]) for p in paths if p['id'] in C['modules']])
    return _cache


def module(pid): return next((m for p, m in data()['open'] if p['id'] == pid), None)


def numbers(mod):
    """the open chapters as a reader writes them: 1–3; 1–3, 5"""
    runs = []
    for n in sorted(c['n'] for c in mod['chapters']):
        if runs and n == runs[-1][1] + 1: runs[-1][1] = n
        else: runs.append([n, n])
    return ', '.join('%d' % a if a == b else ('%d, %d' % (a, b) if b == a + 1 else '%d–%d' % (a, b)) for a, b in runs)


def chapters_text(mod, L):
    """chapters 1–3 · главы 1–3 · פרקים 1–3"""
    return '%s %s' % (pick(L, ('chapter', 'глава', 'פרק') if len(mod['chapters']) == 1 else ('chapters', 'главы', 'פרקים')), numbers(mod))


def count(n, L, en, ru, he):
    """n with its noun, which stays on the number's line: en (one, many), ru (one, few, many), he (the phrase for one, many)"""
    return regvocab.he_count(n, he).replace(' ', '\u00a0', 1) if L == 'he' else '%d\u00a0%s' % (n, regvocab.ru_plural(n, ru) if L == 'ru' else en[n != 1])


def title_in(L, s):
    """an English title inside a text of language L"""
    return esc(s) if L == 'en' else '<span lang="en" dir="ltr">%s</span>' % esc(s)


def minutes(n, L):
    h, m = divmod(n, 60)
    if L == 'he':
        hh = regvocab.he_count(h, ('שעה', 'שעות')) if h else ''; mm = regvocab.he_count(m, ('דקה', 'דקות')) if m else ''
        return hh + (' ו-' if hh and mm else '') + mm
    return ' '.join('%d %s' % x for x in ((h, pick(L, ('h', 'ч'))), (m, pick(L, ('min', 'мин')))) if x[0])


# ---------- a main page
def address(page_lang, L):
    """the page of courses in language L, from the main page of page_lang: an in-place switch of the language leaves the page's address alone"""
    return up(page_lang) + FOLDER[L] + PAGE


def door_line(L):
    """what is open, in one line: the architecture and its chapters while one course is open, the counts afterwards"""
    ms = data()['open']
    if len(ms) == 1:
        p, m = ms[0]
        return '%s: %s%s' % (pick(L, p.get('short') or p), chapters_text(m, L), pick(L, IN_ENGLISH))
    return '%s, %s%s' % (count(len(ms), L, ('architecture', 'architectures'), ('архитектура', 'архитектуры', 'архитектур'), ('ארכיטקטורה אחת', 'ארכיטקטורות')),
                         count(sum(len(m['chapters']) for _, m in ms), L, ('chapter', 'chapters'), ('глава', 'главы', 'глав'), ('פרק אחד', 'פרקים')), pick(L, IN_ENGLISH))


def door(page_lang):
    """the masthead's card; the whole of it is the link (page_css.py, .cdoor)"""
    if not data()['open']: return ''
    links = ''.join('<a class="lang-%s" href="%s">%s</a>' % (L, address(page_lang, L), pick(L, TITLE)) for L in LANGS)
    return '<div class="cdoor">%s<div>%s<p>%s</p></div></div>' % (BOOK, links, spans([esc(door_line(L)) for L in LANGS]))


def toc_entry(L, page_lang):
    return '<li class="mapl"><a href="%s"><span class="n">◫</span><span>%s</span></a></li>' % (address(page_lang, L), pick(L, NAME))


def into_toc(h, L, page_lang):
    """a language's contents (build_html.toc_html) with the courses after its leading entries, those of the map's stage; the sidebar shows
    it and the phone's drawer a copy of it"""
    if not data()['open']: return h
    h, n = re.subn(r'^<ol>(?:<li class="mapl">.*?</li>)+', lambda m: m.group(0) + toc_entry(L, page_lang), h, count=1)
    if not n: raise SystemExit('course: the contents do not begin with the map’s entry')
    return h


def js():
    """window.__COURSE for the map's cards: architecture → the numbers of its open chapters"""
    return json.dumps({p['id']: numbers(m) for p, m in data()['open']}, ensure_ascii=False, separators=(',', ':'))


# ---------- the record pages; `base` leads from the page to its language's folder
def card_link(pid, L, base):
    """on an architecture's card, beside «open on the map»"""
    m = module(pid)
    if not m: return ''
    return ' · <a href="%s%s#%s">%s: %s</a>' % (base, PAGE, pid, pick(L, ('Course', 'Курс', 'קורס')), chapters_text(m, L) + pick(L, IN_ENGLISH))


def mark(pid, L, base):
    """in the index of architectures"""
    m = module(pid)
    return ' · <a href="%s%s#%s">%s</a>' % (base, PAGE, pid, '%s: %s' % (pick(L, ('course', 'курс', 'קורס')), chapters_text(m, L))) if m else ''


BLOCK_T = {
 'en': dict(h='Course (preview, in English)', p='A course on this architecture, written alongside the Atlas: %s, a working draft published for reading; not part of edition %s.', cut='cut-off', about='What is in these chapters, and the courses on the other architectures'),
 'ru': dict(h='Курс (предварительная версия, на английском)', p='Курс по этой архитектуре, написанный вместе с Атласом: %s, рабочий черновик для чтения; не входит в издание %s.', cut='срез данных', about='Что в этих главах и курсы по другим архитектурам'),
 'he': dict(h='קורס (גרסה מקדימה, באנגלית)', p='קורס על ארכיטקטורה זו, שנכתב לצד האטלס: %s, טיוטת עבודה שפורסמה לקריאה; אינו חלק מהמהדורה %s.', cut='הקפאת נתונים', about='מה יש בפרקים האלה, והקורסים על הארכיטקטורות האחרות'),
}


def block(pid, L, edition, base):
    """the open chapters at the foot of an architecture's page"""
    m = module(pid)
    if not m: return ''
    c = pick(L, BLOCK_T); b = data()['base']
    lis = ''.join('<li value="%d"><a href="%s">%s</a> — %s %s</li>' % (ch['n'], esc(b + ch['href']), title_in(L, ch['title']), c['cut'], esc(ch['cutoff'])) for ch in m['chapters'])
    return ('<section class="recnarr reccourse" id="course"><h2>%s</h2><p>%s</p><ol>%s</ol><p><a href="%s%s#%s">%s</a></p></section>'
            % (c['h'], esc(c['p'] % (chapters_text(m, L), edition)), lis, base, PAGE, pid, c['about']))


# ---------- course/index.html
LEAD = (
 'An architecture’s card in the Atlas says what has been built and with which figures. The course on it explains why: from the physics of the qubit carrier to the error-correcting code and the error budget, with the derivations, numbers that can be recomputed from other starting values, and problems with solutions. It is written for a reader who knows quantum information but not the physics of the platform.',
 'Карточка архитектуры в Атласе говорит, что построено и с какими показателями. Курс об этой архитектуре объясняет почему: от физики носителя кубита до кода коррекции ошибок и бюджета ошибок, с выводом формул, числами, которые можно пересчитать от других исходных значений, и задачами с решениями. Он написан для читателя, который знаком с квантовой информацией, но не с физикой этой платформы.',
 'כרטיס הארכיטקטורה באטלס אומר מה נבנה ובאילו נתונים. הקורס על הארכיטקטורה מסביר מדוע: מהפיזיקה של נושא הקיוביט ועד קוד תיקון השגיאות ותקציב השגיאות, עם פיתוחי הנוסחאות, מספרים שאפשר לחשב מחדש על פי ערכי התחלה אחרים ותרגילים עם פתרונות. הוא נכתב לקורא שמכיר מידע קוונטי אך לא את הפיזיקה של הפלטפורמה.')
STATUS = (
 'Preview: working drafts in English, published for reading. They may change and are not part of edition %s.',
 'Предварительная версия: рабочие черновики на английском языке, опубликованные для чтения. Они могут меняться и не входят в издание %s.',
 'גרסה מקדימה: טיוטות עבודה באנגלית שפורסמו לקריאה. הן עשויות להשתנות ואינן חלק ממהדורה %s.')
OPEN_OF = ('Open: %s of %d. The others are in preparation.', 'Открыты %s из %d, остальные готовятся.', 'פתוחים לקריאה: %s מתוך %d. השאר בהכנה.')
OPEN_ALL = ('All chapters are open: %s.', 'Открыты все %s.', 'כל הפרקים פתוחים לקריאה: %s.')
DEPTHS = ('A chapter can be read at three levels of detail; its card gives the time for each.',
          'Главу можно читать на трёх уровнях подробности; на карточке указано время для каждого.',
          'אפשר לקרוא פרק בשלוש רמות פירוט; בכרטיס הפרק מצוין הזמן לכל אחת.')
DEPTH = (('the essentials', 'главное', 'עיקרי הפרק'),
         ('with numbers and figures', 'с числами и рисунками', 'עם חישובים ואיורים'),
         ('in full detail', 'со всеми подробностями', 'במלוא הפירוט'))
CUTOFF = ('Evidence read up to %s', 'Источники прочитаны по %s', 'המקורות נקראו עד %s')
CONTENTS = ('Contents of the course', 'Оглавление курса', 'תוכן העניינים של הקורס')
ARCH = ('The architecture in the Atlas', 'Архитектура в Атласе', 'הארכיטקטורה באטלס')
ONMAP = ('Open on the map', 'Открыть на карте', 'פתח במפה')
BY_ARCH = ('By architecture', 'По архитектурам', 'לפי ארכיטקטורה')


def by_arch_text(L):
    n, k = len(data()['paths']), len(data()['open'])
    if L == 'ru': return 'Курс задуман для каждой архитектуры Атласа, всего их %d. Пока %s; остальные названия ведут на страницу архитектуры в Атласе.' % (n, 'открыт один' if k == 1 else 'открыты %d' % k)
    if L == 'he': return 'מתוכנן קורס לכל אחת מ-%d הארכיטקטורות של האטלס. בינתיים %s; שאר השמות מובילים לדף הארכיטקטורה באטלס.' % (n, 'פתוח אחד' if k == 1 else 'פתוחים %d' % k)
    return 'A course is planned for each of the Atlas’s %d architectures. %s open so far; the other names lead to the architecture’s page in the Atlas.' % (n, 'One is' if k == 1 else '%d are' % k)


def chapter_card(ch, L):
    b = data()['base']
    holds = ' · '.join((
        count(ch['figures'], L, ('figure', 'figures'), ('рисунок', 'рисунка', 'рисунков'), ('איור אחד', 'איורים')),
        count(ch['equations'], L, ('numbered equation', 'numbered equations'), ('нумерованная формула', 'нумерованные формулы', 'нумерованных формул'), ('נוסחה ממוספרת אחת', 'נוסחאות ממוספרות')),
        count(ch['problems'], L, ('problem with its solution', 'problems with solutions'), ('задача с решением', 'задачи с решениями', 'задач с решениями'), ('תרגיל אחד עם פתרון', 'תרגילים עם פתרונות')),
        count(ch['lean'], L, ('statement machine-checked in Lean', 'statements machine-checked in Lean'), ('утверждение проверено машиной (Lean)', 'утверждения проверены машиной (Lean)', 'утверждений проверено машиной (Lean)'),
              ('טענה אחת נבדקה במחשב (Lean)', 'טענות נבדקו במחשב (Lean)'))))
    times = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (pick(L, d), minutes(t, L)) for d, t in zip(DEPTH, ch['minutes']))
    return ('<li><h4><span class="co-n">%d</span> <a href="%s">%s</a></h4><p class="co-q">%s</p><dl>%s</dl><p class="co-in">%s</p><p class="co-cut">%s</p></li>'
            % (ch['n'], esc(b + ch['href']), title_in(L, ch['title']), esc(pick(L, ch['question'])), times, holds, pick(L, CUTOFF) % data_cutoff_text(L, ch['cutoff'])))


def landing(L, base, edition, families, colours):
    """(title, description, body, JSON-LD) of the page of courses in language L; `families` = {family: (en, ru, he)}, `colours` = {family: CSS colour}"""
    D = data(); b = D['base']; out = ['<h1 class="rectitle">%s</h1><p class="co-lead">%s</p><p class="co-status">%s</p>' % (pick(L, TITLE), pick(L, LEAD), pick(L, STATUS) % edition)]
    for p, m in D['open']:
        pid = p['id']; k, n = len(m['chapters']), m['planned']
        state = (pick(L, OPEN_ALL) % chapters_text(m, L)) if k == n else pick(L, OPEN_OF) % (chapters_text(m, L), n)
        out.append('<section class="co-mod" id="%s" style="--c:%s"><h2>%s</h2><p class="co-state">%s %s</p><ol class="co-ch">%s</ol><p class="co-links">%s</p></section>' % (
            pid, colours[p['family']], esc(pick(L, p)), state, pick(L, DEPTHS), ''.join(chapter_card(ch, L) for ch in m['chapters']),
            ' · '.join('<a href="%s">%s</a>' % x for x in ((esc(b + m['index']), pick(L, CONTENTS)), ('%sarchitecture/%s.html' % (base, pid), pick(L, ARCH)), ('%sindex.html#architecture-%s' % (base, pid), pick(L, ONMAP))))))
    groups = []
    for f in dict.fromkeys(p['family'] for p in D['paths']):
        items = ''
        for p in D['paths']:
            if p['family'] != f: continue
            m = module(p['id'])
            items += ('<li class="on"><a href="#%s">%s</a> <span>%s</span></li>' % (p['id'], esc(pick(L, p)), chapters_text(m, L)) if m else
                      '<li><a href="%sarchitecture/%s.html">%s</a></li>' % (base, p['id'], esc(pick(L, p))))
        name = pick(L, families[f])
        groups.append('<section style="--c:%s"><h3>%s</h3><ul>%s</ul></section>' % (colours[f], esc(name[:1].upper() + name[1:]), items))
    out.append('<section class="co-all"><h2>%s</h2><p>%s</p><div class="co-fams">%s</div></section>' % (pick(L, BY_ARCH), by_arch_text(L), ''.join(groups)))
    desc = {'en': 'Courses on the architectures of the Quantum Technology Atlas, chapter by chapter, with derivations and problems. Open: %s.',
            'ru': 'Курсы по архитектурам Атласа квантовых технологий, по главам, с выводом формул и задачами. Открыто: %s.',
            'he': 'קורסים על הארכיטקטורות של אטלס הטכנולוגיות הקוונטיות, פרק אחר פרק, עם פיתוחי נוסחאות ותרגילים. פתוח לקריאה: %s.'}[L] % door_line(L)
    ld = {'@type': 'CollectionPage', 'hasPart': [
        {'@type': 'Course', 'name': m['title'], 'url': b + m['index'], 'inLanguage': m['language'], 'provider': {'@type': 'Organization', 'name': 'Qodeh', 'url': 'https://qodeh.com'},
         'description': ' '.join(c['question']['en'] for c in m['chapters'])} for p, m in D['open']]}
    return pick(L, TITLE), desc, ''.join(out), ld


CSS = """
/* the page of courses, course/index.html (build/course.py, 2 Jan 2027): what a course is, the open chapters as cards of equal build, every
   architecture of the Atlas with its state */
.co-lead{font-size:17px;max-width:78ch;margin:10px 0 12px} .co-status{max-width:78ch;margin:0 0 22px;padding-inline-start:12px;border-inline-start:3px solid var(--rule);color:var(--ink2);font-size:14.5px}
.co-mod{scroll-margin-top:64px;border:1px solid var(--rule);border-top:3px solid var(--c);border-radius:12px;padding:18px 20px 14px;background:var(--surface)}
.co-mod h2,.co-all h2{margin:0 0 6px;font-size:22px;line-height:1.3} .co-state{margin:0 0 14px;color:var(--ink2);font-size:15px}
.co-ch{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(272px,1fr));gap:0 14px}
.co-ch>li{position:relative;display:grid;grid-row:span 5;grid-template-rows:subgrid;gap:0;margin:0 0 14px;padding:14px 16px 12px;border:1px solid var(--rule);border-radius:10px;background:var(--bg)}
.co-ch>li:hover{border-color:var(--accent)} .co-ch>li:has(a:focus-visible){outline:2px solid var(--focus);outline-offset:2px}
.co-ch h4{margin:0 0 8px;font-size:17px;line-height:1.35;font-weight:600} .co-ch h4 a::after{content:"";position:absolute;inset:0;border-radius:10px} .co-ch>li:hover h4 a{text-decoration-color:var(--accent)} .co-ch h4 a:focus-visible{outline:none}
.co-n{font:500 15px "JetBrains Mono",monospace;color:var(--muted);margin-inline-end:4px}
.co-q{margin:0 0 12px;font-size:14.5px;line-height:1.5;color:var(--ink2)}
.co-ch dl{margin:0 0 12px;padding:8px 0;border-block:1px solid var(--rule);font-size:13.5px;line-height:1.45} .co-ch dl div{display:flex;justify-content:space-between;gap:12px;padding:2px 0} .co-ch dt{color:var(--ink2);font-weight:400} .co-ch dd{margin:0;font-weight:600;white-space:nowrap;font-variant-numeric:tabular-nums}
.co-in,.co-cut{margin:0;font-size:13px;line-height:1.5;color:var(--ink2)} .co-cut{margin-top:8px;color:var(--muted)}
.co-links{margin:0;font-size:14.5px}
.co-all{margin-top:30px} .co-all>p{max-width:78ch;margin:0 0 16px;color:var(--ink2)}
.co-fams{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px 28px}
.co-fams h3{margin:0 0 6px;padding-inline-start:9px;border-inline-start:4px solid var(--c);font-size:15px;line-height:1.3} .co-fams ul{list-style:none;margin:0;padding:0} .co-fams li{margin:0;padding:3px 0;font-size:14.5px;line-height:1.4} .co-fams li:not(.on) a{color:var(--ink2)}
.co-fams li.on a{font-weight:600} .co-fams li.on span{white-space:nowrap;font-size:12.5px;font-weight:600;border:1px solid var(--c);border-radius:999px;padding:0 8px;margin-inline-start:2px}
@media (max-width:700px){.co-lead{font-size:16px}.co-mod{padding:14px 14px 10px}.co-ch>li{padding:12px 14px}}
@media print{.co-ch>li{break-inside:avoid}}
"""
