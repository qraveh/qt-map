# -*- coding: utf-8 -*-
"""§8 "Machines" of the report — generated from data/machines.json (the machines register joined to the map)
and data/graph.json. Deterministic: same inputs give identical markdown. Called by make_sections.py (splice)
in both languages. Every number in the chapter is computed here; the prose states the claim, the test and the
verdict, so a reader can re-run the test on the register.

Classifiers (kept simple and visible, so a reviewer can disagree with a line, not with a model):
  status class   = first word of the register's status (DEPLOYED / DEMONSTRATED / ANNOUNCED / PLANNED / RETIRED / OTHER)
  cohort year    = first four-digit year in status_date
  device         = status class in {DEPLOYED, DEMONSTRATED, RETIRED} and no flag in {target-not-device, component-only}
  gate-capable   = device without a flag in {analog-only, no-entangling-gate, 1q-only, enabler-only, detection-only, not-a-qubit}, not on an architecture without an
                   entangling gate (annealer, Rydberg analog simulator, boson sampler), and whose primary gate cell is not `none`
  control class  = integrated (on-chip microwave / cryo-CMOS / SFQ / flux DAC / 4 K), optics, room-temperature electronics, undisclosed
  decoding class = in-loop (feed-forward) / throughput (real-time, no feedback) / offline / planned / none, from the register's `decoder_mode` field (2 Oct 2026; the free-text `realtime` only seeds blank cells)
"""
import json, math, os, re, statistics, sys
def _org_slug(m):
    """the slug of the machine's organisation page, or None (build/orgs.py; the organisations register)"""
    try:
        import orgs; return orgs.slug_for_machine(m.get('id') if isinstance(m, dict) else m)
    except Exception: return None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAM_ORDER = ['SC', 'ION', 'ATOM', 'PHOTON', 'SPIN', 'DEFECT', 'TOPO', 'ANNEAL']
FAMN = {'SC': ('superconducting circuits', 'сверхпроводниковые схемы', 'מעגלים מוליכי-על'), 'ION': ('trapped ions', 'ионы в ловушках', 'יונים לכודים'), 'ATOM': ('neutral atoms', 'нейтральные атомы', 'אטומים ניטרליים'), 'PHOTON': ('photonics', 'фотоника', 'פוטוניקה'), 'SPIN': ('semiconductor spins', 'полупроводниковые спины', 'ספינים במוליכים למחצה'), 'DEFECT': ('defect spins', 'спины дефектов', 'ספיני פגם'), 'TOPO': ('topological', 'топологические', 'טופולוגי'), 'ANNEAL': ('quantum annealers', 'квантовый отжиг', 'מחשבי הרפיה קוונטית')}
STAT_ORDER = ['DEPLOYED', 'DEMONSTRATED', 'ANNOUNCED', 'PLANNED', 'RETIRED', 'OTHER']
STATN = {'DEPLOYED': ('deployed', 'в эксплуатации', 'בהפעלה'), 'DEMONSTRATED': ('demonstrated', 'продемонстрирована', 'הודגם'),
         'ANNOUNCED': ('announced', 'анонсирована', 'הוכרז'), 'PLANNED': ('planned', 'запланирована', 'מתוכנן'),
         'RETIRED': ('retired', 'выведена', 'הוצא משימוש'), 'OTHER': ('other', 'прочее', 'אחר')}
NON_DEVICE_FLAGS = {'target-not-device', 'component-only'}
EXCL_ERR_FLAGS = {'hero-pair-number', 'target-not-device', 'component-only'}
CLAIM_FLAGS = {'vendor-claim', 'unverified-claim', 'unverifiable', 'unverifiable-vendor-claim', 'outlier-claim', 'not-peer-reviewed', 'press-only'}   # a 2Q figure from such a row is printed as a claim (27 Sep 2026: the architectures' table, 8-3 since 24 Nov 2026, mixed [C] and [D] numbers)


def claim_mark(m, L):
    """' (claimed)' after a two-qubit error that the register holds as a company claim rather than a measured, published figure"""
    txt = str((m.get('profile') or {}).get('err_2q_median') or '')
    return (' (claimed)' if L == 'en' else (' (заявлено)' if L == 'ru' else ' (נטען)')) if (m['flags'] & CLAIM_FLAGS) or 'claim' in txt.lower() else ''
NON_GATE_FLAGS = {'analog-only', 'no-entangling-gate', '1q-only', 'enabler-only', 'detection-only', 'not-a-qubit'}
NON_GATE_PATHS = {'anneal', 'atom_analog', 'ph_sampler'}   # architectures whose gate layer holds no entangling gate (analog evolution, linear optics, annealing)
LAYER_ORDER = ['carrier', 'encoding', 'gate', 'connect', 'control', 'readout', 'code', 'decoder', 'interconnect', 'fab']


def t(lang, pair):
    idx = {'en': 0, 'ru': 1, 'he': 2}.get(lang, 0); return pair[idx] if idx < len(pair) else pair[0]


def mdcell(x): return str(x).replace('|', '\\|') if x is not None else '—'


def status_class(s):
    u = (s or '').upper()
    for k in ('RETIRED', 'DEPLOYED', 'DEMONSTRATED', 'ANNOUNCED', 'PLANNED'):
        if u.startswith(k): return k
    return 'OTHER'


def year_of(s):
    m = re.findall(r'(20\d\d)', s or '')
    return int(m[0]) if m else None


def control_class(s):
    u = (s or '').lower()
    if not u or 'undisclosed' in u or 'not disclosed' in u: return 'undisclosed'
    if any(k in u for k in ('cryo', 'sfq', 'flux dac', '4 k', 'on-chip')): return 'integrated'
    if 'optic' in u or 'laser' in u: return 'optics'
    if 'room' in u or 'baseband' in u: return 'room'
    return 'undisclosed'


def cryo_integrated(s):
    u = (s or '').lower()
    return any(k in u for k in ('cryo', 'sfq', 'flux dac', '4 k'))


DECODER_CLASS = {'feed-forward': 'in-loop', 'real-time-throughput': 'throughput', 'offline': 'offline', 'planned': 'planned', 'none': 'none'}


def decoding_class(s):
    u = (s or '').lower().strip()
    if u.startswith('in-loop') or ('real-time' in u and not u.startswith(('planned', 'offline', 'none'))): return 'in-loop'
    if u.startswith('offline'): return 'offline'
    if u.startswith('planned') or u.startswith('intended'): return 'planned'
    return 'none'


SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')


def fmt_e(x):
    """4.0×10⁻³ — one decimal, Unicode superscript exponent (the report's style for error rates)."""
    if x is None: return '—'
    m, e = ('%.1e' % x).split('e')
    return '%s×10%s' % (m, str(int(e)).translate(SUP))


def median(xs): return statistics.median(xs) if xs else None


def fmt_n(x):
    if x is None: return '—'
    return '%g' % x if abs(x - round(x)) > 1e-9 else '{:,}'.format(int(round(x)))


def pct(a, b): return '%d %%' % round(100.0 * a / b) if b else '—'


def prep():
    M = json.load(open(os.path.join(ROOT, 'data', 'machines.json'), encoding='utf-8'))
    G = json.load(open(os.path.join(ROOT, 'data', 'graph.json'), encoding='utf-8'))
    node = {n['id']: n for n in G['nodes']}
    layers = {str(l['n']): l for l in G['layers']}
    paths = {p['id']: p for p in G['paths']}
    ms = []
    for m in M['machines']:
        p = m.get('profile', {})
        x = dict(m)
        x['sc'] = status_class(m['status']); x['year'] = year_of(m['status_date'])
        x['flags'] = set(p.get('flags', []))
        x['device'] = x['sc'] in ('DEPLOYED', 'DEMONSTRATED', 'RETIRED') and not (x['flags'] & NON_DEVICE_FLAGS)
        x['q'] = m.get('physical_qubits_num')
        x['cc'] = control_class(p.get('control_placement')); x['cryo'] = cryo_integrated(p.get('control_placement'))
        x['dc'] = DECODER_CLASS.get(p.get('decoder_mode') or '', 'none')   # the register's decoder_mode field (2 Oct 2026), not the free text
        x['err'] = p.get('err_2q_median_num')
        x['role'] = p.get('role') or ''; x['gate_evidence'] = p.get('gate_evidence') or 'none'
        x['qg'] = p.get('qubits_accessible') or x['q']   # the qubits the frontier counts: those made usable when a vendor says fewer than the physical count (Osprey 413 of 433)
        x['has_code'] = bool(m.get('codes'))
        x['ran_code'] = bool(m.get('codes_run'))   # at least one code row of use `demonstrated`: a code was run on a device of this machine
        prim9 = [c for c in m['layers'].get('9', []) if c['role'] == 'primary']
        # a link technology joins modules (photonic, microwave or long-range coupler: mobility ≠ static); multi-die packaging and
        # cryogenic fan-out are interconnect technologies inside one module and do not count
        x['link'] = bool(prim9) and prim9[0].get('state', 'station') == 'station' and node.get(prim9[0]['node'], {}).get('d') != 'static'
        x['l9'] = prim9[0].get('state', 'station') if prim9 else 'none'
        # 29 Dec 2026 (review R4, REG-010): whether that primary cell is verified at its source; a source-status control printed beside the
        # devices' count in §8.4 H5 — it says the source was opened and shows the technology in the machine, not that a gate ran across the link
        x['link_ok'] = bool(x['link'] and (prim9[0].get('evidence') or {}).get('verified'))
        _acc = (m.get('access') or '').lower()
        # 8 Oct 2026: 'lab-only (no cloud access)', 'not cloud-accessible', 'planned: … cloud' and 'cloud emulator' had counted as cloud access
        x['cloud'] = 'cloud' in _acc and not re.search(r'\bno cloud|\bnot cloud|^planned|cloud emulator', _acc)
        # annealers, analog simulators and samplers run no entangling gate whatever their flags say; nor does a machine whose gate cell is `none`
        prim3 = [c for c in m['layers'].get('3', []) if c['role'] == 'primary']
        x['gatedev'] = x['device'] and not (x['flags'] & NON_GATE_FLAGS) and m.get('map_path') not in NON_GATE_PATHS and not (prim3 and prim3[0].get('state', 'station') != 'station')
        # benchmarked (2 Oct 2026, review R1 finding 5 and the editor's criterion): a gate-capable device with a published figure for its entangling
        # gate — a benchmark paper, platform calibration, a vendor dashboard or a vendor's stated number. A gate that is only described ("comparable
        # to Osprey") does not count. The frontier tables, F1 and the largest-device columns count benchmarked devices by their usable qubits (qg).
        x['bench'] = x['gatedev'] and bool(p.get('benchmarked'))
        ms.append(x)
    return M, G, node, layers, paths, ms


FIG = {}   # the chapter's headline figures, filled while sec_machines runs; §0 of the hand-written report reads them through
# The hypotheses of §8.4 (the editor's decision D6-3, 9 Oct 2026): H7 (announcements by cohort) and H8 (technologies shared between
# families) are retired — their computations describe the population in §8.1; their past verdicts stay in the verdict history,
# and the current row shows them as retired to the section that now carries them. IDs are never renumbered.
HYPOTHESES = ('H1', 'H2', 'H3', 'H4', 'H5', 'H6')
RETIRED = {'H7': '8.1', 'H8': '8.1'}
           # build_html.report_numbers placeholders ({{N_CODE_RUN}} …) so that the summary can no longer drift from the chapter


def figures():
    """the headline figures of §8 (computed once; language-independent)"""
    if not FIG: sec_machines('en')
    return dict(FIG)


_AF = {}


def arch_figures(lang):
    """The register's counts per architecture, per family and per machine, as placeholders for the hand-written narratives of §8.3
    (29 Sep 2026 — the editor's requirement that new facts reach every corner: a re-cut of the register changed twelve of the seventeen
    "Where it stands" openings, which had their counts typed in). Filled by build_html.report_numbers with the N_ prefix:
      N_A_<PID>_MACHINES · _DEVICES · _GATE · _DEPLOYED · _DEMONSTRATED · _RETIRED · _ANNOUNCED · _PLANNED · _ANNPLAN · _OTHER (digits)
      N_A_<PID>_CELLS · _CELLS_OK (evidence cells, verified ✅) · _PRESSONLY (rows with no verified cell) · _EMPTY_CODE · _EMPTY_DEC ·
        _EMPTY_IC · _EMPTY_789 (primary cell of layer 7 / 8 / 9 not a technology: none, undisclosed or an Atlas gap) · _NOGATE (rows whose
        gate mechanism is not published)
      … each also as _W (a word up to twenty, digits above; Hebrew in the masculine), _WF (feminine), _W_CAP / _WF_CAP (sentence start);
      N_A_<PID>_MACH / _DEV (the counted noun, declined: "seven devices" / «семь устройств» / «שבעה התקנים») and _MACH_CAP / _DEV_CAP;
      N_A_<PID>_TOP_ORG / _TOP_ORG_N (the organisation with most rows, by the organisations register's id, and its count);
      N_A_<PID>_CTRY_<COUNTRY> (rows per country, e.g. N_A_SC_CTRY_CHINA);
      N_A_<PID>_LARGEST / _LARGEST_Q (the largest gate-capable device), _BENCH / _BENCH_Q (Table 8-3's largest benchmarked device, by usable qubits), _BESTERR / _BESTERR_M (best 2Q error among devices);
      the same set for a family as N_F_<FAM>_… (SC, ION, ATOM, PHOTON, SPIN, DEFECT, TOPO, ANNEAL);
      per machine N_M_<ID>_CELLS · _CELLS_OK · _Q · _STATUS (the id upper-cased, hyphens to underscores: N_M_QUANDELA_LUCY_CELLS_OK).
    Digits, words and declensions come from build/numwords.py. Table 8-3 stays the reference: propagate.py checks that a narrative
    naming the largest device or the best error names the table's."""
    if lang in _AF: return dict(_AF[lang])
    import collections, numwords as NW
    M, G, NODE, LAYERS, PATHS, MS = prep()
    out = {}
    def key(s): return re.sub(r'[^A-Z0-9]+', '_', str(s).upper()).strip('_')
    def empty(m, k): return not any(c['role'] == 'primary' and c.get('state', 'station') == 'station' for c in m['layers'].get(k, []))
    def nogate(m):
        g = (m['profile'].get('gate_mechanism') or '').strip().lower()
        return (not g) or re.match(r'(not published|not disclosed|undisclosed|unknown|none|n/a)\b', g) is not None
    def oid(m): return m.get('org_id') if m.get('org_id') not in (None, '', 'unmatched') else m['org']
    def put(pref, ms):
        st = collections.Counter(m['sc'] for m in ms)
        d = {'MACHINES': len(ms), 'DEVICES': sum(1 for m in ms if m['device']), 'GATE': sum(1 for m in ms if m['gatedev']),
             'DEPLOYED': st['DEPLOYED'], 'DEMONSTRATED': st['DEMONSTRATED'], 'RETIRED': st['RETIRED'], 'ANNOUNCED': st['ANNOUNCED'],
             'PLANNED': st['PLANNED'], 'ANNPLAN': st['ANNOUNCED'] + st['PLANNED'], 'OTHER': st['OTHER'],
             'CELLS': sum(m['evidence_counts']['total'] for m in ms), 'CELLS_OK': sum(m['evidence_counts']['verified'] for m in ms),
             'PRESSONLY': sum(1 for m in ms if m['evidence_counts']['verified'] == 0),
             'EMPTY_CODE': sum(1 for m in ms if empty(m, '7')), 'EMPTY_DEC': sum(1 for m in ms if empty(m, '8')), 'EMPTY_IC': sum(1 for m in ms if empty(m, '9')),
             'NOGATE': sum(1 for m in ms if nogate(m))}
        d['EMPTY_789'] = d['EMPTY_CODE'] + d['EMPTY_DEC'] + d['EMPTY_IC']
        for k, v in d.items():
            out[f'{pref}_{k}'] = NW.digits(lang, v)
            w = NW.word(lang, v, 'm'); wf = NW.word(lang, v, 'f')
            out[f'{pref}_{k}_W'] = w; out[f'{pref}_{k}_W_CAP'] = NW.cap(w); out[f'{pref}_{k}_WF'] = wf; out[f'{pref}_{k}_WF_CAP'] = NW.cap(wf)
        for k, noun, n in (('MACH', 'machine', d['MACHINES']), ('DEV', 'device', d['DEVICES'])):
            ph = NW.phrase(lang, n, noun); out[f'{pref}_{k}'] = ph; out[f'{pref}_{k}_CAP'] = NW.cap(ph)
        for c, n in collections.Counter(m.get('country') or '' for m in ms).items():
            if c: out[f'{pref}_CTRY_{key(c)}'] = str(n)
        byo = collections.Counter(oid(m) for m in ms)
        if byo:
            top, n = byo.most_common(1)[0]
            out[f'{pref}_TOP_ORG'] = collections.Counter(m['org'] for m in ms if oid(m) == top).most_common(1)[0][0]; out[f'{pref}_TOP_ORG_N'] = str(n)
        pd = [m for m in ms if m['device']]   # Table 8-3's rule, verbatim
        big = max([m for m in pd if m['q'] and m['gatedev']], key=lambda m: (m['q'], m['name']), default=None)        # the largest gate-capable device (the narratives' notion)
        bench = max([m for m in pd if m['qg'] and m['bench']], key=lambda m: (m['qg'], m['name']), default=None)    # the largest benchmarked device by usable qubits (the frontier's)
        errs = sorted([(m['err'], m['name']) for m in pd if m['err'] is not None and not (m['flags'] & EXCL_ERR_FLAGS)])
        out[f'{pref}_LARGEST'] = big['name'] if big else '—'; out[f'{pref}_LARGEST_Q'] = fmt_n(big['q']) if big else '—'
        out[f'{pref}_BENCH'] = bench['name'] if bench else '—'; out[f'{pref}_BENCH_Q'] = fmt_n(bench['qg']) if bench else '—'
        out[f'{pref}_BESTERR'] = fmt_e(errs[0][0]) if errs else '—'; out[f'{pref}_BESTERR_M'] = errs[0][1] if errs else '—'
    for pid in PATHS: put('A_' + key(pid), [m for m in MS if m['map_path'] == pid])
    for fam in FAM_ORDER: put('F_' + key(fam), [m for m in MS if m['family'] == fam])
    for m in MS:
        pref = 'M_' + key(m['id'])
        out[pref + '_CELLS'] = str(m['evidence_counts']['total']); out[pref + '_CELLS_OK'] = str(m['evidence_counts']['verified'])
        out[pref + '_Q'] = fmt_n(m['q']) if m['q'] else '—'; out[pref + '_STATUS'] = t(lang, STATN.get(m['sc'], (m['sc'].lower(),) * 3))
    _AF[lang] = out
    return dict(out)


def sec_machines(lang):
    L = lang; en = (lang == 'en')
    M, G, NODE, LAYERS, PATHS, MS = prep()
    o = []
    def H(s): o.append(s + "\n\n")
    def nm(n): return NODE[n].get(L, NODE[n]['en']) if n in NODE else n
    N = len(MS); dev = [m for m in MS if m['device']]
    byfam = {f: [m for m in MS if m['family'] == f] for f in FAM_ORDER}
    src = M.get('source', {})

    # ---------- 8.1 the population
    H("## 8. " + (f"Quantum machines — {N} attempts, {len(PATHS)} architectures, and where they are going" if en else (f"Квантовые машины — {N} попыток, {len(PATHS)} архитектур, и куда они идут" if L == 'ru' else f"מכונות קוונטיות — {N} ניסיונות, {len(PATHS)} ארכיטקטורות, ולאן הן מועדות")))
    o.append((f"The map's technologies are what *can* be built; the machines register says what *has been* built, announced or planned, one row per machine, each joined to the map as an architecture instance (§7.10). This chapter reads the register as a population: how large it is, which technologies it is built from, what idea justifies each attempt, and what the population's trends say about where the architecture is heading. Every count below is computed from the Quantum Machines Register as of 26 September 2026 (the register and its evidence file are published with the Atlas's data); a claim is tested against the register, not asserted, and its evidence grade is carried along — the share of the cells behind it whose cited source was opened and found to support them (✅) rather than left unverified or inferred (🔎).\n\n" if en else
              (f"Технологии карты — это то, что *может* быть построено; реестр машин говорит, что *построено*, анонсировано или запланировано: по строке на машину, каждая соединена с картой как экземпляр архитектуры (§7.10). Эта глава читает реестр как популяцию: насколько она велика, из каких технологий собрана, какая идея оправдывает каждую попытку и что тренды популяции говорят о том, куда движется архитектура. Каждое число ниже вычислено по Реестру квантовых машин по состоянию на 26 сентября 2026 года (реестр и его файл свидетельств публикуются вместе с данными Атласа); утверждение проверяется по реестру, а не постулируется, и его уровень доказательности указан рядом — доля ячеек за ним, чей источник был открыт и подтвердил их (✅), а не оставлен непроверенным или выведен (🔎).\n\n" if L == 'ru' else
               f"הטכנולוגיות של המפה הן מה *שאפשר* לבנות; מרשם המכונות אומר מה *שנבנה*, הוכרז או תוכנן — שורה אחת לכל מכונה, וכל שורה מחוברת למפה כמופע של ארכיטקטורה (§7.10). פרק זה קורא את המרשם כאוכלוסייה: מה גודלה, מאילו טכנולוגיות היא בנויה, איזה רעיון מצדיק כל ניסיון, ומה אומרות מגמות האוכלוסייה על הכיוון שאליו מועדת הארכיטקטורה. כל ספירה להלן מחושבת ממרשם המכונות הקוונטיות נכון ל-26 בספטמבר 2026 (המרשם וקובץ הראיות שלו מתפרסמים יחד עם נתוני האטלס); טענה נבחנת מול המרשם ואינה רק מוצהרת, ודרגת הראיות שלה מצוינת לצידה — החלק מבין התאים שעליהם היא נשענת שהמקור המצוטט שלהם נפתח ונמצא תומך בהם (✅), להבדיל מתאים שנותרו לא מאומתים או שהוסקו (🔎).\n\n")))
    ncells = sum(m['evidence_counts']['total'] for m in MS)
    o.append((f"**Terms used in this chapter.** A *quantum machine* — *machine* for short in this chapter — is one row of the register: a named system an organisation has built, announced or planned. Its *family* is its qubit platform ({', '.join(t(L, FAMN[f]) for f in FAM_ORDER)}); its *architecture* is the map architecture it instantiates — one of the {len(PATHS)} architectures of §7.3, i.e. the family plus the choice of encoding, gate and control that defines it (cat qubits and dual-rail erasure are architectures of the superconducting family). An *evidence cell* is one machine × one technology it uses in a layer of the stack, with the document that shows it (a layer may hold a primary technology and an alternate, so a machine has about a dozen cells, not ten) and the register holds {ncells:,}, counting the cells that hold, in place of a technology, one of the three values defined further down this paragraph. A cell is *verified* (✅) when its cited source — a paper, a whitepaper, a product page or a technical press release; the card shows which by its glyph — was opened and seen to show that technology in that machine, and *unverified* (🔎) when the source was not re-opened or the cell is an inference; the *evidence grade* of a count is the verified share of the cells it rests on — it says how much of a claim rests on sources that were actually checked, not how many of them are papers. A *device* is a machine whose status is deployed, demonstrated or retired and that is not flagged as a target or a component; a *gate-capable* device additionally runs an entangling gate (analogue simulators, tweezer arrays without a gate and single-qubit testbeds are devices but not processors); a *benchmarked* device is a gate-capable device with a published figure for that gate — a benchmark paper, calibration data on a cloud platform, a vendor's datasheet or a vendor's stated number (the register records which) — and the frontier tables count only these, by the qubits the builder made usable (Osprey: 413 of 433). A chip whose gate is only described is a *scale demonstrator* (Condor: \"comparable to Osprey\", never offered to users); a machine operated for users as a technical demonstration is *exploratory* (Osprey). A *cohort* is the year of the register's status date. *Integrated control* means the qubits are driven by electronics on the chip or inside the cryostat (on-chip microwave electrodes, cryo-CMOS, SFQ, flux DACs) rather than by room-temperature racks or free-space optics; *closed-loop decoding* means the error-correction decoder acts within the cycle. A *link technology* is an interconnect-layer technology that joins modules — a photonic, microwave or long-range coupler link; multi-die packaging inside one module and cryogenic signal fan-out are interconnect technologies but not links. A layer in which a machine uses no technology holds one of three values: *none* (nothing in this layer — no code, no decoder, no interconnect; for analogue and sampling machines no encoding layer or no entangling gate), *undisclosed* (something is there, nothing is published) or an *Atlas gap* (`∅G-…`: the machine runs what the map has no technology for; each is an entry of the register's gap ledger). A *roadmap verdict* is the register's feasibility check of a published roadmap against its target algorithm (FEASIBLE, SHORT with a deficit, or NOT EVALUABLE).\n\n" if en else
              (f"**Термины этой главы.** *Квантовая машина* — в этой главе коротко *машина* — одна строка реестра: именованная система, которую организация построила, анонсировала или запланировала. Её *семейство* — кубитная платформа ({', '.join(t(L, FAMN[f]) for f in FAM_ORDER)}); её *архитектура* — линия карты, которую она реализует: одна из {len(PATHS)} архитектур §7.3, то есть семейство плюс выбор кодирования, вентиля и управления, который её определяет (кошачьи кубиты и двухрельсовое стирание — архитектуры сверхпроводникового семейства). *Ячейка свидетельств* — одна машина × одна технология, которую она использует в слое стека, вместе с документом, который это показывает (в слое могут стоять основная технология и альтернатива, поэтому у машины около дюжины ячеек, а не десять); в реестре их {ncells:,}, считая и те ячейки, где вместо технологии стоит одно из трёх значений, определённых ниже в этом абзаце. Ячейка *проверена* (✅), когда её источник — статья, белая книга, страница продукта или технический пресс-релиз; какой именно, показывает значок в карточке — был открыт и в нём увидена эта технология в этой машине, и *не проверена* (🔎), когда источник не открывался заново или ячейка — вывод; *уровень доказательности* числа — доля проверенных ячеек, на которых оно стоит: он говорит, какая часть утверждения опирается на действительно проверенные источники, а не сколько из них — статьи. *Устройство* — машина со статусом «в эксплуатации», «продемонстрирована» или «выведена», не помеченная как цель или компонент; устройство *с вентилями* вдобавок выполняет запутывающий вентиль (аналоговые симуляторы, массивы пинцетов без вентиля и однокубитные стенды — устройства, но не процессоры); устройство *с бенчмарком вентиля* — устройство с вентилями, для вентиля которого опубликована цифра: статья с бенчмарком, калибровочные данные на облачной платформе, спецификация производителя или названное им число (реестр записывает, что именно), — и таблицы фронта считают только их, по кубитам, которые создатель сделал доступными (Osprey: 413 из 433). Чип, чей вентиль лишь описан, — *демонстратор масштаба* (Condor: «сопоставим с Osprey», пользователям не предоставлялся); машина, работавшая для пользователей как техническая демонстрация, — *пробная* (Osprey). *Когорта* — год даты статуса в реестре. *Интегрированное управление* — кубиты управляются электроникой на чипе или внутри криостата (микроволновые электроды на чипе, крио-КМОП, БОК-логика, потоковые ЦАП), а не стойками при комнатной температуре или оптикой в свободном пространстве; *замкнутое декодирование* — декодер коррекции ошибок действует внутри такта. *Технология связи* — технология слоя межсоединений, соединяющая модули: фотонная, микроволновая или дальняя связь через элемент связи; многокристальная сборка внутри одного модуля и криогенная разводка сигналов — технологии межсоединения, но не связи. Слой, в котором машина не использует ни одной технологии, содержит одно из трёх значений: *none* (в этом слое ничего нет — нет кода, декодера, межсоединения; у аналоговых и сэмплирующих машин — нет слоя кодирования или запутывающего вентиля), *undisclosed* (что-то есть, но ничего не опубликовано) или *пробел Атласа* (`∅G-…`: машина запускает то, для чего у карты нет технологии; каждый — запись в реестре пробелов). *Вердикт дорожной карты* — проверка реестром опубликованной карты на осуществимость её целевого алгоритма (FEASIBLE, SHORT с дефицитом или NOT EVALUABLE).\n\n" if L == 'ru' else
               f"**מונחים בפרק זה.** *מכונה קוונטית* — ובקיצור *מכונה* בפרק זה — היא שורה אחת במרשם: מערכת בעלת שם שארגון בנה, הכריז עליה או תכנן אותה. *המשפחה* שלה היא פלטפורמת הקיוביטים שלה ({', '.join(t(L, FAMN[f]) for f in FAM_ORDER)}); *הארכיטקטורה* שלה היא ארכיטקטורת המפה שהיא מממשת — אחת מ-{len(PATHS)} הארכיטקטורות של §7.3, כלומר המשפחה יחד עם בחירת הקידוד, השער והבקרה שמגדירה אותה (קיוביטי חתול ומחיקה במסילה כפולה הן ארכיטקטורות של משפחת המעגלים מוליכי-העל). *תא ראיות* הוא מכונה אחת × טכנולוגיה אחת שהיא משתמשת בה בשכבה של המחסנית, יחד עם המסמך שמראה זאת (שכבה יכולה להכיל טכנולוגיה ראשית וטכנולוגיה חלופית, ולכן למכונה יש כתריסר תאים ולא עשרה), ומספר התאים במרשם הוא {ncells:,}, כולל התאים שמחזיקים, במקום טכנולוגיה, באחד משלושת הערכים המוגדרים בהמשך פסקה זו. תא הוא *מאומת* (✅) כאשר המקור המצוטט שלו — מאמר, מסמך טכני (whitepaper), דף מוצר או הודעה טכנית לעיתונות; הכרטיס מציין איזה מהם באמצעות סמל — נפתח ונמצא שהוא מראה את הטכנולוגיה הזו במכונה הזו, והוא *לא מאומת* (🔎) כאשר המקור לא נפתח מחדש או שהתא הוא הסקה; *דרגת הראיות* של ספירה היא החלק המאומת מבין התאים שעליהם היא נשענת — היא מראה איזה חלק מהטענה נשען על מקורות שנבדקו בפועל, ולא כמה מהם הם מאמרים. *התקן* הוא מכונה שהסטטוס שלה הוא בהפעלה, הודגם או הוצא משימוש, ושאינה מסומנת כמטרה או כרכיב; התקן *בעל שערים* מבצע בנוסף שער שזירה (סימולטורים אנלוגיים, מערכי מלקחיים אופטיים ללא שער ומערכי ניסוי של קיוביט יחיד הם התקנים אך לא מעבדים); התקן *עם שער שנמדד* הוא התקן בעל שערים שלשער שלו פורסם נתון — מאמר מדידה, נתוני כיול בפלטפורמת ענן, גיליון נתונים של היצרן או מספר שהיצרן נקב בו (המרשם רושם איזה מהם) — וטבלאות החזית סופרות רק אותם, לפי הקיוביטים שהבונה הפך לשמישים (Osprey: 413 מתוך 433). שבב שהשער שלו רק תואר הוא *מדגים קנה מידה* (Condor: \"דומה ל-Osprey\", מעולם לא הוצע למשתמשים); מכונה שהופעלה עבור משתמשים כהדגמה טכנית היא *ניסיונית* (Osprey). *עוקבה* היא השנה של תאריך הסטטוס במרשם. *בקרה משולבת* פירושה שהקיוביטים מונעים על ידי אלקטרוניקה על השבב או בתוך הקריוסטט (אלקטרודות מיקרוגל על השבב, cryo-CMOS, SFQ, ממירי DAC לשטף) ולא על ידי מסדי ציוד בטמפרטורת החדר או אופטיקה במרחב חופשי; *פענוח בלולאה סגורה* פירושו שהמפענח של תיקון השגיאות פועל בתוך המחזור. *טכנולוגיית קישור* היא טכנולוגיה של שכבת החיבור הבין-מודולי שמחברת מודולים — קישור פוטוני, קישור מיקרוגל או מצמד ארוך-טווח; זיווד רב-שבבי בתוך מודול אחד ופיזור אותות קריוגני הם טכנולוגיות של שכבה זו, אך אינם קישורים. שכבה שבה מכונה אינה משתמשת בשום טכנולוגיה מחזיקה אחד משלושה ערכים: *none* (אין דבר בשכבה זו — אין קוד, אין מפענח, אין חיבור בין-מודולי; במכונות אנלוגיות ובמכונות דגימה — אין שכבת קידוד או אין שער שזירה), *undisclosed* (משהו קיים, אך דבר לא פורסם) או *פער אטלס* (`∅G-…`: המכונה מריצה דבר שאין לו טכנולוגיה במפה; כל פער כזה הוא רשומה בפנקס הפערים של המרשם). *פסק מפת דרכים* הוא בדיקת ההיתכנות שהמרשם עורך למפת דרכים שפורסמה מול אלגוריתם המטרה שלה (FEASIBLE, SHORT עם גירעון, או NOT EVALUABLE).\n\n")))
    H("### 8.1 " + ("The population" if en else ("Популяция" if L == 'ru' else "האוכלוסייה")))
    nsc = {s: sum(1 for m in MS if m['sc'] == s) for s in STAT_ORDER}   # all rows: Table 8-1's "all" row
    # the §8.1 sentence breaks the devices down by status, so it counts over `dev` (8 Oct 2026: it counted all rows — 72 + 50 + 9 ≠ 125 devices);
    # the rest of the register is split into announcements or plans, built rows flagged as a component or a target, and status `other`
    ndv = {s: sum(1 for m in dev if m['sc'] == s) for s in STAT_ORDER}
    nap = nsc['ANNOUNCED'] + nsc['PLANNED']
    import numwords as _NW; _ru_rows = _NW.ru_form(N - len(dev), _NW.NOUNS['row']['ru'])   # «из остальных 57 строк»
    nflagbuilt = sum(1 for m in MS if not m['device'] and m['sc'] in ('DEPLOYED', 'DEMONSTRATED', 'RETIRED'))
    # the access sentence of §8.1 says "reachable", "sold", "laboratory-only": facts about hardware, so it counts devices (8 Oct 2026)
    def _acc(m): return (m.get('access') or '').lower()
    dcloud = sum(1 for m in dev if m['cloud']); dprem = sum(1 for m in dev if 'on-prem' in _acc(m) or 'sold' in _acc(m))
    dlab = sum(1 for m in dev if re.search(r'\blab|research', _acc(m)))
    ctry = {}
    for m in MS: ctry[m['country']] = ctry.get(m['country'], 0) + 1
    topc = sorted(ctry.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
    yrs = {}
    for m in MS:
        if m['year']: yrs[m['year']] = yrs.get(m['year'], 0) + 1
    o.append((f"**{N} quantum machines, {len(FAM_ORDER)} families, {len(PATHS)} architectures.** {len(dev)} of them exist as hardware — *devices*, in this chapter's word: {ndv['DEPLOYED']} deployed, {ndv['DEMONSTRATED']} demonstrated, {ndv['RETIRED']} retired, not counting the rows flagged as a target or a component — and of the other {N-len(dev)}, {nap} are announcements or plans, {nflagbuilt} carry a deployed or demonstrated status but are flagged as a component or a target, and {nsc['OTHER']} have a status the register could not reduce to one word. Every count in this chapter is computed from the register when the page is built; none is typed in. Access, among the devices: {dcloud} reachable through a cloud service, {dprem} sold on-premises, {dlab} laboratory-only. By country of the operating organisation: " + ', '.join(f"{c} {n}" for c, n in topc) + f". By cohort (the year of the status date): " + ', '.join(f"{y} — {n}" for y, n in sorted(yrs.items())) + ".\n\n" if en else
              (f"**{N} квантовых машин, {len(FAM_ORDER)} семейств, {len(PATHS)} архитектур.** {len(dev)} из них существуют в железе — *устройства*, словом этой главы: {ndv['DEPLOYED']} в эксплуатации, {ndv['DEMONSTRATED']} продемонстрированы, {ndv['RETIRED']} выведены, не считая строк, помеченных как цель или компонент, — а из остальных {N-len(dev)} {_ru_rows} {nap} — анонсы или планы, {nflagbuilt} — со статусом «в эксплуатации» или «продемонстрирована», но помечены как компонент или цель, и {nsc['OTHER']} — со статусом, который реестр не свёл к одному слову. Каждое число этой главы вычисляется из реестра при сборке страницы; ни одно не вписано вручную. Доступ среди устройств: {dcloud} доступны через облачный сервис, {dprem} проданы на площадку заказчика, {dlab} только в лаборатории. По стране организации-оператора: " + ', '.join(f"{c} {n}" for c, n in topc) + f". По когортам (год даты статуса): " + ', '.join(f"{y} — {n}" for y, n in sorted(yrs.items())) + ".\n\n" if L == 'ru' else
               f"**{N} מכונות קוונטיות, {len(FAM_ORDER)} משפחות, {len(PATHS)} ארכיטקטורות.** {len(dev)} מהן קיימות כחומרה — *התקנים*, במונח של פרק זה: {ndv['DEPLOYED']} בהפעלה, {ndv['DEMONSTRATED']} הודגמו, {ndv['RETIRED']} הוצאו משימוש, בלי למנות את השורות המסומנות כמטרה או כרכיב — ומבין {N-len(dev)} האחרות, {nap} הן הכרזות או תוכניות, {nflagbuilt} הן בסטטוס בהפעלה או הודגם אך מסומנות כרכיב או כמטרה, ו-{nsc['OTHER']} הן בסטטוס שהמרשם לא הצליח לצמצם למילה אחת. כל ספירה בפרק זה מחושבת מהמרשם בעת בניית הדף; אף אחת אינה מוקלדת ידנית. גישה, בקרב ההתקנים: {dcloud} נגישים דרך שירות ענן, {dprem} נמכרים להתקנה באתר הלקוח, {dlab} במעבדה בלבד. לפי מדינת הארגון המפעיל: " + ', '.join(f"{c} {n}" for c, n in topc) + f". לפי עוקבה (שנת תאריך הסטטוס): " + ', '.join(f"{y} — {n}" for y, n in sorted(yrs.items())) + ".\n\n")))
    H("**" + ("Families × status (machines); devices; cloud access; evidence cells and how many of them are documented" if en else ("Семейства × статус (машин); устройства; облачный доступ; ячейки свидетельств и сколько из них документировано" if L == 'ru' else "משפחות × סטטוס (מכונות); התקנים; גישה בענן; תאי ראיות וכמה מהם מתועדים")) + "**")
    hdr = ("| Family | Machines | Deployed | Demonstrated | Announced | Planned | Retired | Other | Devices | Devices with cloud access | Evidence cells | Verified cells (✅) | Verified, % |" if en else
           ("| Семейство | Машин | В эксплуатации | Продемонстрированы | Анонсированы | Запланированы | Выведены | Прочее | Устройства | Устройств с облачным доступом | Ячеек свидетельств | Проверено (✅) | Проверено, % |" if L == 'ru' else
            "| משפחה | מכונות | בהפעלה | הודגם | הוכרז | מתוכנן | הוצא משימוש | אחר | התקנים | התקנים עם גישה בענן | תאי ראיות | תאים מאומתים (✅) | מאומתים, % |"))
    o.append(hdr + "\n|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    fshare = {}   # documented share per family, for the reading paragraph (the sentence quoted 30 % / 57 % from an earlier register until 27 Sep 2026)
    for f in FAM_ORDER:
        fm = byfam[f]
        if not fm: continue
        v = sum(m['evidence_counts']['verified'] for m in fm); a = sum(m['evidence_counts']['total'] for m in fm)
        fshare[f] = (v / a) if a else 0
        c = {s: sum(1 for m in fm if m['sc'] == s) for s in STAT_ORDER}
        o.append(f"| {t(L, FAMN[f])} | {len(fm)} | {c['DEPLOYED']} | {c['DEMONSTRATED']} | {c['ANNOUNCED']} | {c['PLANNED']} | {c['RETIRED']} | {c['OTHER']} | {sum(1 for m in fm if m['device'])} | {sum(1 for m in fm if m['device'] and m['cloud'])} | {a} | {v} | {pct(v, a)} |\n")
    vt = sum(m['evidence_counts']['verified'] for m in MS); at = sum(m['evidence_counts']['total'] for m in MS)
    o.append(f"| **{'all' if en else ('все' if L == 'ru' else 'הכול')}** | {N} | {nsc['DEPLOYED']} | {nsc['DEMONSTRATED']} | {nsc['ANNOUNCED']} | {nsc['PLANNED']} | {nsc['RETIRED']} | {nsc['OTHER']} | {len(dev)} | {dcloud} | {at} | {vt} | {pct(vt, at)} |\n\n")
    o.append((f"Reading the table: the superconducting family is the largest by far and also the only one with retirements; the spin family is small and mostly at the demonstration stage, the photonic one small and split between deployed and demonstrated machines; the {nsc['OTHER']} rows in *other* are statuses the register could not reduce to one word (component testbeds, disputed reachability). The last three columns are the chapter's evidence grade: of the evidence cells behind a family's rows, how many the cited source was opened and found to support. It matters because every count in this chapter inherits it — the family at {round(100*min(fshare.values()))} % rests mostly on press claims and inferences, the family at {round(100*max(fshare.values()))} % mostly on papers — and it differs by family because the families publish differently: architecture papers with device figures are the norm for the academic superconducting, ion and atom machines and the exception for commercial photonic and spin announcements.\n\n" if en else
              (f"Чтение таблицы: сверхпроводниковое семейство — самое большое и единственное с выведенными машинами; спиновое семейство мало и в основном на стадии демонстрации, фотонное — мало и поделено между развёрнутыми и продемонстрированными машинами; {nsc['OTHER']} строк *прочее* — статусы, которые реестр не свёл к одному слову (испытательные стенды компонентов, спорная достижимость). Последние три столбца — уровень доказательности главы: сколько из ячеек свидетельств за строками семейства проверены по открытому источнику. Это важно, потому что каждое число главы его наследует — семейство на {round(100*min(fshare.values()))} % стоит в основном на заявлениях прессы и выводах, семейство на {round(100*max(fshare.values()))} % — в основном на статьях, — и он различается по семействам, потому что семейства публикуют по-разному: статьи об архитектуре с рисунками устройства — норма для академических сверхпроводниковых, ионных и атомных машин и исключение для коммерческих фотонных и спиновых анонсов.\n\n" if L == 'ru' else
               f"קריאת הטבלה: משפחת המעגלים מוליכי-העל היא הגדולה ביותר בפער ניכר, וגם היחידה שיש בה מכונות שהוצאו משימוש; משפחת הספינים קטנה ונמצאת ברובה בשלב ההדגמה, והמשפחה הפוטונית קטנה ומתחלקת בין מכונות בהפעלה למכונות שהודגמו; {nsc['OTHER']} השורות בעמודה *אחר* הן סטטוסים שהמרשם לא הצליח לצמצם למילה אחת (מערכי ניסוי של רכיבים, נגישות שנויה במחלוקת). שלוש העמודות האחרונות הן דרגת הראיות של הפרק: מבין תאי הראיות שמאחורי השורות של משפחה, בכמה מהם המקור המצוטט נפתח ונמצא תומך. הדבר חשוב משום שכל ספירה בפרק זה יורשת אותה — המשפחה העומדת על {round(100*min(fshare.values()))} % נשענת בעיקר על טענות בעיתונות ועל הסקות, והמשפחה העומדת על {round(100*max(fshare.values()))} % — בעיקר על מאמרים — והיא שונה ממשפחה למשפחה משום שהמשפחות מפרסמות באופן שונה: מאמרי ארכיטקטורה עם איורי ההתקן הם הנורמה במכונות האקדמיות של מעגלים מוליכי-על, יונים ואטומים, והחריג בהכרזות המסחריות של פוטוניקה וספינים.\n\n")))

    # the share of announcements by cohort and the technologies shared between families (H7 and H8 until 9 Oct 2026; the editor's
    # decision D6-3: a description of the population, with the same counters, no rule and no verdict)
    cohs = {}
    for m in MS:
        if m['year'] and 2023 <= m['year'] <= 2026:
            a = cohs.setdefault(m['year'], [0, 0]); a[1] += 1; a[0] += (m['sc'] in ('ANNOUNCED', 'PLANNED'))
    retf = {f: sum(1 for m in MS if m['sc'] == 'RETIRED' and m['family'] == f) for f in FAM_ORDER}
    _coh_txt = ', '.join(f"{y} {pct(c[0], c[1])} ({c[0]}/{c[1]})" for y, c in sorted(cohs.items()))
    _ret_txt = ', '.join(f"{t(L, FAMN[f])} {retf[f]}" for f in FAM_ORDER if retf[f])
    o.append((f"**Announcements by cohort.** The share of announced or planned rows in each cohort, 2023–2026: {_coh_txt}; retired machines by family: {_ret_txt}. The newest cohort is a partial year, and some of its announcements will become devices before it closes.\n\n" if en else
              (f"**Анонсы по когортам.** Доля анонсированных или запланированных строк в каждой когорте 2023–2026: {_coh_txt}; выведенные машины по семействам: {_ret_txt}. Новейшая когорта — неполный год, и часть её анонсов станет устройствами до его конца.\n\n" if L == 'ru' else
               f"**הכרזות לפי עוקבה.** שיעור השורות שהוכרזו או תוכננו בכל עוקבה, 2023–2026: {_coh_txt}; מכונות שהוצאו משימוש, לפי משפחה: {_ret_txt}. העוקבה החדשה ביותר היא שנה חלקית, וחלק מההכרזות שלה יהפכו להתקנים לפני סיומה.\n\n")))
    fam_by_node = {}
    for m in MS:
        for ln, cells in m['layers'].items():
            for c in cells:
                if c.get('state', 'gap' if c['gap'] else 'station') != 'station' or c['role'] != 'primary': continue
                fam_by_node.setdefault(c['node'], set()).add(m['family'])
    n_nodes = len(fam_by_node); n2 = sum(1 for v in fam_by_node.values() if len(v) >= 2); n3 = sum(1 for v in fam_by_node.values() if len(v) >= 3)
    shared3 = sorted([k for k, v in fam_by_node.items() if len(v) >= 3], key=lambda k: (-len(fam_by_node[k]), k))
    occ_alt = set(fam_by_node)
    for m in MS:
        for ln, cells in m['layers'].items():
            for c in cells:
                if c.get('state', 'gap' if c['gap'] else 'station') == 'station': occ_alt.add(c['node'])
    FIG.update(OCC=n_nodes, OCC_ALT=len(occ_alt), SHARED2=n2, SHARED3=n3)
    SOLID = {'SC', 'SPIN', 'DEFECT', 'TOPO', 'ANNEAL'}; ATOMIC = {'ION', 'ATOM'}
    def _grp(k):
        if k.startswith('code_') or k.startswith('dec_'): return 'cd'
        f = fam_by_node[k]
        return 'solid' if f <= SOLID else ('atomic' if f <= ATOMIC else 'cross')
    shared = [k for k in fam_by_node if len(fam_by_node[k]) >= 2]
    grp = {g: sorted([k for k in shared if _grp(k) == g], key=lambda k: (-len(fam_by_node[k]), k)) for g in ('solid', 'atomic', 'cross', 'cd')}
    cd_nodes = [k for k in fam_by_node if _grp(k) == 'cd']
    def _names(ks, n=4): return ', '.join(nm(k) for k in ks[:n]) + (', …' if len(ks) > n else '')
    _sh3 = ', '.join(f"{nm(k)} `{k}` — {len(fam_by_node[k])}" for k in shared3)
    o.append((f"**Technologies shared between families.** {n_nodes} technologies are in use as some machine's primary technology in a layer; {n2} of them by two families or more, {n3} by three or more ({_sh3}). The {n2} shared technologies fall into four groups: {len(grp['solid'])} shared among the fabricated solid-state families only ({_names(grp['solid'])}), {len(grp['atomic'])} between the two atomic families only ({_names(grp['atomic'])}), {len(grp['cross'])} across that divide ({_names(grp['cross']) or '—'}), and {len(grp['cd'])} of the {len(cd_nodes)} codes and decoders in use ({_names(grp['cd'])}). Sharing follows the kinship of the physics, the platform-independence of the mathematics, and one real crossing of ideas — the photonic encodings and erasure checks that superconducting circuits adopted.\n\n" if en else
              (f"**Технологии, общие для семейств.** {n_nodes} {_NW.ru_form(n_nodes, ('технология', 'технологии', 'технологий'))} — основная технология слоя хотя бы у одной машины; {n2} из них — у двух семейств и более, {n3} — у трёх и более ({_sh3}). {n2} общих технологий распадаются на четыре группы: {len(grp['solid'])} общих только для искусственных твердотельных семейств ({_names(grp['solid'])}), {len(grp['atomic'])} — только для двух атомных ({_names(grp['atomic'])}), {len(grp['cross'])} — поверх этого раздела ({_names(grp['cross']) or '—'}) и {len(grp['cd'])} из {len(cd_nodes)} используемых кодов и декодеров ({_names(grp['cd'])}). Разделение следует родству физики, платформонезависимости математики и одному настоящему пересечению идей — фотонным кодированиям и проверкам на стирание, которые переняли сверхпроводниковые схемы.\n\n" if L == 'ru' else
               f"**טכנולוגיות המשותפות למשפחות.** {n_nodes} טכנולוגיות משמשות לפחות מכונה אחת כטכנולוגיה הראשית של שכבה; {n2} מהן בשימוש של שתי משפחות או יותר, {n3} של שלוש או יותר ({_sh3}). {n2} הטכנולוגיות המשותפות מתחלקות לארבע קבוצות: {len(grp['solid'])} משותפות רק למשפחות מצב המוצק המיוצרות ({_names(grp['solid'])}), {len(grp['atomic'])} רק לשתי המשפחות האטומיות ({_names(grp['atomic'])}), {len(grp['cross'])} חוצות את החלוקה הזו ({_names(grp['cross']) or '—'}), ו-{len(grp['cd'])} מתוך {len(cd_nodes)} הקודים והמפענחים שבשימוש ({_names(grp['cd'])}). השיתוף עוקב אחר קרבת הפיזיקה, אחר אי-התלות של המתמטיקה בפלטפורמה, ואחר מעבר אמיתי אחד של רעיונות — הקידודים הפוטוניים ובדיקות המחיקה שאימצו המעגלים מוליכי-העל.\n\n")))

    # ---------- 8.2 what they are built from
    H("### 8.2 " + ("What the machines are built from" if en else ("Из чего собраны машины" if L == 'ru' else "ממה בנויות המכונות")))
    o.append(("Per layer of the map, the technologies the machines actually occupy (primary role), the three ways a machine can occupy none — *none* (nothing in this layer), *undisclosed* (published nothing) and *Atlas gap* (the map has no technology for what it runs) — and the families that share the most-used technology. The `none` column is the register's maturity profile: near zero for the carrier, small for gates, connectivity and fabrication, and large for exactly the layers where the field's claims run ahead of its machines — code, decoder, interconnect. The `undisclosed` column is its disclosure profile, and the gap column is the map's own to-do list: what the machines run that the map does not yet name.\n\n" if en else
              ("По слоям карты: технологии, которые машины реально занимают (основная роль), три способа не занимать ни одной — *none* (в этом слое ничего нет), *undisclosed* (ничего не опубликовано) и *пробел Атласа* (у карты нет технологии для того, что запускает машина), — и семейства, делящие самую занятую технологию. Столбец `none` — профиль зрелости реестра: около нуля для носителя, мал для вентилей, связности и изготовления и велик ровно на тех слоях, где заявления отрасли опережают её машины: код, декодер, межсоединение. Столбец `undisclosed` — его профиль раскрытия, а столбец пробелов — список дел самой карты: то, что машины запускают, а карта ещё не называет.\n\n" if L == 'ru' else
               "לכל שכבה של המפה: הטכנולוגיות שהמכונות משתמשות בהן בפועל (בתפקיד ראשי), שלוש הדרכים שבהן מכונה יכולה שלא להשתמש באף טכנולוגיה — *none* (אין דבר בשכבה זו), *undisclosed* (לא פורסם דבר) ו*פער אטלס* (אין במפה טכנולוגיה למה שהמכונה מריצה) — והמשפחות החולקות את הטכנולוגיה הנפוצה ביותר. עמודת `none` היא פרופיל הבשלות של המרשם: קרוב לאפס בשכבת נושא הקיוביט, קטן בשערים, בקישוריות ובייצור, וגדול בדיוק בשכבות שבהן טענות התחום מקדימות את המכונות שלו — קוד, מפענח, חיבור בין-מודולי. עמודת `undisclosed` היא פרופיל הגילוי שלו, ועמודת הפערים היא רשימת המשימות של המפה עצמה: מה שהמכונות מריצות והמפה עדיין אינה נותנת לו שם.\n\n")))
    H("**" + ("Layers: none, undisclosed and gap cells, and the most-used technologies" if en else ("Слои: ячейки none, undisclosed и пробелы, и самые занятые технологии" if L == 'ru' else "שכבות: תאי none, תאי undisclosed ופערים, והטכנולוגיות הנפוצות ביותר")) + "**")
    o.append(("| Layer | none | undisclosed | Atlas gap | Most-used technologies (machines) | Families on the first |" if en else
              ("| Слой | none | undisclosed | Пробел Атласа | Самые занятые технологии (машин) | Семейств на первой |" if L == 'ru' else
               "| שכבה | none | undisclosed | פער אטלס | הטכנולוגיות הנפוצות ביותר (מכונות) | משפחות בטכנולוגיה הראשונה |")) + "\n|---|---|---|---|---|---|\n")
    gapshare = {}; voidshare = {}; undshare = {}
    for ln in sorted(LAYERS, key=int):
        l = LAYERS[ln]; prim = {}; gaps = 0; void = 0; und = 0; fam_of = {}
        for m in MS:
            for c in m['layers'].get(ln, []):
                if c['role'] != 'primary': continue
                st = c.get('state', 'gap' if c['gap'] else 'station')
                if st == 'gap': gaps += 1; continue
                if st == 'none': void += 1; continue
                if st == 'undisclosed': und += 1; continue
                prim[c['node']] = prim.get(c['node'], 0) + 1
                fam_of.setdefault(c['node'], set()).add(m['family'])
        top = sorted(prim.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
        gapshare[ln] = (gaps, N); voidshare[ln] = (void, N); undshare[ln] = (und, N)
        first = top[0][0] if top else None
        fams = ', '.join(t(L, FAMN[f]) for f in FAM_ORDER if first and f in fam_of.get(first, ())) if first else '—'
        def cnt(k): return f"{k} ({pct(k, N)})" if k else "—"
        o.append(f"| {l['n']} {t(L, (l['en'], l['ru'], l.get('he', l['en'])))} | {cnt(void)} | {cnt(und)} | {cnt(gaps)} | " + ('; '.join(f"{nm(k)} `{k}` ({v})" for k, v in top) or '—') + f" | {fams} |\n")
    o.append("\n")

    # ---------- 8.3 the idea behind each attempt
    H("### 8.3 " + ("The idea behind each architecture" if en else ("Идея, стоящая за каждой архитектурой" if L == 'ru' else "הרעיון שמאחורי כל ארכיטקטורה")))
    o.append(("A machine is an argument: *this* combination of technologies will reach the goal before the others. The argument is made per architecture (an architecture of the map), not per machine, so the register is read here by architecture — the bet in one line, the count of machines and devices that make it, the largest benchmarked device the register holds for it — a device with a published figure for its entangling gate, counted by the qubits its builder made usable (analogue simulators, arrays without an entangling gate, single-qubit testbeds and chips whose gate is only described, such as Condor, excluded), and the best two-qubit error among its devices (hero pairs, targets and component demonstrations excluded).\n\n" if en else
              ("Машина — это аргумент: *эта* комбинация технологий достигнет цели раньше других. Аргумент делается на уровне архитектуры (линии карты), а не машины, поэтому реестр читается здесь по архитектурам: ставка в одну строку, число машин и устройств, её делающих, крупнейшее устройство с бенчмарком вентиля, которое реестр держит для неё — устройство с опубликованной цифрой для своего запутывающего вентиля, считая используемые кубиты, которые сделал доступными его создатель (аналоговые симуляторы, массивы без запутывающего вентиля, однокубитные стенды и чипы, чей вентиль только описан, как Condor, исключены), и лучшая двухкубитная ошибка среди её устройств (рекордные пары, цели и демонстрации компонентов исключены).\n\n" if L == 'ru' else
               "מכונה היא טיעון: צירוף הטכנולוגיות *הזה* יגיע אל היעד לפני האחרים. הטיעון נטען ברמת הארכיטקטורה (ארכיטקטורה של המפה), לא ברמת המכונה, ולכן המרשם נקרא כאן לפי ארכיטקטורות — ההימור בשורה אחת, מספר המכונות וההתקנים המהמרים עליו, ההתקן הגדול ביותר עם שער שנמדד שהמרשם מחזיק עבור הארכיטקטורה — התקן עם נתון שפורסם לשער השזירה שלו, לפי הקיוביטים שהבונה שלו הפך לשמישים (בלי סימולטורים אנלוגיים, מערכים ללא שער שזירה, מערכי ניסוי של קיוביט יחיד ושבבים שהשער שלהם רק תואר, כמו Condor), ושגיאת השער הדו-קיוביטי הטובה ביותר בין ההתקנים שלה (בלי זוגות שיא, מטרות והדגמות של רכיבים).\n\n")))
    BET = {
        'sc': ("fast microwave gates on a lithographic lattice; scale by fabrication and, later, by links between chips", "быстрые микроволновые вентили на литографической решётке; масштаб за счёт изготовления и, позже, связей между чипами", "שערי מיקרוגל מהירים על סריג ליתוגרפי; הגדלה באמצעות ייצור, ובהמשך באמצעות קישורים בין שבבים"),
        'cat': ("bias the noise so that one error type dominates, then correct only that type with a cheap code", "сместить шум так, чтобы доминировал один тип ошибок, и исправлять только его дешёвым кодом", "להטות את הרעש כך שסוג שגיאה אחד ישלוט, ולתקן רק אותו בקוד זול"),
        'dualrail': ("turn photon loss into a flagged erasure; erasures cost far fewer qubits to correct than Pauli errors", "превратить потерю фотона в помеченное стирание; стирания исправляются много дешевле паулиевских ошибок", "להפוך אובדן פוטון למחיקה מסומנת; תיקון מחיקות דורש הרבה פחות קיוביטים מתיקון שגיאות פאולי"),
        'ion_qccd': ("move the ions, not the information: transport between trap zones gives all-to-all connectivity at the highest gate fidelities", "перемещать ионы, а не информацию: транспорт между зонами ловушки даёт связность «все со всеми» при наивысшей точности вентилей", "להזיז את היונים, לא את המידע: הובלה בין אזורי המלכודת נותנת קישוריות של כל-לכל בנאמנויות השער הגבוהות ביותר"),
        'ion_chain': ("one static chain, every pair coupled through the shared motion, each ion addressed by its own laser beam; scale by more chains and photonic links", "одна статическая цепочка, каждая пара связана через общее движение, каждый ион адресуется своим лазерным лучом; масштаб — больше цепочек и фотонные связи", "שרשרת סטטית אחת, כל זוג מצומד דרך התנועה המשותפת, וכל יון ממוען בקרן לייזר משלו; הגדלה באמצעות שרשראות נוספות וקישורים פוטוניים"),
        'ion_elec': ("gates driven by microwaves and currents in the trap chip, no laser at the gate: control that scales like electronics", "вентили, управляемые микроволнами и токами в чипе ловушки, без лазера на вентиле: управление, масштабируемое как электроника", "שערים המונעים במיקרוגל ובזרמים בשבב המלכודת, בלי לייזר בשער: בקרה שמתרחבת בקנה מידה כמו אלקטרוניקה"),
        'atom_analog': ("no gates at all: programme the Hamiltonian of a Rydberg array or a lattice gas and let it evolve — simulation and optimisation now, at hundreds of atoms", "вовсе без вентилей: задать гамильтониан ридберговского массива или решёточного газа и дать ему эволюционировать — симуляция и оптимизация уже сейчас, на сотнях атомов", "בלי שערים כלל: לתכנת את ההמילטוניאן של מערך רידברג או של גז בסריג ולתת לו להתפתח — סימולציה ואופטימיזציה כבר עכשיו, במאות אטומים"),
        'ph_sampler': ("sample from a linear-optical network of squeezed or single photons: a quantum-advantage experiment, not a programmable computer", "выбирать из линейно-оптической сети сжатых или одиночных фотонов: эксперимент квантового преимущества, а не программируемый компьютер", "לדגום מרשת אופטית ליניארית של פוטונים דחוסים או בודדים: ניסוי של יתרון קוונטי, לא מחשב שניתן לתכנת"),
        'atom_rb': ("reconfigurable tweezers make the code geometry programmable and the qubit count cheap; the clock is slow", "перестраиваемые пинцеты делают геометрию кода программируемой, а число кубитов дешёвым; такт медленный", "מלקחיים אופטיים הניתנים לסידור מחדש הופכים את גאומטריית הקוד לניתנת לתכנות ואת מספר הקיוביטים לזול; קצב השעון איטי"),
        'atom_ae': ("a two-electron atom whose metastable qubit flags its own decay as an erasure, paid for with a worse CZ; the clock qubit and continuous reloading come with the carrier", "двухэлектронный атом, чей метастабильный кубит сам помечает свой распад как стирание — ценой худшего CZ; кубит на часовом переходе и непрерывная дозагрузка идут вместе с носителем", "אטום בעל שני אלקטרונים שהקיוביט המטא-יציב שלו מסמן את הדעיכה של עצמו כמחיקה, במחיר CZ גרוע יותר; קיוביט השעון והטעינה הרציפה באים יחד עם נושא הקיוביט"),
        'ph_fusion': ("make entanglement by measurement: room-temperature photonic fabrication and networking, loss is the enemy", "создавать запутывание измерением: фотонное изготовление и сети при комнатной температуре; враг — потери", "ליצור שזירה באמצעות מדידה: ייצור ורישות פוטוניים בטמפרטורת החדר; האויב הוא האובדן"),
        'ph_cv': ("continuous-variable states and GKP encoding on the same photonic chips", "состояния непрерывных переменных и кодирование GKP на тех же фотонных чипах", "מצבים של משתנים רציפים וקידוד GKP על אותם שבבים פוטוניים"),
        'spin_qd': ("the foundry: quantum dots in CMOS, density and cold electronics from the semiconductor industry", "фабрика: квантовые точки по КМОП-технологии, плотность и холодная электроника из полупроводниковой отрасли", "מפעל הייצור: נקודות קוונטיות ב-CMOS, צפיפות ואלקטרוניקה קרה מתעשיית המוליכים למחצה"),
        'spin_donor': ("donor spins in isotopically pure silicon: the longest coherence in a solid", "донорные спины в изотопно чистом кремнии: самая долгая когерентность в твёрдом теле", "ספיני תורמים בצורן טהור איזוטופית: הקוהרנטיות הארוכה ביותר במוצק"),
        'defect': ("defect spins as network nodes: few-qubit registers joined by heralded photons", "спины дефектов как узлы сети: регистры из нескольких кубитов, соединённые фотонами с оповещением", "ספיני פגם כצומתי רשת: אוגרים של קיוביטים ספורים המחוברים באמצעות פוטונים מבושרים"),
        'topo': ("protection in the hardware: a topological gap instead of a code", "защита в самом устройстве: топологическая щель вместо кода", "הגנה בחומרה עצמה: פער אנרגיה טופולוגי במקום קוד"),
        'anneal': ("special-purpose scale now: thousands of analogue qubits for optimisation and simulation", "специализированный масштаб сейчас: тысячи аналоговых кубитов для оптимизации и симуляции", "קנה מידה ייעודי כבר עכשיו: אלפי קיוביטים אנלוגיים לאופטימיזציה ולסימולציה"),
    }
    H("**" + ("Architectures: the bet, the population, the best numbers" if en else ("Архитектуры: ставка, популяция, лучшие числа" if L == 'ru' else "ארכיטקטורות: ההימור, האוכלוסייה, המספרים הטובים ביותר")) + "**")
    o.append(("| Architecture (map architecture) | Machines | Devices | Largest benchmarked device (usable physical qubits) | Best 2Q error among devices | The bet |" if en else
              ("| Архитектура (линия карты) | Машин | Устройств | Крупнейшее устройство с бенчмарком вентиля (используемых физ. кубитов) | Лучшая ошибка двухкубитного вентиля среди устройств | Ставка |" if L == 'ru' else
               "| ארכיטקטורה (ארכיטקטורת מפה) | מכונות | התקנים | ההתקן הגדול ביותר עם שער שנמדד (קיוביטים פיזיים שמישים) | שגיאת 2Q הטובה ביותר בין ההתקנים | ההימור |")) + "\n|---|---|---|---|---|---|\n")
    for pid in [p['id'] for p in G['paths']]:
        pm = [m for m in MS if m['map_path'] == pid]
        if not pm: continue
        pd = [m for m in pm if m['device']]
        big = max([m for m in pd if m['qg'] and m['bench']], key=lambda m: (m['qg'], m['name']), default=None)
        errs = sorted([(m['err'], m['name'], claim_mark(m, L)) for m in pd if m['err'] is not None and not (m['flags'] & EXCL_ERR_FLAGS)])
        o.append(f"| {PATHS[pid].get(L, PATHS[pid]['en'])} `{pid}` | {len(pm)} | {len(pd)} | " + (f"{mdcell(big['name'])} — {fmt_n(big['qg'])}" if big else '—') + " | " + (f"{fmt_e(errs[0][0])} ({mdcell(errs[0][1])}){errs[0][2]}" if errs else '—') + f" | {mdcell(t(L, BET.get(pid, ('—', '—', '—'))))} |\n")
    o.append("\n")
    o.append(("Two readings. First, the bets are not symmetric in what they need to prove: the superconducting and tweezer bets are already made by dozens of devices and argue about *rates* (error per gate, qubits per year); the bosonic, topological and donor bets are made by one to seven machines and still argue about *existence* (does the protection hold at the second qubit, at the second module). Second, the best numbers sit on different architectures for different quantities — the largest device is a tweezer array, the best two-qubit error is an ion trap, the fastest clock (§7.4) is a transmon lattice — which is the empirical form of the Atlas's claim that no architecture dominates on all axes.\n\n" if en else
              ("Два прочтения. Во-первых, ставки несимметричны в том, что им нужно доказать: сверхпроводниковая и пинцетная ставки уже сделаны десятками устройств и спорят о *темпах* (ошибка на вентиль, кубиты в год); бозонные, топологическая и донорная сделаны одной–семью машинами и всё ещё спорят о *существовании* (держится ли защита на втором кубите, на втором модуле). Во-вторых, лучшие числа лежат в разных архитектурах для разных величин — крупнейшее устройство это массив пинцетов, лучшая двухкубитная ошибка — ионная ловушка, самый быстрый такт (§7.4) — трансмонная решётка, — что есть эмпирическая форма утверждения Атласа: ни одна архитектура не доминирует по всем осям.\n\n" if L == 'ru' else
               "שתי קריאות. ראשית, ההימורים אינם סימטריים במה שעליהם להוכיח: על ההימורים של המעגלים מוליכי-העל ושל המלקחיים האופטיים מהמרים כבר עשרות התקנים, והוויכוח עליהם הוא על *קצבים* (שגיאה לשער, קיוביטים לשנה); על ההימורים הבוזוניים, הטופולוגי ושל ספיני התורמים מהמרות בין מכונה אחת לשבע, והוויכוח עליהם עדיין נסוב על עצם *קיומם* (האם ההגנה מחזיקה בקיוביט השני, במודול השני). שנית, המספרים הטובים ביותר נמצאים בארכיטקטורות שונות עבור גדלים שונים — ההתקן הגדול ביותר הוא מערך מלקחיים אופטיים, שגיאת השער הדו-קיוביטי הטובה ביותר היא במלכודת יונים, וקצב השעון המהיר ביותר (§7.4) הוא בסריג טרנסמונים — וזו הצורה האמפירית של טענת האטלס שאף ארכיטקטורה אינה שולטת בכל הצירים.\n\n")))

    # ---------- 8.3.k the seventeen architectures, one narrative each (report/paths/<pid>.<lang>.md, written 26 Sep 2026) + the register's block
    o.append(("**The seventeen architectures, one by one.** Each subsection below is the argument of one architecture in six parts — the idea, what it needs, where it stands in the register, its exceptions and borrowings, the next test, and what the builders themselves say about it, in their own dated words — followed by the register's own block: the machines on the architecture grouped by organisation, and every cell that falls outside the architecture's slots (an alternate borrowed from another architecture, an Atlas gap, or `undisclosed` where the architecture expects a technology). The short name in the heading is the nickname the map's chips use.\n\n" if en else
              ("**Семнадцать архитектур, одна за другой.** Каждый подраздел ниже — аргумент одной архитектуры в шести частях: идея, что ей нужно, где она стоит по реестру, её исключения и заимствования, следующая проверка и что говорят о ней сами строители, их датированными словами — и за ним блок реестра: машины архитектуры по организациям и каждая ячейка вне слотов архитектуры (альтернатива, заимствованная у другой архитектуры, пробел Атласа или `undisclosed` там, где архитектура ожидает технологию). Короткое имя в заголовке — прозвище, которым пользуются чипы карты.\n\n" if L == 'ru' else
               "**שבע-עשרה הארכיטקטורות, אחת אחת.** כל תת-סעיף להלן הוא הטיעון של ארכיטקטורה אחת בשישה חלקים — הרעיון, מה היא צריכה, היכן היא עומדת במרשם, החריגים וההשאלות שלה, המבחן הבא, ומה אומרים עליה הבונים עצמם, במילותיהם המתוארכות — ואחריו הקטע של המרשם עצמו: המכונות של הארכיטקטורה מקובצות לפי ארגון, וכל תא שנמצא מחוץ למשבצות הארכיטקטורה (טכנולוגיה חלופית שנלקחה מארכיטקטורה אחרת, פער אטלס, או `undisclosed` במקום שבו הארכיטקטורה מצפה לטכנולוגיה). השם הקצר בכותרת הוא הכינוי שבו משתמשות התוויות של המפה.\n\n")))
    LAYNAME = {str(l['n']): l for l in G['layers']}
    for k, p in enumerate(G['paths'], 1):
        pid = p['id']; pm = [m for m in MS if m['map_path'] == pid]
        short = (p.get('short') or {}).get(L) or p.get(L, p['en'])
        H(f"#### 8.3.{k} {short} — {p.get(L, p['en'])} (`{pid}`)")
        pf = os.path.join(ROOT, 'report', 'paths', f'{pid}.{L}.md')
        if not os.path.exists(pf) and not en: pf = os.path.join(ROOT, 'report', 'paths', f'{pid}.en.md')
        if os.path.exists(pf):
            prose = open(pf, encoding='utf-8').read().strip()
            if '[@' in prose: raise SystemExit(f'report/paths/{pid}: unresolved citation placeholder — run build/paths_import.py')
            o.append(prose + "\n\n")
        else:
            o.append(("*(narrative pending)*\n\n" if en else ("*(текст готовится)*\n\n" if L == 'ru' else "*(הטקסט בהכנה)*\n\n")))
        # the register's block
        slots = {str(kk): set(v) for kk, v in p['slots'].items()}
        byorg = {}
        for m in sorted(pm, key=lambda m: (m['org'], -(m['q'] or 0), m['name'])): byorg.setdefault(m['org'], []).append(m)
        def mtag(m):
            sc = t(L, STATN.get(m['sc'], (m['sc'].lower(), m['sc'].lower(), m['sc'].lower())))
            q = f", {fmt_n(m['q'])}" if m['q'] else ''
            return f"{mdcell(m['name'])} ({sc}{q})"
        def olink(org, ms_):
            sl = _org_slug(ms_[0]) if ms_ else None
            return f"[**{mdcell(org)}**](organisation/{sl}.html)" if sl else f"**{mdcell(org)}**"
        orgs = '; '.join(olink(org, ms_) + " — " + ', '.join(mtag(m) for m in ms_) for org, ms_ in sorted(byorg.items(), key=lambda kv: (-len(kv[1]), kv[0])))
        ndev = sum(1 for m in pm if m['device']); ngate = sum(1 for m in pm if m['gatedev'])
        o.append((f"**Machines of this architecture (register: {len(pm)}, of them {ndev} devices, {ngate} gate-capable).** {orgs}.\n\n" if en else
                  (f"**Машины этой архитектуры (реестр: {len(pm)}, из них {ndev} устройств, {ngate} с вентилями).** {orgs}.\n\n" if L == 'ru' else
                   f"**המכונות של ארכיטקטורה זו (במרשם: {len(pm)}, מהן {ndev} התקנים, {ngate} בעלי שערים).** {orgs}.\n\n")))
        exc = []
        for m in pm:
            for ln, cells in sorted(m['layers'].items(), key=lambda kv: int(kv[0])):
                for c in cells:
                    stt = c.get('state', 'station'); n = c['node']
                    if stt == 'station' and n not in slots.get(ln, set()):
                        exc.append(f"{mdcell(m['name'])}: L{ln} {nm(n)} (`{n}`, " + t(L, ('alternate borrowed from another architecture', 'альтернатива из другой архитектуры', 'חלופית שנלקחה מארכיטקטורה אחרת') if c['role'] != 'primary' else ('primary off the architecture\'s slots', 'основная вне слотов архитектуры', 'ראשית מחוץ למשבצות הארכיטקטורה')) + ")")
                    elif stt == 'gap':
                        exc.append(f"{mdcell(m['name'])}: L{ln} `{n}` (" + t(L, ('Atlas gap', 'пробел Атласа', 'פער אטלס')) + (f" — {mdcell(c.get('summary', ''))[:90]}" if c.get('summary') else '') + ")")
                    elif stt == 'undisclosed' and slots.get(ln) and c['role'] == 'primary':
                        exc.append(f"{mdcell(m['name'])}: L{ln} " + t(L, ('undisclosed where the architecture expects a technology', 'undisclosed там, где архитектура ожидает технологию', 'undisclosed במקום שבו הארכיטקטורה מצפה לטכנולוגיה')))
        if exc:
            o.append((f"*Cells outside the architecture's slots ({len(exc)}).* " if en else (f"*Ячейки вне слотов архитектуры ({len(exc)}).* " if L == 'ru' else f"*תאים מחוץ למשבצות הארכיטקטורה ({len(exc)}).* ")) + '; '.join(exc) + ".\n\n")
        else:
            o.append(("*Cells outside the architecture's slots:* none — every cell of every machine sits in a slot of the architecture.\n\n" if en else ("*Ячеек вне слотов архитектуры нет* — каждая ячейка каждой машины сидит в слоте архитектуры.\n\n" if L == 'ru' else "*תאים מחוץ למשבצות הארכיטקטורה:* אין — כל תא של כל מכונה נמצא במשבצת של הארכיטקטורה.\n\n")))

    # ---------- 8.4 hypotheses
    nh = len(HYPOTHESES)
    H("### 8.4 " + (f"Trends — {_NW.word('en', nh)} hypotheses tested on the register" if en else (f"Тренды — {_NW.word('ru', nh, 'f')} гипотез, проверенных по реестру" if L == 'ru' else f"מגמות — {_NW.word('he', nh, 'f')} השערות שנבחנו מול המרשם")))
    o.append(("Each hypothesis is a falsifiable statement about the population; the test is the computation named with it, run by the build on the register's current rows, under a rule printed with the test; the verdict is *supported*, *partly supported* or *not supported*, with the sample size. What each verdict rests on, and what would overturn it, is in §8.7. A hypothesis's wording and rule freeze when the edition is stamped as released; a changed claim takes a new number, and an old one is retired, never reworded — so that the verdict history at the end of this section, one row per edition with the register's size beside it, shows how a verdict drifts as the register grows.\n\n" if en else
              ("Каждая гипотеза — фальсифицируемое утверждение о популяции; проверка — вычисление, названное рядом с ней и выполняемое сборкой по текущим строкам реестра по правилу, напечатанному вместе с проверкой; вердикт — *подтверждена*, *подтверждена частично* или *не подтверждена*, с размером выборки. На чём стоит каждый вердикт и что его опрокинуло бы — в §8.7. Формулировка и правило гипотезы замораживаются, когда издание получает штамп выпуска; изменённое утверждение получает новый номер, а старое отзывается, но не переписывается, — чтобы история вердиктов в конце этого раздела, по строке на издание с размером реестра рядом, показывала, как вердикт дрейфует с ростом реестра.\n\n" if L == 'ru' else
               "כל השערה היא טענה הניתנת להפרכה על האוכלוסייה; המבחן הוא החישוב הנקוב לצידה, שתהליך הבנייה מריץ על השורות הנוכחיות של המרשם לפי כלל המודפס יחד עם המבחן; הפסק הוא *נתמכת*, *נתמכת חלקית* או *אינה נתמכת*, יחד עם גודל המדגם. על מה נשען כל פסק, ומה היה הופך אותו, מפורט ב-§8.7. הניסוח והכלל של השערה מוקפאים כאשר המהדורה מקבלת חותמת שחרור; טענה ששונתה מקבלת מספר חדש, והישנה מוצאת משימוש ואינה מנוסחת מחדש לעולם — כך שהיסטוריית הפסקים בסוף סעיף זה, שורה אחת לכל מהדורה ולצידה גודל המרשם, מראה כיצד פסק נסחף ככל שהמרשם גדל.\n\n")))
    o.append(("H7 and H8 — the share of announcements by cohort and the technologies shared between families — are retired: §8.1 describes both as facts of the population, and their past verdicts stay in the verdict history at the end of this section.\n\n" if en else
              ("H7 и H8 — доля анонсов по когортам и технологии, общие для семейств, — сняты: §8.1 описывает и то и другое как факты популяции, а их прежние вердикты остаются в истории вердиктов в конце этого раздела.\n\n" if L == 'ru' else
               "H7 ו-H8 — שיעור ההכרזות לפי עוקבה והטכנולוגיות המשותפות למשפחות — הוצאו משימוש: §8.1 מתאר את שתיהן כעובדות של האוכלוסייה, והפסקים הקודמים שלהן נשארים בהיסטוריית הפסקים בסוף סעיף זה.\n\n")))
    VER = {'yes': ('**supported**', '**подтверждена**', '**נתמכת**'), 'part': ('**partly supported**', '**подтверждена частично**', '**נתמכת חלקית**'), 'no': ('**not supported**', '**не подтверждена**', '**אינה נתמכת**')}
    verdicts = {}

    # H1 — count moved to atoms (all devices vs gate-capable devices)
    gdev = [m for m in dev if m['gatedev']]
    devq = {f: sorted([m['q'] for m in gdev if m['family'] == f and m['q']]) for f in FAM_ORDER}
    allq = {f: sorted([m['q'] for m in dev if m['family'] == f and m['q']]) for f in FAM_ORDER}
    med = {f: median(v) for f, v in devq.items()}; meda = {f: median(v) for f, v in allq.items()}
    bdev = [m for m in dev if m['bench']]
    bigg = {f: max([m for m in bdev if m['family'] == f and m['qg']], key=lambda m: (m['qg'], m['name']), default=None) for f in FAM_ORDER}
    biga = {f: max([m for m in dev if m['family'] == f and m['q']], key=lambda m: (m['q'], m['name']), default=None) for f in FAM_ORDER}
    coh = {}
    for f in ('SC', 'ATOM'):
        by = {}
        for m in gdev:
            if m['family'] == f and m['q'] and m['year']:
                y = min(max(m['year'], 2021), 2026); by.setdefault(y, []).append(m['q'])
        coh[f] = {y: (median(v), len(v)) for y, v in sorted(by.items())}
    r_all = (meda['ATOM'] / meda['SC']) if meda.get('ATOM') and meda.get('SC') else None
    r_gate = (med['ATOM'] / med['SC']) if med.get('ATOM') and med.get('SC') else None
    atom_top_gate = bigg.get('ATOM') and all((bigg[f]['qg'] if bigg.get(f) else 0) <= bigg['ATOM']['qg'] for f in ('SC', 'ION', 'PHOTON', 'SPIN'))
    h1 = 'yes' if r_gate and r_gate > 1 and atom_top_gate else ('part' if (r_gate and r_gate > 1) or atom_top_gate else 'no')
    verdicts['H1'] = h1
    H("**H1 — " + ("Physical qubit count has moved to the atoms; superconducting quantum computers no longer compete on count." if en else ("Число физических кубитов ушло к атомам; сверхпроводниковые квантовые компьютеры больше не соперничают числом." if L == 'ru' else "מספר הקיוביטים הפיזיים עבר אל האטומים; מחשבים קוונטיים של מעגלים מוליכי-על כבר אינם מתחרים במספר.")) + "**")
    o.append((f"*Test.* Median physical qubits per family over all devices and over gate-capable devices ({len(gdev)} of {len(dev)}; analogue simulators, arrays without an entangling gate and single-qubit testbeds excluded); the largest benchmarked device per family ({len(bdev)} devices carry a published gate figure), by usable qubits; cohort medians for the two largest families.\n\n" if en else
              (f"*Проверка.* Медиана физических кубитов по семействам для всех устройств и для устройств с вентилями ({len(gdev)} из {len(dev)}; аналоговые симуляторы, массивы без запутывающего вентиля и однокубитные стенды исключены); крупнейшее устройство с бенчмарком вентиля по семействам ({len(bdev)} устройств имеют опубликованную цифру вентиля), по используемым кубитам; медианы по когортам для двух крупнейших семейств.\n\n" if L == 'ru' else
               f"*מבחן.* חציון הקיוביטים הפיזיים לכל משפחה, על פני כל ההתקנים ועל פני ההתקנים בעלי השערים ({len(gdev)} מתוך {len(dev)}; בלי סימולטורים אנלוגיים, מערכים ללא שער שזירה ומערכי ניסוי של קיוביט יחיד); ההתקן הגדול ביותר עם שער שנמדד בכל משפחה ({len(bdev)} התקנים נושאים נתון שער שפורסם), לפי קיוביטים שמישים; חציוני עוקבות לשתי המשפחות הגדולות ביותר.\n\n")))
    H("**" + ("Machine sizes by family" if en else ("Размеры машин по семействам" if L == 'ru' else "גודלי המכונות לפי משפחה")) + "**")   # the table's title (20261123-2)
    o.append(("| Family | Devices: median qubits (n) | Gate-capable: median qubits (n) | Largest benchmarked device (usable qubits) | Largest device of any kind |" if en else
              ("| Семейство | Устройства: медиана кубитов (n) | С вентилями: медиана кубитов (n) | Крупнейшее устройство с бенчмарком вентиля (используемых кубитов) | Крупнейшее устройство любого рода |" if L == 'ru' else
               "| משפחה | התקנים: חציון קיוביטים (n) | בעלי שערים: חציון קיוביטים (n) | ההתקן הגדול ביותר עם שער שנמדד (קיוביטים שמישים) | ההתקן הגדול ביותר מכל סוג |")) + "\n|---|---|---|---|---|\n")
    for f in ('ATOM', 'SC', 'ION', 'PHOTON', 'SPIN'):
        if not allq[f]: continue
        o.append(f"| {t(L, FAMN[f])} | {fmt_n(meda[f])} ({len(allq[f])}) | {fmt_n(med[f])} ({len(devq[f])}) | " + (f"{mdcell(bigg[f]['name'])} — {fmt_n(bigg[f]['qg'])}" if bigg.get(f) else '—') + " | " + (f"{mdcell(biga[f]['name'])} — {fmt_n(biga[f]['q'])}" if biga.get(f) else '—') + " |\n")
    o.append("\n")
    o.append(((f"*Result.* The atoms lead by ×{r_all:.1f} on all devices and ×{r_gate:.1f} on gate-capable ones. " if r_all and r_gate else "*Result.* ") + "Cohort medians (gate-capable; n in brackets) — " + '; '.join(f"{t(L, FAMN[f])}: " + ', '.join(f"{y} {fmt_n(v[0])} ({v[1]})" for y, v in coh[f].items()) for f in ('SC', 'ATOM')) + f". *Verdict:* {t(L, VER[h1])}. The atoms' lead in count is real among processors and much larger among trap arrays: the thousands-of-qubits machines are arrays that do not yet run an entangling gate, while the largest benchmarked tweezer processor and the largest transmon lattice are within a factor of a few of each other. The cohort medians move with who enters the register in a given year (small first chips from new entrants) more than with the leaders, and are too thin per cohort to carry a trend on their own.\n\n" if en else
              (((f"*Результат.* Атомы впереди в ×{r_all:.1f} по всем устройствам и в ×{r_gate:.1f} по устройствам с вентилями. " if r_all and r_gate else "*Результат.* ") + "Медианы по когортам (с вентилями; n в скобках) — " + '; '.join(f"{t(L, FAMN[f])}: " + ', '.join(f"{y} {fmt_n(v[0])} ({v[1]})" for y, v in coh[f].items()) for f in ('SC', 'ATOM')) + f". *Вердикт:* {t(L, VER[h1])}. Лидерство атомов по числу реально среди процессоров и много больше среди массивов ловушек: машины на тысячи кубитов — это массивы, которые пока не выполняют запутывающий вентиль, тогда как крупнейший пинцетный процессор с бенчмарком вентиля и крупнейшая трансмонная решётка отличаются в считанные разы. Медианы когорт движутся вместе с тем, кто входит в реестр в данном году (малые первые чипы новых участников), а не с лидерами, и слишком тонки по когортам, чтобы нести тренд сами по себе.\n\n") if L == 'ru' else
               ((f"*תוצאה.* האטומים מובילים ביחס של ×{r_all:.1f} בכל ההתקנים וביחס של ×{r_gate:.1f} בהתקנים בעלי השערים. " if r_all and r_gate else "*תוצאה.* ") + "חציוני העוקבות (בעלי שערים; n בסוגריים) — " + '; '.join(f"{t(L, FAMN[f])}: " + ', '.join(f"{y} {fmt_n(v[0])} ({v[1]})" for y, v in coh[f].items()) for f in ('SC', 'ATOM')) + f". *פסק:* {t(L, VER[h1])}. היתרון של האטומים במספר הקיוביטים אמיתי בקרב המעבדים, וגדול בהרבה בקרב מערכי המלכודות: המכונות של אלפי קיוביטים הן מערכים שעדיין אינם מבצעים שער שזירה, ואילו מעבד המלקחיים האופטיים הגדול ביותר עם שער שנמדד וסריג הטרנסמונים הגדול ביותר רחוקים זה מזה פי כמה בלבד. חציוני העוקבות זזים יותר לפי מי שנכנס למרשם בשנה נתונה (שבבים ראשונים וקטנים של שחקנים חדשים) מאשר לפי המובילים, והם דלים מדי בכל עוקבה כדי לשאת מגמה בכוחות עצמם.\n\n"))))

    # H2 — 2Q error converges at the median; the best stays with ions
    errs = {f: sorted([(m['err'], m['name'], claim_mark(m, L)) for m in dev if m['family'] == f and m['err'] is not None and not (m['flags'] & EXCL_ERR_FLAGS)]) for f in FAM_ORDER}
    emed = {f: median([x[0] for x in v]) for f, v in errs.items() if v}
    ebest = {f: v[0] for f, v in errs.items() if v}
    big3 = [f for f in ('SC', 'ION', 'ATOM') if f in emed]
    spread = (max(emed[f] for f in big3) / min(emed[f] for f in big3)) if big3 else None
    bestfam = min(ebest.items(), key=lambda kv: kv[1][0])[0] if ebest else None
    h2 = 'yes' if spread is not None and spread <= 2 and bestfam == 'ION' else ('part' if spread is not None and spread <= 3 else 'no')
    verdicts['H2'] = h2
    H("**H2 — " + ("Two-qubit error is converging across the three large families at the median, while the best single number stays with the ions." if en else ("Двухкубитная ошибка сходится у трёх больших семейств по медиане, а лучшее единичное число остаётся у ионов." if L == 'ru' else "שגיאת השער הדו-קיוביטי מתכנסת בחציון בין שלוש המשפחות הגדולות, ואילו המספר הבודד הטוב ביותר נשאר אצל היונים.")) + "**")
    o.append((f"*Test.* Median and best `err_2q_median` over devices per family, excluding hero-pair numbers, targets and component demonstrations. *Result.* " + '; '.join(f"{t(L, FAMN[f])} median {fmt_e(emed[f])}, best {fmt_e(ebest[f][0])} ({mdcell(ebest[f][1])}){ebest[f][2]}, n = {len(errs[f])}" for f in FAM_ORDER if f in emed) + f". The spread of the three large medians is ×{spread:.1f}. *Verdict:* {t(L, VER[h2])}. A convergence of medians with a persistent gap at the best is what one expects when the median is set by the many second-tier machines and the best by a few labs that have run the same platform for a decade. The verdict describes one snapshot of the register; whether the medians keep converging is a question for the next edition's cohorts, not for this one.\n\n" if en else
              (f"*Проверка.* Медиана и лучшее значение `err_2q_median` по устройствам каждого семейства, исключая рекордные пары, цели и демонстрации компонентов. *Результат.* " + '; '.join(f"{t(L, FAMN[f])}: медиана {fmt_e(emed[f])}, лучшее {fmt_e(ebest[f][0])} ({mdcell(ebest[f][1])}){ebest[f][2]}, n = {len(errs[f])}" for f in FAM_ORDER if f in emed) + f". Разброс трёх больших медиан — ×{spread:.1f}. *Вердикт:* {t(L, VER[h2])}. Сходимость медиан при сохраняющемся разрыве в лучших значениях — то, чего ждёшь, когда медиану задают многочисленные машины второго ряда, а лучшее — несколько лабораторий, десятилетие работающих на одной платформе. Вердикт описывает один снимок реестра; сходятся ли медианы дальше — вопрос к когортам следующего издания, а не к этому.\n\n" if L == 'ru' else
               f"*מבחן.* החציון והערך הטוב ביותר של `err_2q_median` על פני ההתקנים בכל משפחה, בלי ערכי זוגות שיא, מטרות והדגמות של רכיבים. *תוצאה.* " + '; '.join(f"{t(L, FAMN[f])}: חציון {fmt_e(emed[f])}, הטוב ביותר {fmt_e(ebest[f][0])} ({mdcell(ebest[f][1])}){ebest[f][2]}, n = {len(errs[f])}" for f in FAM_ORDER if f in emed) + f". הפיזור בין שלושת החציונים הגדולים הוא ×{spread:.1f}. *פסק:* {t(L, VER[h2])}. התכנסות של החציונים לצד פער מתמשך בערכים הטובים ביותר היא מה שמצופה כאשר את החציון קובעות המכונות הרבות מהשורה השנייה, ואת הערך הטוב ביותר — מעבדות ספורות שמפעילות את אותה פלטפורמה כבר עשור. הפסק מתאר תמונת מצב אחת של המרשם; השאלה אם החציונים ימשיכו להתכנס שייכת לעוקבות של המהדורה הבאה, לא לזו.\n\n")))

    # H2, the comparability classes (WP2; the editor's decision D4 of 8 Oct 2026): data/register/machine-2q-classes.csv tags every
    # two-qubit figure with its protocol, scope, statistic and conditioning. The hypothesis's rule above is frozen with the edition
    # (§8.4's doctrine: a changed claim takes a new number); this paragraph says what the classes allow — the restated claim is the
    # next edition's. Strict class: a named protocol (P-avg / P-proc), measured simultaneously, in a layer or in a code cycle,
    # unconditioned, confidence high or medium, a ranked number in the register; "with isolated pairs" admits S-iso figures too.
    try:
        import csv as _csv
        _cls = {r['machine_id']: r for r in _csv.DictReader(open(os.path.join(ROOT, 'data', 'register', 'machine-2q-classes.csv'), encoding='utf-8'))}
    except FileNotFoundError:
        _cls = {}
    _devids = {m['id'] for m in dev if m['err'] is not None and not (m['flags'] & EXCL_ERR_FLAGS)}
    _ns = {f: 0 for f in FAM_ORDER}; _ni = {f: 0 for f in FAM_ORDER}; _nu = {f: 0 for f in FAM_ORDER}; _nsur = 0
    for _mid, _r in _cls.items():
        if _mid not in _devids: continue
        _f = next((m['family'] for m in dev if m['id'] == _mid), None)
        if _f not in _ns: continue
        _ok = _r['err_2q_protocol'] in ('P-avg', 'P-proc') and _r['err_2q_cond'].startswith('C-none') and _r['confidence'] in ('high', 'medium')
        if not _ok: _nsur += 1; continue
        if _r['err_2q_scope'] in ('S-sim', 'S-layer', 'S-cycle'): _ns[_f] += 1
        elif _r['err_2q_scope'] == 'S-iso': _ni[_f] += 1
        else: _nu[_f] += 1   # a named protocol whose scope the class table does not record (review R4, 28 Dec 2026: until then counted with the isolated pairs)
    _enough = [f for f in ('SC', 'ION', 'ATOM') if _ns[f] >= 5]
    _nosc = t(L, ('scope not recorded', 'охват не записан', 'ההיקף לא נרשם'))
    # the figures no class admits, counted over the class table's own rows: until 28 Dec 2026 the sentence named the register's figures and
    # counted the ranked ones, which read «0 of the register's figures are surrogates» once the surrogates had left the ranking (17 Dec 2026)
    _fig = [_r for _r in _cls.values() if _r['err_2q_protocol']]   # a row without a protocol holds no two-qubit figure (a single-qubit, SPAM or squeezing value once sat in the column)
    _nall = len(_fig)
    _nfail = sum(1 for _r in _fig if not (_r['err_2q_protocol'] in ('P-avg', 'P-proc') and _r['err_2q_cond'].startswith('C-none') and _r['confidence'] in ('high', 'medium')))
    import numwords as _NW2
    _sur = (f"The class table holds {_nall} two-qubit figures; {_nfail} of them are surrogates or conditioned values — vendor dashboards, statements, Bell-state fidelities, post-selected or single-pair values — that no class admits, and " + ("none of them is ranked. " if not _nsur else f"{_nsur} of them are ranked. "),
            f"В таблице классов {_nall} {_NW2.ru_form(_nall, ('двухкубитная цифра', 'двухкубитные цифры', 'двухкубитных цифр'))}; {_nfail} из них — суррогаты или обусловленные значения (панели вендоров, заявления, точности белловских состояний, постселектированные и однопарные значения), которых не допускает ни один класс, и " + ("ни одна из них не ранжирована. " if not _nsur else f"ранжированных среди них: {_nsur}. "),
            f"בטבלת המחלקות {_nall} נתוני שגיאת שער דו-קיוביטי; {_nfail} מהם הם תחליפים או ערכים מותנים — לוחות מחוונים של ספקים, הצהרות, נאמנויות של מצבי בל, ערכים בבחירה בדיעבד או של זוג יחיד — שאף מחלקה אינה מקבלת, ו" + ("אף אחד מהם אינו מדורג. " if not _nsur else f"-{_nsur} מהם מדורגים. "))
    def _nn(f): return f"{_ns[f]} ({_ns[f] + _ni[f]}" + (f"; {_nosc}: {_nu[f]}" if _nu[f] else '') + ")"
    o.append((f"*Comparability classes.* Read in its own class — protocol, scope, statistic, conditioning (the register's class table) — a two-qubit figure compares only with figures of the same class. Devices with a class-consistent figure (a named protocol, measured simultaneously, in a layer or in a code cycle, unconditioned; in brackets: with isolated-pair figures admitted, and apart the devices whose figure names its protocol while the class table records no scope for it): " + '; '.join(f"{t(L, FAMN[f])} {_nn(f)}" for f in FAM_ORDER) + ". " + _sur[0] + (f"Only {' and '.join(t(L, FAMN[f]) for f in _enough)} reach five such devices, so the comparison this hypothesis makes is not testable at a class-consistent resolution; the verdict above rests on the register's mixed figures, as the frozen rule prescribes, and the class-restricted claim is the next edition's hypothesis.\n\n" if len(_enough) < 2 else "Two or more families reach five such devices; the class-restricted comparison is the next edition's hypothesis.\n\n")) if en else
              ((f"*Классы сравнимости.* Прочитанная в своём классе — протокол, охват, статистика, обусловленность (таблица классов реестра) — двухкубитная цифра сравнима лишь с цифрами того же класса. Устройства с цифрой одного класса (именованный протокол, измерение одновременно, слоем или в цикле кода, без отбора; в скобках — с допуском изолированных пар, и отдельно устройства, у чьей цифры протокол назван, а охват в таблице классов не записан): " + '; '.join(f"{t(L, FAMN[f])} {_nn(f)}" for f in FAM_ORDER) + ". " + _sur[1] + (f"Пяти таких устройств достигает только {' и '.join(t(L, FAMN[f]) for f in _enough)}, поэтому сравнение, которое делает эта гипотеза, непроверяемо при согласованном по классам разрешении; вердикт выше опирается на смешанные цифры реестра, как предписывает замороженное правило, а утверждение с ограничением по классам — гипотеза следующего издания.\n\n" if len(_enough) < 2 else "Пяти таких устройств достигают два семейства и более; сравнение с ограничением по классам — гипотеза следующего издания.\n\n")) if L == 'ru' else
               (f"*מחלקות השוואה.* כשקוראים אותה במחלקתה — פרוטוקול, היקף, סטטיסטיקה, התניה (טבלת המחלקות של המרשם) — נתון שגיאת שער דו-קיוביטי ניתן להשוואה רק עם נתונים מאותה מחלקה. התקנים עם נתון עקבי-מחלקה (פרוטוקול שנקרא בשמו, מדידה בו-זמנית, בשכבה או במחזור קוד, ללא התניה; בסוגריים: בהוספת נתוני זוגות מבודדים, ובנפרד ההתקנים שהנתון שלהם נוקב בפרוטוקול אך טבלת המחלקות אינה רושמת לו היקף): " + '; '.join(f"{t(L, FAMN[f])} {_nn(f)}" for f in FAM_ORDER) + ". " + _sur[2] + (f"רק {' ו'.join(t(L, FAMN[f]) for f in _enough)} מגיעה לחמישה התקנים כאלה, ולכן ההשוואה שהשערה זו עורכת אינה ניתנת לבדיקה ברזולוציה עקבית-מחלקה; הפסק שלמעלה נשען על הנתונים המעורבים של המרשם, כפי שהכלל הקפוא קובע, והטענה המוגבלת למחלקה היא השערת המהדורה הבאה.\n\n" if len(_enough) < 2 else "שתי משפחות או יותר מגיעות לחמישה התקנים כאלה; ההשוואה המוגבלת למחלקה היא השערת המהדורה הבאה.\n\n"))))

    # H2, sensitivity (review R3, finding Q12; 16 Dec 2026): the frozen rule re-run with one device left out at a time. The verdict
    # above is not touched; the paragraph prints how many single omissions change it and which, so that a reader sees on how few
    # figures the medians rest. A group is the omissions that give the same verdict at the same spread (to one decimal).
    def _h2_rule(e):
        md = {f: median([x[0] for x in v]) for f, v in e.items() if v}
        b3 = [f for f in ('SC', 'ION', 'ATOM') if f in md]
        if len(b3) < 2: return None, None
        sp = max(md[f] for f in b3) / min(md[f] for f in b3)
        bf = min(((f, v[0]) for f, v in e.items() if v), key=lambda kv: kv[1][0])[0]
        return sp, ('yes' if sp <= 2 and bf == 'ION' else ('part' if sp <= 3 else 'no'))
    _loo = []
    for _f in big3:
        for _i, _x in enumerate(errs[_f]):
            _e = dict(errs); _e[_f] = errs[_f][:_i] + errs[_f][_i + 1:]
            _sp, _v = _h2_rule(_e)
            if _sp is not None: _loo.append((_x[1], _sp, _v))
    if _loo and spread is not None:
        assert _h2_rule(errs) == (spread, h2), 'the sensitivity paragraph re-runs the rule of H2; the two must agree'
        _flip = [x for x in _loo if x[2] != h2]
        _grp = {}
        for _nm, _sp, _v in _flip: _grp.setdefault((_v, '%.1f' % _sp), []).append(mdcell(_nm))
        _or = ' or ' if en else (' или ' if L == 'ru' else ' או ')
        _wo = 'without' if en else ('без' if L == 'ru' else 'ללא')
        def _names(ns): return ns[0] if len(ns) == 1 else ', '.join(ns[:-1]) + _or + ns[-1]
        _groups = '; '.join(f"{t(L, VER[v])} (×{sp}) {_wo} {_names(ns)}" for (v, sp), ns in _grp.items())
        _lo = min(x[1] for x in _loo); _hi = max(x[1] for x in _loo)
        _behind = '; '.join(f"{t(L, FAMN[f])} {len(errs[f])}" for f in big3)
        o.append((f"*Sensitivity.* Devices behind the three large medians: {_behind}. With one device left out at a time, the spread ranges from ×{_lo:.1f} to ×{_hi:.1f}" + (f", and {len(_flip)} of the {len(_loo)} single omissions change the verdict: {_groups}. " if _flip else "; no single omission changes the verdict. ") + "The verdict above is the frozen rule applied to the register as it stands; it describes this set of devices, and a family with a handful of ranked figures can move it with a single one.\n\n") if en else
                 ((f"*Чувствительность.* Устройств за тремя большими медианами: {_behind}. Если убирать по одному устройству, разброс меняется от ×{_lo:.1f} до ×{_hi:.1f}" + (f", и {len(_flip)} из {len(_loo)} таких исключений меняют вердикт: {_groups}. " if _flip else "; ни одно такое исключение не меняет вердикт. ") + "Вердикт выше — замороженное правило, применённое к реестру как он есть; он описывает этот набор устройств, и семейство с несколькими ранжированными цифрами способно сдвинуть его одной из них.\n\n") if L == 'ru' else
                  (f"*רגישות.* מספר ההתקנים שמאחורי שלושת החציונים הגדולים: {_behind}. כשמשמיטים התקן אחד בכל פעם, הפיזור נע בין ×{_lo:.1f} ל-×{_hi:.1f}" + (f", ו-{len(_flip)} מתוך {len(_loo)} ההשמטות הבודדות משנות את הפסק: {_groups}. " if _flip else "; אף השמטה בודדת אינה משנה את הפסק. ") + "הפסק שלמעלה הוא הכלל הקפוא כפי שהוא חל על המרשם במצבו הנוכחי; הוא מתאר את קבוצת ההתקנים הזו, ומשפחה שיש לה קומץ נתונים מדורגים יכולה להזיז אותו באמצעות אחד מהם.\n\n")))

    # Figure 8.1 — count against error (build/fig81.py), placed after H1 and H2, which it illustrates
    try:
        import fig81
        o.append(fig81.build(L)[0] + "\n")
    except Exception as e:   # the figure is an illustration; a failure here must not take the chapter down
        o.append(("*(Figure 8.1 could not be generated: %s)*\n\n" % e))
    # H3 — control stays external
    integ = [m for m in MS if m['cc'] == 'integrated']; cryo = [m for m in MS if m['cryo']]
    cc_f = {f: sum(1 for m in integ if m['family'] == f) for f in FAM_ORDER}
    big_sc_cryo = [m for m in dev if m['family'] == 'SC' and m['cryo'] and (m['q'] or 0) >= 100 and 'demo' not in (m['profile'].get('control_placement') or '').lower()]
    # 29 Dec 2026 (review R4, REG-011): `integ` counts the field's values over all rows, announced and planned machines included. Printed beside it in the
    # result: the values on devices; among them the ones that name a demonstration or a plan in the value itself; and the ion traps' `on-chip microwave`,
    # which places the electrodes and says nothing of where the drive is generated. A breakdown for the reader only: the rule and the verdict below do not use it.
    integ_dev = [m for m in integ if m['device']]
    integ_qual = [m for m in integ_dev if re.search(r'plan|demo', m['profile'].get('control_placement') or '', re.I)]
    integ_mw = [m for m in integ_dev if m not in integ_qual and m['family'] == 'ION' and 'on-chip microwave' in (m['profile'].get('control_placement') or '').lower()]
    def _named(m):   # the organisation precedes a name that does not carry it (Diraq's «foundry 8-qubit array»)
        o = (m.get('org') or '').split()
        return m['name'] if not o or o[0].lower() in m['name'].lower() else m['org'] + ', ' + m['name']
    integ_qual_names = (' (' + '; '.join(mdcell(_named(m)) for m in sorted(integ_qual, key=lambda m: m['name'])) + ')') if integ_qual else ''
    CRYO_FAMS = ('SC', 'SPIN', 'TOPO', 'ANNEAL')   # families whose machines live in a cryostat: the only ones where 'control outside the cryostat' is a constraint (roundtable, 28 Sep 2026)
    cryo_ms = [m for m in MS if m['family'] in CRYO_FAMS]
    ext = sum(1 for m in cryo_ms if m['cc'] in ('room', 'optics'))
    FIG.update(N=N, CTRL_EXT=ext, CTRL_CRYO_N=len(cryo_ms), CTRL_INTEG=len(integ))
    h3 = 'yes' if len(integ) <= N * 0.2 and not big_sc_cryo else ('part' if len(integ) <= N * 0.3 else 'no')
    verdicts['H3'] = h3
    H("**H3 — " + ("Control stays external: integrated control is a minority confined to spins, annealers and a few traps; no superconducting device of 100 qubits or more generates its microwave drive inside the cryostat — 4 K cryo-CMOS flux bias has run in hybrid with room-temperature rf on 156 qubits (Heron r2, Mar 2026)." if en else ("Управление остаётся внешним: интегрированное управление — меньшинство, ограниченное спинами, отжигом и несколькими ловушками; ни одно сверхпроводниковое устройство от 100 кубитов не формирует СВЧ-сигналы внутри криостата — смещение потока от крио-КМОП при 4 K работало в гибриде с комнатным СВЧ на 156 кубитах (Heron r2, март 2026)." if L == 'ru' else "הבקרה נשארת חיצונית: בקרה משולבת היא מיעוט המוגבל לספינים, למחשבי הרפיה ולמלכודות ספורות; אף התקן מוליך-על של 100 קיוביטים ומעלה אינו מייצר את אותות המיקרוגל שלו בתוך הקריוסטט — הטיית שטף ב-cryo-CMOS בטמפרטורה של 4 K פעלה במצב היברידי עם RF בטמפרטורת החדר על 156 קיוביטים (Heron r2, מרץ 2026).")) + "**")
    o.append((f"*Test.* The register's `control_placement` classified as room-temperature electronics, optics, integrated (on-chip microwave, cryo-CMOS, SFQ, flux DACs, 4 K) or undisclosed; the integrated class by family; superconducting devices ≥ 100 qubits with cryogenic control that is not a demo. *Result.* External {ext} of the {len(cryo_ms)} machines of the cryogenic families (superconducting, spin, topological, annealing); integrated {len(integ)} (" + ', '.join(f"{t(L, FAMN[f])} {cc_f[f]}" for f in FAM_ORDER if cc_f[f]) + f"), of which cryogenic {len(cryo)}; superconducting devices ≥ 100 qubits with non-demo cryogenic control: {len(big_sc_cryo)}. The integrated count is taken over the field's values in all rows of the register, announced and planned machines included. On devices: {len(integ_dev)} of the {len(integ)} values; of those, with a demonstration or a plan named in the value itself: {len(integ_qual)}{integ_qual_names}; with the `on-chip microwave` of ion traps, a value that places the microwave electrodes on the trap chip and does not say where the drive is generated: {len(integ_mw)}. *Verdict:* {t(L, VER[h3])}. The attribute the map treats as the slow-moving one (§7.2: control placement) moves slowly in the register too: the integrated class is where the physics forces it — flux DACs on annealers, CMOS next to CMOS spins, microwave electrodes in surface traps — and a plan elsewhere.\n\n" if en else
              (f"*Проверка.* Поле реестра `control_placement`, классифицированное как электроника при комнатной температуре, оптика, интегрированное (микроволны на чипе, крио-КМОП, БОК-логика, потоковые ЦАП, 4 K) или не раскрыто; интегрированный класс по семействам; сверхпроводниковые устройства ≥ 100 кубитов с криогенным управлением не в статусе демонстрации. *Результат.* Внешнее {ext} из {len(cryo_ms)} машин криогенных семейств (сверхпроводники, спины, топологические, отжиг); интегрированное {len(integ)} (" + ', '.join(f"{t(L, FAMN[f])} {cc_f[f]}" for f in FAM_ORDER if cc_f[f]) + f"), из них криогенное {len(cryo)}; сверхпроводниковых устройств ≥ 100 кубитов с криогенным управлением не в статусе демонстрации: {len(big_sc_cryo)}. Интегрированное управление здесь считается по значениям поля во всех строках реестра, включая объявленные и запланированные машины. На устройствах: {len(integ_dev)} из {len(integ)} значений; из них с демонстрацией или планом, названными в самом значении: {len(integ_qual)}{integ_qual_names}; со значением `on-chip microwave` у ионных ловушек, которое помещает микроволновые электроды на чип ловушки и не говорит, где формируется сигнал: {len(integ_mw)}. *Вердикт:* {t(L, VER[h3])}. Атрибут, который карта считает медленно меняющимся (§7.2: размещение управления), медленно меняется и в реестре: интегрированный класс есть там, где его вынуждает физика — потоковые ЦАП у отжига, КМОП рядом с КМОП-спинами, микроволновые электроды в планарных ловушках, — а в остальном это план.\n\n" if L == 'ru' else
               f"*מבחן.* השדה `control_placement` במרשם, בסיווג: אלקטרוניקה בטמפרטורת החדר, אופטיקה, משולבת (מיקרוגל על השבב, cryo-CMOS, SFQ, ממירי DAC לשטף, 4 K) או לא נחשפה; המחלקה המשולבת לפי משפחה; התקנים מוליכי-על של ≥ 100 קיוביטים עם בקרה קריוגנית שאינה הדגמה. *תוצאה.* בקרה חיצונית: {ext} מתוך {len(cryo_ms)} המכונות של המשפחות הקריוגניות (מעגלים מוליכי-על, ספינים, טופולוגי, הרפיה); בקרה משולבת: {len(integ)} (" + ', '.join(f"{t(L, FAMN[f])} {cc_f[f]}" for f in FAM_ORDER if cc_f[f]) + f"), מהן קריוגנית: {len(cryo)}; התקנים מוליכי-על של ≥ 100 קיוביטים עם בקרה קריוגנית שאינה הדגמה: {len(big_sc_cryo)}. הבקרה המשולבת נספרת כאן לפי ערכי השדה בכל שורות המרשם, לרבות מכונות שהוכרזו או מתוכננות. על התקנים: {len(integ_dev)} מתוך {len(integ)} הערכים; מהם, עם הדגמה או תוכנית הנקובות בערך עצמו: {len(integ_qual)}{integ_qual_names}; עם הערך `on-chip microwave` של מלכודות יונים, הממקם את אלקטרודות המיקרוגל על שבב המלכודת ואינו אומר היכן נוצר האות: {len(integ_mw)}. *פסק:* {t(L, VER[h3])}. התכונה שהמפה רואה בה את האיטית להשתנות (§7.2: מיקום הבקרה) משתנה לאט גם במרשם: המחלקה המשולבת קיימת היכן שהפיזיקה כופה אותה — ממירי DAC לשטף במחשבי הרפיה, CMOS לצד ספינים ב-CMOS, אלקטרודות מיקרוגל במלכודות משטח — ובמקומות אחרים היא תוכנית.\n\n")))

    # H4 — QEC on hardware becomes the entry ticket
    codem = [m for m in MS if m['has_code']]
    codem_dev = [m for m in codem if m['device'] and m['ran_code']]   # a code was run on the device (16 Dec 2026, review R3-Q01: until then every device with a code row, designations included)
    codem_devplan = [m for m in codem if m['device'] and not m['ran_code']]   # a built device whose code rows are designations only
    codem_ap = [m for m in codem if m['sc'] in ('ANNOUNCED', 'PLANNED')]   # named in a roadmap (8 Oct 2026: was every non-device row, components and `other` included)
    codem_rest = len(codem) - len(codem_dev) - len(codem_devplan) - len(codem_ap)   # component demonstrations, built rows flagged as a target, status `other`
    cohc, cohr, cohd = {}, {}, {}   # by cohort: machines that list a code (the hypothesis's test as frozen with the edition); machines on which one was run; the same among the cohort's built devices (review R4, 28 Dec 2026)
    for m in MS:
        if m['year'] and 2023 <= m['year'] <= 2026:
            a = cohc.setdefault(m['year'], [0, 0]); a[1] += 1; a[0] += m['has_code']
            b = cohr.setdefault(m['year'], [0, 0]); b[1] += 1; b[0] += m['ran_code']
            if m['device']:
                d = cohd.setdefault(m['year'], [0, 0]); d[1] += 1; d[0] += m['ran_code']
    inloop = [m for m in MS if m['dc'] == 'in-loop']           # feed-forward: the decoder's output acts inside the run (register field decoder_mode, 2 Oct 2026)
    thru = [m for m in MS if m['dc'] == 'throughput']           # a decoder that keeps up with the syndrome stream but feeds nothing back (Willow)
    shares = [c[0] / c[1] for y, c in sorted(cohc.items())]
    rises = bool(shares) and shares[-1] > shares[0]                    # the last cohort's share above the first
    mono = bool(shares) and all(b >= a for a, b in zip(shares, shares[1:]))
    h4 = 'yes' if mono and len(inloop) >= 10 else ('part' if rises or len(inloop) >= 5 else 'no')
    shares_run = [c[0] / c[1] for y, c in sorted(cohr.items())]
    rises_run = bool(shares_run) and shares_run[-1] > shares_run[0]
    FIG.update(CODE_LIST=len(codem), CODE_RUN=len(codem_dev), CODE_DEVPLAN=len(codem_devplan), CODE_ROADMAP=len(codem_ap), CODE_OTHER=codem_rest, INLOOP=len(inloop))
    run_rel = 0 if not shares_run else (1 if rises_run else (-1 if shares_run[-1] < shares_run[0] else 0))   # the last cohort's run share against the first's
    # the same comparison among the cohort's built devices: the run series above divides by every register row of the cohort, announced
    # and planned machines included, on which no code can have been run (review R4, finding REG-009; the frozen rule reads neither series)
    shares_dev = [c[0] / c[1] for y, c in sorted(cohd.items()) if c[1]]
    dev_rel = 0 if len(shares_dev) < 2 else (1 if shares_dev[-1] > shares_dev[0] else (-1 if shares_dev[-1] < shares_dev[0] else 0))
    _rel = ({1: "above the first's", 0: "equal to the first's", -1: "below the first's"},
            {1: "выше, чем у первой", 0: "равна доле первой", -1: "ниже, чем у первой"},
            {1: "גבוה מזה שבראשונה", 0: "שווה לזה שבראשונה", -1: "נמוך מזה שבראשונה"})
    run_txt = ("; counted only by codes that were run, the last cohort's share is " + _rel[0][run_rel] + (", among the cohort's register rows and among its built devices alike" if dev_rel == run_rel else f" among the cohort's register rows and {_rel[0][dev_rel]} among its built devices"),
               "; если считать только запущенные коды, доля последней когорты " + _rel[1][run_rel] + (", как среди строк реестра, так и среди построенных устройств" if dev_rel == run_rel else f" среди строк реестра и {_rel[1][dev_rel]} среди построенных устройств"),
               "; בספירה של קודים שהורצו בלבד, השיעור בעוקבה האחרונה " + _rel[2][run_rel] + (", הן בקרב שורות המרשם של העוקבה והן בקרב ההתקנים הבנויים שלה" if dev_rel == run_rel else f" בקרב שורות המרשם של העוקבה ו{_rel[2][dev_rel]} בקרב ההתקנים הבנויים שלה"))
    run_series = ', '.join(f"{y} {pct(c[0], c[1])} ({c[0]}/{c[1]})" for y, c in sorted(cohr.items()))
    run_series_dev = ', '.join(f"{y} {pct(c[0], c[1])} ({c[0]}/{c[1]})" for y, c in sorted(cohd.items()))
    share_txt = (("The share rises but not monotonically" if rises else "The cohort shares do not rise — the last cohort's share is below the first"), ("Доля растёт, но не монотонно" if rises else "Доля по когортам не растёт — у последней когорты она ниже, чем у первой"), ("השיעור עולה, אך לא באופן מונוטוני" if rises else "השיעורים לפי עוקבה אינם עולים — השיעור בעוקבה האחרונה נמוך מזה שבראשונה"))
    verdicts['H4'] = h4
    H("**H4 — " + ("Running a code on the hardware is becoming the entry ticket: the share of new machines that have done so rises by cohort, and closed-loop decoding follows." if en else ("Запуск кода на железе становится входным билетом: доля новых машин, которые это сделали, растёт по когортам, и замкнутое декодирование следует за ней." if L == 'ru' else "הרצת קוד על החומרה הופכת לכרטיס הכניסה: שיעור המכונות החדשות שעשו זאת עולה מעוקבה לעוקבה, והפענוח בלולאה סגורה בא בעקבותיו.")) + "**")
    o.append((f"*Test.* Machines with at least one code in the register's code table, by cohort 2023–2026; machines whose decoding is in the loop. *Rule.* Supported if the cohort share rises monotonically and ten or more machines decode in the loop; partly if the last cohort's share is above the first's, or five or more machines decode in the loop. *Result.* {len(codem)} of {N} machines list a code — {len(codem_dev)} of them devices that have run one, {len(codem_devplan)} built devices whose builder names a code that has not been run on them, {len(codem_ap)} announced or planned machines whose roadmap names one, {codem_rest} component demonstrations or rows of status other (" + ', '.join(f"{t(L, FAMN[f])} {sum(1 for m in codem if m['family']==f)}" for f in FAM_ORDER if any(m['family']==f for m in codem)) + "); share by cohort " + ', '.join(f"{y} {pct(c[0], c[1])} ({c[0]}/{c[1]})" for y, c in sorted(cohc.items())) + f"; share of the cohort's register rows on which a code was run {run_series}, and of its built devices {run_series_dev}; decoding in the loop (the decoder's result acts inside the run): {len(inloop)} (" + ', '.join(mdcell(m['name']) for m in sorted(inloop, key=lambda m: m['name'])) + ")" + (f"; real-time throughput without feedback, not counted as a closed loop: {len(thru)} (" + ', '.join(mdcell(m['name']) for m in sorted(thru, key=lambda m: m['name'])) + ")" if thru else '') + f". *Verdict:* {t(L, VER[h4])}. {share_txt[0]}{run_txt[0]}, and the loop is closed on a handful of machines: the entry ticket is a code *demonstration*, not yet a decoder in the cycle.\n\n" if en else
              (f"*Проверка.* Машины хотя бы с одним кодом в таблице кодов реестра, по когортам 2023–2026; машины, у которых декодирование замкнуто в цикле. *Правило.* Подтверждено, если доля по когортам растёт монотонно и не менее десяти машин декодируют в цикле; частично — если доля последней когорты выше первой или не менее пяти машин декодируют в цикле. *Результат.* {len(codem)} из {N} машин указывают код — {len(codem_dev)} из них устройства, на которых код запускали, {len(codem_devplan)} — построенные устройства, для которых код назван создателем, но не запускался, {len(codem_ap)} — анонсированные или планируемые машины, чья дорожная карта его называет, {codem_rest} — демонстрации компонентов или строки со статусом «прочее» (" + ', '.join(f"{t(L, FAMN[f])} {sum(1 for m in codem if m['family']==f)}" for f in FAM_ORDER if any(m['family']==f for m in codem)) + "); доля по когортам " + ', '.join(f"{y} {pct(c[0], c[1])} ({c[0]}/{c[1]})" for y, c in sorted(cohc.items())) + f"; доля строк реестра в когорте, на которых код запускали, {run_series}, а среди построенных устройств когорты {run_series_dev}; декодирование в цикле (результат декодера действует внутри прогона): {len(inloop)} (" + ', '.join(mdcell(m['name']) for m in sorted(inloop, key=lambda m: m['name'])) + ")" + (f"; декодер в реальном времени без обратной связи, замкнутым циклом не считается: {len(thru)} (" + ', '.join(mdcell(m['name']) for m in sorted(thru, key=lambda m: m['name'])) + ")" if thru else '') + f". *Вердикт:* {t(L, VER[h4])}. {share_txt[1]}{run_txt[1]}, и цикл замкнут на считанных машинах: входной билет — *демонстрация* кода, а не декодер в такте.\n\n" if L == 'ru' else
               f"*מבחן.* מכונות שיש להן לפחות קוד אחד בטבלת הקודים של המרשם, לפי עוקבה 2023–2026; מכונות שהפענוח שלהן מתבצע בלולאה. *כלל.* נתמכת אם השיעור לפי עוקבה עולה באופן מונוטוני ועשר מכונות או יותר מפענחות בלולאה; נתמכת חלקית אם השיעור בעוקבה האחרונה גבוה מזה שבראשונה, או אם חמש מכונות או יותר מפענחות בלולאה. *תוצאה.* {len(codem)} מתוך {N} מכונות מציינות קוד — {len(codem_dev)} מהן התקנים שהריצו קוד, {len(codem_devplan)} התקנים בנויים שהבונה נוקב עבורם בקוד שלא הורץ עליהם, {len(codem_ap)} מכונות שהוכרזו או תוכננו ושמפת הדרכים שלהן נוקבת בקוד, ו-{codem_rest} הדגמות של רכיבים או שורות בסטטוס \"אחר\" (" + ', '.join(f"{t(L, FAMN[f])} {sum(1 for m in codem if m['family']==f)}" for f in FAM_ORDER if any(m['family']==f for m in codem)) + "); השיעור לפי עוקבה: " + ', '.join(f"{y} {pct(c[0], c[1])} ({c[0]}/{c[1]})" for y, c in sorted(cohc.items())) + f"; שיעור שורות המרשם בעוקבה שהורץ עליהן קוד: {run_series}, ומבין ההתקנים הבנויים של העוקבה: {run_series_dev}; פענוח בלולאה (תוצאת המפענח פועלת בתוך הריצה): {len(inloop)} (" + ', '.join(mdcell(m['name']) for m in sorted(inloop, key=lambda m: m['name'])) + ")" + (f"; מפענח בזמן אמת ללא משוב, שאינו נספר כלולאה סגורה: {len(thru)} (" + ', '.join(mdcell(m['name']) for m in sorted(thru, key=lambda m: m['name'])) + ")" if thru else '') + f". *פסק:* {t(L, VER[h4])}. {share_txt[2]}{run_txt[2]}, והלולאה סגורה במכונות ספורות בלבד: כרטיס הכניסה הוא *הדגמה* של קוד, ועדיין לא מפענח בתוך המחזור.\n\n")))

    # H5 — modularity is a roadmap, not a machine (register schema of 26 Sep 2026: `none` = no interconnect at all;
    # in-module packaging and fan-out are technologies but not links; `undisclosed` and Atlas gaps counted apart)
    v9 = voidshare.get('9', (0, N)); u9 = undshare.get('9', (0, N)); g9 = gapshare.get('9', (0, N)); linked = [m for m in MS if m['link']]
    packed = [m for m in MS if m['l9'] == 'station' and not m['link']]
    worst = max(voidshare.items(), key=lambda kv: (kv[1][0], kv[0]))[0]
    nolink = v9[0] + u9[0] + g9[0] + len(packed)   # machines with no link between modules, whatever the reason
    FIG.update(IC_NONE=v9[0], IC_UNDISC=u9[0], IC_NONE_OR_UNDISC=v9[0] + u9[0], IC_NOLINK=nolink, IC_LINKED=len(linked))
    h5 = 'yes' if nolink >= 0.75 * N and len(linked) <= 0.25 * N else ('part' if nolink >= 0.5 * N else 'no')
    verdicts['H5'] = h5
    H("**H5 — " + ("Modularity is a roadmap, not a machine: a link between modules is the rarest thing in the register." if en else ("Модульность — это дорожная карта, а не машина: связь между модулями — самое редкое, что есть в реестре." if L == 'ru' else "מודולריות היא מפת דרכים, לא מכונה: קישור בין מודולים הוא הדבר הנדיר ביותר במרשם.")) + "**")
    o.append((f"*Test.* Primary interconnect cells (Table {{TBL:s8-2}}): machines with no interconnect at all (`none`), with packaging or fan-out inside one module but no link, with an undisclosed link, with a link the map has no technology for, and with a link technology between modules. *Result.* No interconnect {v9[0]} of {N} ({pct(v9[0], N)}); in-module packaging or fan-out only, {len(packed)}; undisclosed, {u9[0]}; an Atlas gap, {g9[0]}; a link technology between modules on {len(linked)} machines (" + ', '.join(f"{t(L, FAMN[f])} {sum(1 for m in linked if m['family']==f)}" for f in FAM_ORDER if any(m['family']==f for m in linked)) + f") — {nolink} of {N} ({pct(nolink, N)}) have no link between modules. The layer with the most `none` cells is {t(L, (LAYERS[worst]['en'], LAYERS[worst]['ru']))} ({voidshare[worst][0]}). *Verdict:* {t(L, VER[h5])}. This is a snapshot of the register, not a trend: every roadmap that reaches thousands of qubits assumes a link between modules; the register holds one on {len(linked)} machines, {sum(1 for m in linked if m['device'])} of them devices, {sum(1 for m in linked if m['sc'] in ('ANNOUNCED', 'PLANNED'))} announced or planned, {sum(1 for m in linked if not m['device'] and m['sc'] not in ('ANNOUNCED', 'PLANNED'))} component demonstrations or rows of status other. Verified (✅) among the primary interconnect cells of those devices: {sum(1 for m in linked if m['device'] and m['link_ok'])} of {sum(1 for m in linked if m['device'])}; the mark says that the cell's source was opened and shows the technology in the machine, not that an operation was run across the link. The layer where the architecture must go is the layer where it has least been.\n\n" if en else
              (f"*Проверка.* Основные ячейки слоя межсоединений (таблица {{TBL:s8-2}}): машины вовсе без межсоединения (`none`), со сборкой или разводкой внутри одного модуля без связи, с нераскрытой связью, со связью, для которой у карты нет технологии, и со технологией связи между модулями. *Результат.* Без межсоединения {v9[0]} из {N} ({pct(v9[0], N)}); только сборка или разводка внутри модуля — {len(packed)}; не раскрыто — {u9[0]}; пробел Атласа — {g9[0]}; технологию связи между модулями несут {len(linked)} машин (" + ', '.join(f"{t(L, FAMN[f])} {sum(1 for m in linked if m['family']==f)}" for f in FAM_ORDER if any(m['family']==f for m in linked)) + f") — у {nolink} из {N} ({pct(nolink, N)}) связи между модулями нет. Больше всего ячеек `none` в слое «{t(L, (LAYERS[worst]['en'], LAYERS[worst]['ru']))}» ({voidshare[worst][0]}). *Вердикт:* {t(L, VER[h5])}. Это снимок реестра, а не тренд: каждая дорожная карта, доходящая до тысяч кубитов, предполагает связь между модулями; реестр держит её на {len(linked)} машинах, из них {sum(1 for m in linked if m['device'])} — устройства, {sum(1 for m in linked if m['sc'] in ('ANNOUNCED', 'PLANNED'))} — анонсированы или планируются, {sum(1 for m in linked if not m['device'] and m['sc'] not in ('ANNOUNCED', 'PLANNED'))} — демонстрации компонентов или строки со статусом «прочее». Среди основных ячеек слоя межсоединений у этих устройств проверено (✅) {sum(1 for m in linked if m['device'] and m['link_ok'])} из {sum(1 for m in linked if m['device'])}; отметка означает, что источник ячейки был открыт и показывает эту технологию в машине, а не то, что через связь выполнена операция. Слой, куда архитектура должна прийти, — слой, где её меньше всего было.\n\n" if L == 'ru' else
               f"*מבחן.* תאים ראשיים בשכבת החיבור הבין-מודולי (טבלה {{TBL:s8-2}}): מכונות ללא חיבור בין-מודולי כלל (`none`), עם זיווד או פיזור אותות בתוך מודול אחד אך ללא קישור, עם קישור שלא נחשף, עם קישור שאין לו טכנולוגיה במפה, ועם טכנולוגיית קישור בין מודולים. *תוצאה.* ללא חיבור בין-מודולי: {v9[0]} מתוך {N} ({pct(v9[0], N)}); זיווד או פיזור אותות בתוך המודול בלבד: {len(packed)}; לא נחשף: {u9[0]}; פער אטלס: {g9[0]}; טכנולוגיית קישור בין מודולים ב-{len(linked)} מכונות (" + ', '.join(f"{t(L, FAMN[f])} {sum(1 for m in linked if m['family']==f)}" for f in FAM_ORDER if any(m['family']==f for m in linked)) + f") — ל-{nolink} מתוך {N} ({pct(nolink, N)}) אין קישור בין מודולים. השכבה שבה מספר תאי `none` הוא הגדול ביותר היא {t(L, (LAYERS[worst]['en'], LAYERS[worst]['ru'], LAYERS[worst].get('he', LAYERS[worst]['en'])))} ({voidshare[worst][0]}). *פסק:* {t(L, VER[h5])}. זוהי תמונת מצב של המרשם, לא מגמה: כל מפת דרכים שמגיעה לאלפי קיוביטים מניחה קישור בין מודולים; המרשם מחזיק קישור כזה ב-{len(linked)} מכונות, מהן {sum(1 for m in linked if m['device'])} התקנים, {sum(1 for m in linked if m['sc'] in ('ANNOUNCED', 'PLANNED'))} הוכרזו או תוכננו, ו-{sum(1 for m in linked if not m['device'] and m['sc'] not in ('ANNOUNCED', 'PLANNED'))} הן הדגמות של רכיבים או שורות בסטטוס \"אחר\". מבין התאים הראשיים בשכבת החיבור הבין-מודולי של התקנים אלה, מאומתים (✅) {sum(1 for m in linked if m['device'] and m['link_ok'])} מתוך {sum(1 for m in linked if m['device'])}; הסימון אומר שמקור התא נפתח ומראה את הטכנולוגיה במכונה, ולא שבוצעה פעולה דרך הקישור. השכבה שאליה הארכיטקטורה חייבת להגיע היא השכבה שבה היא נכחה עד כה פחות מכול.\n\n")))

    # H6 — roadmaps fall short on error more than on qubits (the panel of 29 Sep 2026: the old wording "not on the qubit count"
    # contradicted its own table — most SHORT verdicts carry a qubit deficit too; what separates the two is size)
    R = M.get('roadmaps', [])
    rv = {}
    for r in R: rv[r['verdict']] = rv.get(r['verdict'], 0) + 1
    short = [r for r in R if r['verdict'] == 'SHORT']
    def _fac(txt, unit):
        # a deficit is "x6.7 err", "x1e5 err" or a range "x1.5-15 q" (review R1, finding 3: the ranges of three Apollo rows were dropped silently
        # until 2 Oct 2026); a range counts by its geometric mean, the rule the text states
        m_ = re.search(r'x([\d\.,]+(?:e[\-+]?\d+)?)(?:\s*[-–]\s*([\d\.,]+(?:e[\-+]?\d+)?))?\s' + unit + r'\b', txt)
        if not m_: return None
        a = float(m_.group(1).replace(',', ''))
        return math.sqrt(a * float(m_.group(2).replace(',', ''))) if m_.group(2) else a
    qd = [_fac(r['deficit'], 'q') for r in short]; ed = [_fac(r['deficit'], 'err') for r in short]
    unparsed = [r for r, a, b in zip(short, qd, ed) if a is None and b is None and re.search(r'x[\d\.]', r['deficit'])]
    if unparsed: print('H6: %d SHORT deficit(s) not parsed: %s' % (len(unparsed), '; '.join(r['deficit'][:40] for r in unparsed)))
    both = [(a, b) for a, b in zip(qd, ed) if a and b]
    err_gt = sum(1 for a, b in both if b > a)                      # error deficit larger than the qubit deficit
    err_only = sum(1 for a, b in zip(qd, ed) if b and not a)       # error deficit with no qubit deficit
    qonly = sum(1 for a, b in zip(qd, ed) if a and not b)          # qubit deficit with no error deficit
    med_q = median([a for a in qd if a]) or 0; med_e = median([b for b in ed if b]) or 0
    nroad = len({r['roadmap_id'] for r in R})
    h6 = 'yes' if short and (err_gt + err_only) >= 0.7 * len(short) else ('part' if short and (err_gt + err_only) >= 0.5 * len(short) else 'no')
    verdicts['H6'] = h6
    FIG.update(H6_SHORT=len(short), H6_BOTH=len(both), H6_ERRGT=err_gt, H6_ERRONLY=err_only, H6_QONLY=qonly, H6_NOTEVAL=rv.get('NOT EVALUABLE', 0), H6_MEDQ=round(med_q), H6_MEDE=round(med_e))
    H("**H6 — " + ("Where a roadmap falls short of a target algorithm, its logical-error deficit exceeds its qubit deficit." if en else ("Где дорожная карта не дотягивает до целевого алгоритма, её дефицит по логической ошибке больше дефицита по кубитам." if L == 'ru' else "כאשר מפת דרכים אינה מגיעה לאלגוריתם מטרה, הגירעון שלה בשגיאה הלוגית גדול מהגירעון שלה בקיוביטים.")) + "**")
    o.append((f"*Test.* The register's roadmap-feasibility table ({nroad} roadmaps × the target algorithms): the verdicts, and for every SHORT verdict the size of its qubit deficit and of its error deficit (each a factor; a deficit given as a range counts by its geometric mean). *Rule.* Supported if in seven SHORT rows out of ten the error deficit is the larger one or the only one; partly at five out of ten. *Result.* " + ', '.join(f"{k} {v}" for k, v in sorted(rv.items())) + f"; of the {len(short)} SHORT verdicts {len(both)} quantify both deficits and in {err_gt} of them the error deficit is the larger, {err_only} carry an error deficit only, {qonly} a qubit deficit only and {len(short) - len(both) - err_only - qonly} neither; median qubit deficit ×{med_q:,.0f}, median error deficit ×{med_e:,.0f}. *Verdict:* {t(L, VER[h6])}. Qubit counts are the roadmaps' own currency and they budget it generously, so the qubit deficit is a small factor; the logical error per operation and the gate count of the target algorithm are where the same roadmaps miss by one to eight orders of magnitude.\n\n" if en else
              (f"*Проверка.* Таблица осуществимости дорожных карт реестра ({nroad} карт × целевые алгоритмы): вердикты и для каждого вердикта SHORT — размер дефицита по кубитам и по ошибке (каждый — множитель; дефицит, заданный диапазоном, считается по среднему геометрическому). *Правило.* Подтверждено, если в семи строках SHORT из десяти дефицит по ошибке больше дефицита по кубитам или единственный; частично — при пяти из десяти. *Результат.* " + ', '.join(f"{k} {v}" for k, v in sorted(rv.items())) + f"; из {len(short)} вердиктов SHORT {len(both)} количественно дают оба дефицита, и в {err_gt} из них дефицит по ошибке больше, {err_only} несут только дефицит по ошибке, {qonly} — только по кубитам, {len(short) - len(both) - err_only - qonly} — ни того ни другого; медианный дефицит по кубитам ×{med_q:,.0f}, по ошибке ×{med_e:,.0f}. *Вердикт:* {t(L, VER[h6])}. Число кубитов — собственная валюта дорожных карт, и её они закладывают щедро, так что дефицит по кубитам — малый множитель; логическая ошибка на операцию и число вентилей целевого алгоритма — то, где те же карты промахиваются на один–восемь порядков.\n\n" if L == 'ru' else
               f"*מבחן.* טבלת ההיתכנות של מפות הדרכים במרשם ({nroad} מפות דרכים × אלגוריתמי המטרה): הפסקים, ולכל פסק SHORT — גודל הגירעון בקיוביטים וגודל הגירעון בשגיאה (כל אחד מהם כמכפיל; גירעון שניתן כטווח נספר לפי הממוצע הגאומטרי שלו). *כלל.* נתמכת אם בשבע שורות SHORT מתוך עשר הגירעון בשגיאה הוא הגדול מבין השניים או היחיד; נתמכת חלקית בחמש מתוך עשר. *תוצאה.* " + ', '.join(f"{k} {v}" for k, v in sorted(rv.items())) + f"; מתוך {len(short)} פסקי SHORT, {len(both)} מכמתים את שני הגירעונות, וב-{err_gt} מהם הגירעון בשגיאה הוא הגדול יותר; {err_only} נושאים גירעון בשגיאה בלבד, {qonly} — גירעון בקיוביטים בלבד, ו-{len(short) - len(both) - err_only - qonly} — אף אחד מהם; הגירעון החציוני בקיוביטים ×{med_q:,.0f}, הגירעון החציוני בשגיאה ×{med_e:,.0f}. *פסק:* {t(L, VER[h6])}. מספר הקיוביטים הוא המטבע של מפות הדרכים עצמן, והן מתקצבות אותו בנדיבות, ולכן הגירעון בקיוביטים הוא מכפיל קטן; השגיאה הלוגית לפעולה ומספר השערים של אלגוריתם המטרה הם המקום שבו אותן מפות דרכים מחטיאות באחד עד שמונה סדרי גודל.\n\n")))
    # ---------- verdict history (the panel of 29 Sep 2026): one row per edition, the register's size beside the verdicts;
    # data/hypotheses-history.json keeps the rows — a row is rewritten by the builds of its own edition until the edition is
    # stamped as released (editions.STATUS == 'release' freezes it); older rows are never touched
    HIST = os.path.join(ROOT, 'data', 'hypotheses-history.json')
    try:
        hist = json.load(open(HIST, encoding='utf-8'))
    except Exception:
        hist = {'note': 'verdict history of the hypotheses of §8.4, one row per edition; written by build/machines_chapter.py; a frozen row is never rewritten', 'editions': []}
    ed = str(M.get('edition') or '')
    nver = sum(m['evidence_counts']['verified'] for m in MS); ncel = sum(m['evidence_counts']['total'] for m in MS)
    try:
        import editions as _ed; _frozen = (_ed.STATUS == 'release')
    except Exception:
        _frozen = False
    if set(verdicts) != set(HYPOTHESES): raise SystemExit('§8.4: verdicts %s differ from HYPOTHESES %s' % (sorted(verdicts), HYPOTHESES))
    row = {'edition': ed, 'machines': N, 'devices': len(dev), 'cells': ncel, 'verified_share': round(nver / ncel, 3) if ncel else None, 'verdicts': {**verdicts, **{k: 'retired' for k in RETIRED}}, 'frozen': _frozen}
    cur = next((r for r in hist['editions'] if r.get('edition') == ed), None)
    if cur is None: hist['editions'].append(row)
    elif not cur.get('frozen'): cur.update(row)
    # the edition's row frozen and today's rows different from it: a row *current register*, shown, never written to the file
    live = cur is not None and cur.get('frozen') and any(cur.get(k) != row.get(k) for k in ('machines', 'devices', 'cells', 'verified_share', 'verdicts'))
    shown = hist['editions'] + ([dict(row, edition=None)] if live else [])
    hk = sorted({k for r in shown for k in r['verdicts']}, key=lambda k: int(k[1:]))
    if en:
        with open(HIST, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(hist, fh, ensure_ascii=False, indent=1); fh.write('\n')
    H("**" + ("Verdict history — one row per edition" if en else ("История вердиктов — по строке на издание" if L == 'ru' else "היסטוריית הפסקים — שורה אחת לכל מהדורה")) + "**")
    o.append(("| Edition | Machines | Devices | Evidence cells (verified) | " if en else ("| Издание | Машин | Устройств | Ячеек свидетельств (проверено) | " if L == 'ru' else "| מהדורה | מכונות | התקנים | תאי ראיות (מאומתים) | ")) + ' | '.join(hk) + " |\n|---|---|---|---|" + "---|" * len(hk) + "\n")
    VS = {'yes': ('supported', 'подтверждена', 'נתמכת'), 'part': ('partly', 'частично', 'חלקית'), 'no': ('not', 'нет', 'אינה נתמכת')}
    def _vs(k, v):
        if v == 'retired': return t(L, (f'retired to §{RETIRED.get(k, "8.1")}', f'перенесена в §{RETIRED.get(k, "8.1")}', f'הועברה ל-§{RETIRED.get(k, "8.1")}'))
        return t(L, VS.get(v, ('—', '—', '—')))
    for r in shown:
        vs = r.get('verified_share'); vtxt = f"{r.get('cells', 0):,} ({round(100 * vs)} %)" if vs is not None else str(r.get('cells', '—'))
        lab = r['edition'] + ('' if r.get('frozen') else t(L, (' (beta)', ' (бета)', ' (בטא)'))) if r['edition'] else t(L, ('current register', 'текущий реестр', 'המרשם הנוכחי'))
        o.append(f"| {lab} | {r['machines']} | {r['devices']} | {vtxt} | " + ' | '.join(_vs(k, r['verdicts'].get(k)) for k in hk) + " |\n")
    o.append("\n")
    o.append(("A row is written by the builds of its edition and frozen when the edition is stamped as released; a verdict that flips between editions is re-run on the old and the new rows apart, and the row's note names the cause — new machines, re-graded cells or a re-cut map." + (" The row *current register* holds the verdicts on today's rows until the next edition takes its own row." if live else "") + "\n\n" if en else
              ("Строка пишется сборками своего издания и замораживается, когда издание получает штамп выпуска; вердикт, сменившийся между изданиями, перепроверяется отдельно на старых и на новых строках, и примечание строки называет причину — новые машины, переоценённые ячейки или перекроенная карта." + (" Строка *текущий реестр* содержит вердикты по сегодняшним строкам реестра, пока следующее издание не получит собственную строку." if live else "") + "\n\n" if L == 'ru' else
               "שורה נכתבת על ידי תהליכי הבנייה של המהדורה שלה ומוקפאת כאשר המהדורה מקבלת חותמת שחרור; פסק שמתהפך בין מהדורות מורץ מחדש בנפרד על השורות הישנות ועל החדשות, והערת השורה נוקבת בסיבה — מכונות חדשות, תאים שדורגו מחדש או מפה שחולקה מחדש." + (" השורה *המרשם הנוכחי* מחזיקה את הפסקים על שורות המרשם של היום, עד שהמהדורה הבאה תקבל שורה משלה." if live else "") + "\n\n")))

    # ---------- 8.5 forecasts (a ledger the next edition scores)
    H("### 8.5 " + ("Forecasts — what the register predicts, and how the next edition will score them" if en else ("Прогнозы — что предсказывает реестр и как их оценит следующее издание" if L == 'ru' else "תחזיות — מה המרשם חוזה, וכיצד המהדורה הבאה תעניק להן ציון")))
    def frontier(f, pool):
        fr = {}
        for m in pool:
            if m['family'] == f and m['qg'] and m['year']: fr[m['year']] = max(fr.get(m['year'], 0), m['qg'])
        run = 0; out = []
        for y in sorted(fr):
            run = max(run, fr[y]); out.append((y, run))
        return out
    def flat_since(series):
        if not series: return None
        top = series[-1][1]
        for y, v in series:
            if v == top: return y
        return None
    def rate(series):
        pts = [(y, v) for y, v in series]
        if len(pts) < 2 or pts[0][1] <= 0 or pts[-1][0] == pts[0][0]: return None
        return (pts[-1][1] / pts[0][1]) ** (1.0 / (pts[-1][0] - pts[0][0]))
    fr = {f: frontier(f, bdev) for f in ('SC', 'ION', 'ATOM')}   # the count frontier: benchmarked devices by usable qubits (2 Oct 2026; was every gate-capable device by physical count)
    ann = {f: sorted([(m['year'], m['q'], m['name']) for m in MS if m['family'] == f and not m['device'] and m['q'] and m['year'] and m['year'] <= 2028 and m['q'] > (fr[f][-1][1] if fr[f] else 0)]) for f in ('SC', 'ION', 'ATOM')}
    ion_rate = rate(fr['ION'])
    ion_2027 = fr['ION'][-1][1] * (ion_rate ** (2027 - fr['ION'][-1][0])) if ion_rate and fr['ION'] else None
    ion_lo = int(ion_2027 // 10 * 10) if ion_2027 else None
    # the range's ceiling is the first announced system above the trend that is due within the year (Superion 256 → 260), so that the
    # range and the falsifier agree (until 27 Sep 2026 the ceiling was the largest announcement, 10,000, 25× the 2028 range)
    _above = sorted(q for y, q, n in ann['ION'] if q > (ion_lo or 0) and y <= 2027)
    ion_hi = (int(-(-_above[0] // 10) * 10) if _above else (ion_lo or 0))
    # error frontier and the median's lag behind it
    efr = {}
    for f in ('SC', 'ION', 'ATOM'):
        d = {}
        for m in dev:
            if m['family'] == f and m['err'] is not None and m['year'] and not (m['flags'] & EXCL_ERR_FLAGS): d[m['year']] = min(d.get(m['year'], 1.0), m['err'])
        run = 1.0; out = []
        for y in sorted(d):
            run = min(run, d[y]); out.append((y, run))
        efr[f] = out
    def erate(series):
        if len(series) < 2 or series[-1][0] == series[0][0]: return None
        return (series[0][1] / series[-1][1]) ** (1.0 / (series[-1][0] - series[0][0]))   # improvement factor per year
    def lag(f):
        med = emed.get(f)
        if med is None: return None
        for y, v in efr[f]:
            if v <= med: return 2026 - y
        return None
    # QEC adoption, closed-loop decoding, links, control
    cum = {}; c = 0
    for y in range(2019, 2027):
        c += sum(1 for m in MS if m['has_code'] and m['year'] == y); cum[y] = c
    planned_rt = [m for m in MS if m['dc'] == 'planned']
    link_dev = [m for m in MS if m['link'] and m['device']]; link_ann = sorted([m for m in MS if m['link'] and m['sc'] in ('ANNOUNCED', 'PLANNED')], key=lambda m: (m['year'] or 9999, m['name']))
    ctl_cand = [m for m in MS if re.search(r'plan|claim|demo|intend', m['profile'].get('control_placement') or '', re.I)]
    due = sorted({(r['roadmap_id'], r['year']) for r in R if re.search(r'20(2[5-8])', r['year'] or '') and int(re.search(r'20(2[5-8])', r['year']).group(0)) <= 2028})
    mname = {m['id']: m['name'] for m in MS}; rorg = {r['roadmap_id']: r.get('org') for r in R}
    def due_label(rid):   # a reader-facing name for a roadmap row: the machine's name when the row is a machine, else the organisation and the id
        return mname.get(rid) or (f"{rorg.get(rid)} — {rid}" if rorg.get(rid) else rid)
    yr = lambda f: fr[f][-1][0] if fr[f] else None
    o.append((f"A hypothesis says what the register shows; a forecast predicts what the next register will show. Each forecast below names its indicator, its value today, the value expected one year on (September 2027) and two years on (September 2028), the basis — the historical series, the register's own announcements, or both — and a confidence; the wording is frozen when this edition is stamped as released (`data/forecast-ledger.json`, kept under its edition), and the edition that reaches each date scores it against that frozen text; a new forecast takes a new number. Two limits govern the confidence: the series are short (five to eight yearly points) and dated by press releases, so the forecasts are directional with ranges rather than point estimates; and announcements are discounted — the register's rows marked as never or not (yet) delivered ({', '.join(mdcell(m['name']) for m in MS if re.search(r'never|not delivered', m['status'], re.I))}) are the reminder that an announced machine is a forecast, not a device.\n\n" if en else
              (f"Гипотеза говорит, что показывает реестр; прогноз предсказывает, что покажет следующий реестр. Каждый прогноз ниже называет свой индикатор, его значение сегодня, ожидаемое значение через год (сентябрь 2027) и через два (сентябрь 2028), основание — историческую серию, собственные анонсы реестра или и то и другое — и уверенность; формулировка замораживается, когда это издание получает штамп выпуска (`data/forecast-ledger.json`, хранимый под своим изданием), и издание, дошедшее до даты, оценивает её по этому замороженному тексту; новый прогноз получает новый номер. Уверенность ограничивают две вещи: серии коротки (пять–восемь годовых точек) и датированы пресс-релизами, так что прогнозы направленные, с диапазонами, а не точечные; и анонсы дисконтированы — строки реестра с пометкой «не поставлена» или «так и не поставлена» ({', '.join(mdcell(m['name']) for m in MS if re.search(r'never|not delivered', m['status'], re.I))}), напоминают, что анонсированная машина — это прогноз, а не устройство.\n\n" if L == 'ru' else
               f"השערה אומרת מה המרשם מראה; תחזית חוזה מה יראה המרשם הבא. כל תחזית להלן נוקבת במדד שלה, בערכו היום, בערך הצפוי בעוד שנה (ספטמבר 2027) ובעוד שנתיים (ספטמבר 2028), בבסיס — הסדרה ההיסטורית, ההכרזות של המרשם עצמו, או שתיהן — ובמידת הביטחון; הניסוח מוקפא כאשר מהדורה זו מקבלת חותמת שחרור (`data/forecast-ledger.json`, הנשמר תחת המהדורה שלו), והמהדורה שמגיעה לכל תאריך מעניקה לתחזית ציון מול הטקסט המוקפא הזה; תחזית חדשה מקבלת מספר חדש. שתי מגבלות קובעות את מידת הביטחון: הסדרות קצרות (חמש עד שמונה נקודות שנתיות) ומתוארכות לפי הודעות לעיתונות, ולכן התחזיות הן כיווניות, עם טווחים ולא הערכות נקודתיות; וההכרזות מקבלות משקל מופחת — השורות במרשם המסומנות כמכונות שלא סופקו מעולם או שלא סופקו (עדיין) ({', '.join(mdcell(m['name']) for m in MS if re.search(r'never|not delivered', m['status'], re.I))}) מזכירות שמכונה שהוכרזה היא תחזית, לא התקן.\n\n")))
    def fseries(f): return ', '.join(f"{y} {fmt_n(v)}" for y, v in fr[f])
    def aseries(f): return '; '.join(f"{mdcell(n)} — {fmt_n(q)} ({y})" for y, q, n in ann[f]) or '—'
    def eseries(f): return ', '.join(f"{y} {fmt_e(v)}" for y, v in efr[f])
    CONF = {'high': ('high', 'высокая', 'גבוהה'), 'medium': ('medium', 'средняя', 'בינונית'), 'low': ('low', 'низкая', 'נמוכה')}
    ledger = []
    def F(fid, ind, now, f27, f28, basis, conf, falsif):
        ledger.append({'id': fid, 'indicator': ind, 'now': now, 'e2027': f27, 'e2028': f28, 'basis': basis, 'confidence': conf, 'falsified_if': falsif})
    # F1 — count frontiers
    sc_top = fr['SC'][-1][1] if fr['SC'] else None; at_top = fr['ATOM'][-1][1] if fr['ATOM'] else None; io_top = fr['ION'][-1][1] if fr['ION'] else None
    F('F1a', t(L, ('largest benchmarked superconducting device (usable physical qubits)', 'крупнейшее сверхпроводниковое устройство с бенчмарком вентиля (используемых физ. кубитов)', 'ההתקן מוליך-העל הגדול ביותר עם שער שנמדד (קיוביטים פיזיים שמישים)')),
      f"{fmt_n(sc_top)} ({t(L, ('flat since', 'без изменений с', 'ללא שינוי מאז'))} {flat_since(fr['SC'])})",
      t(L, (f"≤ 1,121 (no benchmarked device above {fmt_n(sc_top)} delivered; the 2026.09 edition's baseline was 1,121 — Condor, since filed as a scale demonstrator, and the 433-qubit Osprey counts its 413 usable qubits)", f"≤ 1 121 (устройство с бенчмарком вентиля крупнее {fmt_n(sc_top)} не поставлено; базой издания 2026.09 был 1 121 — Condor, с тех пор отнесённый к демонстраторам масштаба, а 433-кубитный Osprey считается по 413 используемым кубитам)", f"≤ 1,121 (לא סופק התקן עם שער שנמדד גדול מ-{fmt_n(sc_top)}; הבסיס של מהדורת 2026.09 היה 1,121 — Condor, שסווג מאז כמדגים קנה מידה, ו-Osprey בן 433 הקיוביטים נספר לפי 413 הקיוביטים השמישים שלו)")),
      t(L, ("≤ 1,500; the first multi-module lattice (Kookaburra-class) is the only route above it", "≤ 1 500; единственный путь выше — первая многомодульная решётка класса Kookaburra", "≤ 1,500; הסריג הרב-מודולי הראשון (מסוג Kookaburra) הוא הדרך היחידה אל מעבר לכך")),
      t(L, (f"frontier series {fseries('SC')}; announced above the frontier: {aseries('SC')}", f"серия фронта {fseries('SC')}; анонсировано выше фронта: {aseries('SC')}", f"סדרת החזית {fseries('SC')}; הוכרזו מעל החזית: {aseries('SC')}")), 'high',
      t(L, ("a superconducting device with a benchmarked entangling gate on more than 1,121 usable qubits in the 2027.09 register", "сверхпроводниковое устройство с бенчмарком запутывающего вентиля более чем на 1 121 используемый кубит в реестре 2027.09", "התקן מוליך-על עם שער שזירה שנמדד על יותר מ-1,121 קיוביטים שמישים במרשם 2027.09")))
    F('F1b', t(L, ('largest benchmarked neutral-atom device (usable qubits)', 'крупнейшее нейтрально-атомное устройство с бенчмарком вентиля (используемых кубитов)', 'ההתקן הגדול ביותר עם שער שנמדד של אטומים ניטרליים (קיוביטים שמישים)')),
      f"{fmt_n(at_top)} ({t(L, ('flat since', 'без изменений с', 'ללא שינוי מאז'))} {flat_since(fr['ATOM'])})",
      t(L, (f"{fmt_n(at_top)}–1,300: one announced candidate above the frontier within the year (see basis); even odds it lands", f"{fmt_n(at_top)}–1 300: один анонсированный кандидат выше фронта в пределах года (см. основание); шансы примерно равные", f"{fmt_n(at_top)}–1,300: מועמד מוכרז אחד מעל החזית בתוך השנה (ראו בסיס); הסיכויים שיתממש שקולים")),
      t(L, ("1,300–3,000: the 10,000-qubit plans sit at 2028 and are discounted to a third of their count on the register's delivery record", "1 300–3 000: планы на 10 000 кубитов датированы 2028 годом и дисконтированы до трети заявленного по истории поставок в реестре", "1,300–3,000: התוכניות ל-10,000 קיוביטים מתוארכות ל-2028 ומופחתות לשליש מהמספר המוצהר לפי היסטוריית האספקה במרשם")),
      t(L, (f"frontier series {fseries('ATOM')}; announced above the frontier: {aseries('ATOM')}", f"серия фронта {fseries('ATOM')}; анонсировано выше фронта: {aseries('ATOM')}", f"סדרת החזית {fseries('ATOM')}; הוכרזו מעל החזית: {aseries('ATOM')}")), 'medium',
      t(L, ("a gate-capable tweezer processor above 3,000 qubits by 2028.09, or none above 1,180 by then", "пинцетный процессор с вентилями более чем на 3 000 кубитов к 2028.09 — или ни одного выше 1 180 к тому времени", "מעבד מלקחיים אופטיים בעל שערים של יותר מ-3,000 קיוביטים עד 2028.09, או שאין אף מעבד כזה מעל 1,180 עד אז")))
    F('F1c', t(L, ('largest benchmarked trapped-ion device (usable qubits)', 'крупнейшее ионное устройство с бенчмарком вентиля (используемых кубитов)', 'ההתקן הגדול ביותר עם שער שנמדד של יונים לכודים (קיוביטים שמישים)')),
      f"{fmt_n(io_top)} ({yr('ION')})",
      t(L, (f"{ion_lo}–{ion_hi}: the historical ×{ion_rate:.2f}/yr gives ≈{fmt_n(round(ion_2027))} by 2027; the first announced system above it caps the range at {ion_hi}" if ion_rate else "—", f"{ion_lo}–{ion_hi}: историческое ×{ion_rate:.2f}/год даёт ≈{fmt_n(round(ion_2027))} к 2027; первая анонсированная система выше него ограничивает диапазон значением {ion_hi}" if ion_rate else "—", f"{ion_lo}–{ion_hi}: הקצב ההיסטורי ×{ion_rate:.2f}/שנה נותן ≈{fmt_n(round(ion_2027))} עד 2027; המערכת המוכרזת הראשונה שמעליו מגבילה את הטווח ל-{ion_hi}" if ion_rate else "—")),
      t(L, ("200–400", "200–400", "200–400")),
      t(L, (f"frontier series {fseries('ION')} — the family whose frontier last grew (2023, 2025); announced: {aseries('ION')}", f"серия фронта {fseries('ION')} — семейство, чей фронт рос последним (2023, 2025); анонсировано: {aseries('ION')}", f"סדרת החזית {fseries('ION')} — המשפחה שהחזית שלה גדלה לאחרונה (2023, 2025); הוכרזו: {aseries('ION')}")), 'medium',
      t(L, (f"a trapped-ion device with entangling gates on more than {ion_hi} qubits by 2027.09, or the frontier still at {fmt_n(io_top)}", f"ионное устройство с запутывающими вентилями более чем на {ion_hi} кубитов к 2027.09 — или фронт всё ещё на {fmt_n(io_top)}", f"התקן של יונים לכודים עם שערי שזירה על יותר מ-{ion_hi} קיוביטים עד 2027.09, או שהחזית עדיין עומדת על {fmt_n(io_top)}")))
    # F2 — error frontier and the median's lag
    er = {f: erate(efr[f]) for f in ('SC', 'ION', 'ATOM')}; lg = {f: lag(f) for f in ('SC', 'ION', 'ATOM')}
    def proj(f, years):
        if not efr[f] or not er[f]: return None
        return efr[f][-1][1] / (er[f] ** (years))
    F('F2', t(L, ('best two-qubit error per family (devices; hero pairs excluded) and the family median', 'лучшая двухкубитная ошибка по семействам (устройства; рекордные пары исключены) и медиана семейства', 'שגיאת השער הדו-קיוביטי הטובה ביותר בכל משפחה (התקנים; בלי זוגות שיא) וחציון המשפחה')),
      '; '.join(f"{t(L, FAMN[f])} {fmt_e(efr[f][-1][1])} / {t(L, ('median', 'медиана', 'חציון'))} {fmt_e(emed.get(f))}" for f in ('SC', 'ION', 'ATOM') if efr[f]),
      '; '.join(f"{t(L, FAMN[f])} ≈ {fmt_e(proj(f, 2027 - efr[f][-1][0]))}" for f in ('SC', 'ION', 'ATOM') if efr[f] and er[f]) + t(L, ("; medians ≈ 2–3×10⁻³ for the three large families", "; медианы ≈ 2–3×10⁻³ у трёх больших семейств", "; חציונים ≈ 2–3×10⁻³ בשלוש המשפחות הגדולות")),
      '; '.join(f"{t(L, FAMN[f])} ≈ {fmt_e(proj(f, 2028 - efr[f][-1][0]))}" for f in ('SC', 'ION', 'ATOM') if efr[f] and er[f]) + t(L, ("; the first family median below 2×10⁻³", "; первая медиана семейства ниже 2×10⁻³", "; חציון המשפחה הראשון מתחת ל-2×10⁻³")),
      t(L, ("frontier series " + '; '.join(f"{t(L, FAMN[f])}: {eseries(f)} (×{er[f]:.2f}/yr{', two points only' if len(efr[f]) <= 2 else ''})" for f in ('SC', 'ION', 'ATOM') if efr[f] and er[f]) + "; the median trails the frontier by " + ', '.join(f"{t(L, FAMN[f])} {lg[f]} yr" for f in ('SC', 'ION', 'ATOM') if lg.get(f) is not None) + " (the year the frontier first reached today's median)",
            "серии фронта " + '; '.join(f"{t(L, FAMN[f])}: {eseries(f)} (×{er[f]:.2f}/год{', всего две точки' if len(efr[f]) <= 2 else ''})" for f in ('SC', 'ION', 'ATOM') if efr[f] and er[f]) + "; медиана отстаёт от фронта на " + ', '.join(f"{t(L, FAMN[f])} {lg[f]} г." for f in ('SC', 'ION', 'ATOM') if lg.get(f) is not None) + " (год, когда фронт впервые достиг сегодняшней медианы)",
            "סדרות החזית — " + '; '.join(f"{t(L, FAMN[f])}: {eseries(f)} (×{er[f]:.2f}/שנה{', שתי נקודות בלבד' if len(efr[f]) <= 2 else ''})" for f in ('SC', 'ION', 'ATOM') if efr[f] and er[f]) + "; פיגור החציון אחרי החזית: " + ', '.join(f"{t(L, FAMN[f])} {lg[f]} {'שנה' if lg[f] == 1 else 'שנים'}" for f in ('SC', 'ION', 'ATOM') if lg.get(f) is not None) +" (נמדד מהשנה שבה החזית הגיעה לראשונה לחציון של היום)")), 'medium',
      t(L, ("a family frontier that fails to improve for two editions, or a median that improves faster than the frontier did three years earlier", "фронт семейства, не улучшившийся два издания подряд, или медиана, улучшающаяся быстрее, чем фронт тремя годами ранее", "חזית משפחה שאינה משתפרת במשך שתי מהדורות, או חציון שמשתפר מהר יותר משהשתפרה החזית שלוש שנים קודם לכן")))
    # F3 — QEC on hardware
    F('F3', t(L, ('machines that list a code (run, or named in the roadmap); decoders in the loop', 'машины, указывающие код (запущенный или названный в дорожной карте); декодеры в цикле', 'מכונות המציינות קוד (שהורץ, או שנקוב במפת הדרכים); מפענחים בלולאה')),
      f"{len(codem)} / {len(inloop)}",
      t(L, (f"≥ 55 machines with a code (cumulative series by cohort year {', '.join(f'{y} {v}' for y, v in cum.items() if y >= 2022)}; {len(codem) - cum[2026]} planned machines dated after 2026 lie outside it); 6–8 in the loop", f"≥ 55 машин с кодом (накопленная серия по годам когорт {', '.join(f'{y} {v}' for y, v in cum.items() if y >= 2022)}; {len(codem) - cum[2026]} планируемых машин с датами после 2026 вне серии); 6–8 в цикле", f"≥ 55 מכונות עם קוד (סדרה מצטברת לפי שנת עוקבה {', '.join(f'{y} {v}' for y, v in cum.items() if y >= 2022)}; {len(codem) - cum[2026]} מכונות מתוכננות המתוארכות אחרי 2026 נמצאות מחוץ לה); 6–8 בלולאה")),
      t(L, (f"≥ 65 with a code; 8–12 in the loop ({len(planned_rt)} machines list real-time decoding as planned or intended: {', '.join(mdcell(m['name']) for m in sorted(planned_rt, key=lambda m: m['name']))}; half on time is the working assumption)", f"≥ 65 с кодом; 8–12 в цикле ({len(planned_rt)} машин заявляют декодирование в реальном времени как план: {', '.join(mdcell(m['name']) for m in sorted(planned_rt, key=lambda m: m['name']))}; рабочее допущение — половина в срок)", f"≥ 65 עם קוד; 8–12 בלולאה ({len(planned_rt)} מכונות מציינות פענוח בזמן אמת כמתוכנן או כמיועד: {', '.join(mdcell(m['name']) for m in sorted(planned_rt, key=lambda m: m['name']))}; הנחת העבודה היא שמחציתן יעמדו בזמנים)")),
      t(L, (f"cumulative count of machines that list a code, by cohort (×{(cum[2026] / cum[2023]) if cum.get(2023) else 0:.1f} from 2023 to 2026) and the register's planned-decoding rows", f"накопленное число машин с кодом по когортам (×{(cum[2026] / cum[2023]) if cum.get(2023) else 0:.1f} с 2023 по 2026) и строки реестра с планируемым декодированием", f"ספירה מצטברת של מכונות המציינות קוד לפי עוקבה (×{(cum[2026] / cum[2023]) if cum.get(2023) else 0:.1f} מ-2023 עד 2026) ושורות המרשם עם פענוח מתוכנן")), 'medium',
      t(L, ("fewer than 52 machines with a code, or fewer than 6 closed loops, in 2027.09", "менее 52 машин с кодом или менее 6 замкнутых циклов в 2027.09", "פחות מ-52 מכונות עם קוד, או פחות מ-6 לולאות סגורות, ב-2027.09")))
    # F4 — links
    F('F4', t(L, ('devices with a demonstrated link technology (interconnect layer)', 'устройства с продемонстрированной технологией связи (слой межсоединений)', 'התקנים עם טכנולוגיית קישור שהודגמה (שכבת החיבור הבין-מודולי)')),
      f"{len(link_dev)} ({', '.join(t(L, FAMN[f]) + ' ' + str(sum(1 for m in link_dev if m['family'] == f)) for f in FAM_ORDER if any(m['family'] == f for m in link_dev))})",
      t(L, (f"9–12: of the {len(link_ann)} announced machines that name a link ({', '.join(mdcell(m['name']) + ((' (%s)' % m['year']) if m['year'] else '') for m in link_ann)}), the ones dated 2025–2026 are the candidates", f"9–12: из {len(link_ann)} анонсированных машин, называющих связь ({', '.join(mdcell(m['name']) + ((' (%s)' % m['year']) if m['year'] else '') for m in link_ann)}), кандидаты — датированные 2025–2026", f"9–12: מבין {len(link_ann)} המכונות שהוכרזו ונוקבות בקישור ({', '.join(mdcell(m['name']) + ((' (%s)' % m['year']) if m['year'] else '') for m in link_ann)}), המועמדות הן אלה המתוארכות ל-2025–2026")),
      t(L, ("12–18; the interconnect gap share falls below 85 % only if the multi-module superconducting lattices arrive", "12–18; доля пробелов межсоединения опустится ниже 85 % только с приходом многомодульных сверхпроводниковых решёток", "12–18; שיעור הפערים בשכבת החיבור הבין-מודולי יירד מתחת ל-85 % רק אם יגיעו הסריגים הרב-מודוליים של מעגלים מוליכי-על")),
      t(L, ("the register's announced-link rows discounted by the delivery record; the historical series is too short to extrapolate", "анонсированные строки реестра со связью, дисконтированные по истории поставок; историческая серия слишком коротка для экстраполяции", "שורות המרשם עם קישור מוכרז, במשקל מופחת לפי היסטוריית האספקה; הסדרה ההיסטורית קצרה מכדי לבצע אקסטרפולציה")), 'low',
      t(L, ("fewer than 9 devices with a link in 2027.09, or more than 12", "менее 9 устройств со связью в 2027.09 — или более 12", "פחות מ-9 התקנים עם קישור ב-2027.09, או יותר מ-12")))
    # F5 — control
    F('F5', t(L, ('machines with integrated control; superconducting devices ≥ 100 qubits driven cryogenically', 'машины с интегрированным управлением; сверхпроводниковые устройства ≥ 100 кубитов с криогенным управлением', 'מכונות עם בקרה משולבת; התקנים מוליכי-על של ≥ 100 קיוביטים המונעים בבקרה קריוגנית')),
      f"{len(integ)} / 0",
      t(L, (f"≤ 25 / 0: the candidates are demos and claims ({', '.join(mdcell(m['name']) for m in sorted(ctl_cand, key=lambda m: m['name']))}); IBM's cryo-CMOS is scheduled with Starling (2029)", f"≤ 25 / 0: кандидаты — демонстрации и заявления ({', '.join(mdcell(m['name']) for m in sorted(ctl_cand, key=lambda m: m['name']))}); крио-КМОП IBM запланирован вместе со Starling (2029)", f"≤ 25 / 0: המועמדות הן הדגמות וטענות ({', '.join(mdcell(m['name']) for m in sorted(ctl_cand, key=lambda m: m['name']))}); ה-cryo-CMOS של IBM מתוכנן יחד עם Starling (2029)")),
      t(L, ("≤ 30 / 0–1", "≤ 30 / 0–1", "≤ 30 / 0–1")),
      t(L, ("H3's mechanism: integration happens where physics forces it (spins, annealers, surface traps) and is a plan elsewhere; the register's control-placement field lists the plans", "механизм H3: интеграция происходит там, где её вынуждает физика (спины, отжиг, поверхностные ловушки), и остаётся планом в остальном; поле размещения управления в реестре перечисляет планы", "המנגנון של H3: השילוב קורה היכן שהפיזיקה כופה אותו (ספינים, מחשבי הרפיה, מלכודות משטח) ונשאר תוכנית במקומות אחרים; שדה מיקום הבקרה במרשם מונה את התוכניות")), 'high',
      t(L, ("a ≥ 100-qubit superconducting device with production cryogenic control before 2028.09", "сверхпроводниковое устройство ≥ 100 кубитов с серийным криогенным управлением до 2028.09", "התקן מוליך-על של ≥ 100 קיוביטים עם בקרה קריוגנית ברמת ייצור סדרתי לפני 2028.09")))
    # F6 — roadmap checkpoints
    F('F6', t(L, ('roadmap checkpoints the register can score by 2028', 'контрольные точки дорожных карт, которые реестр сможет оценить к 2028', 'נקודות ביקורת של מפות דרכים שהמרשם יוכל להעניק להן ציון עד 2028')),
      f"{len(due)} " + t(L, ('roadmaps dated 2025–2028', 'карт с датами 2025–2028', 'מפות דרכים המתוארכות ל-2025–2028')) + ': ' + ', '.join(f"{mdcell(due_label(rid))} ({y})" for rid, y in due),
      t(L, (f"the checkpoints dated 2026–2027 are scored; on H6's distribution ({FIG['H6_ERRGT'] + FIG['H6_ERRONLY']} of {FIG['H6_SHORT']} SHORT verdicts on error or gates) the expectation is that they miss on the error budget, not on qubits", f"точки, датированные 2026–2027, оцениваются; по распределению H6 ({FIG['H6_ERRGT'] + FIG['H6_ERRONLY']} из {FIG['H6_SHORT']} вердиктов SHORT — по ошибке или вентилям) ожидание таково, что они промахнутся по бюджету ошибок, а не по кубитам", f"נקודות הביקורת המתוארכות ל-2026–2027 מקבלות ציון; לפי ההתפלגות של H6 ({FIG['H6_ERRGT'] + FIG['H6_ERRONLY']} מתוך {FIG['H6_SHORT']} פסקי SHORT — בשגיאה או בשערים) הציפייה היא שיחטיאו בתקציב השגיאה, לא בקיוביטים")),
      t(L, ("the 2028 checkpoints are scored; at least two of three miss on the logical error per operation", "оцениваются точки 2028 года; как минимум две из трёх промахиваются по логической ошибке на операцию", "נקודות הביקורת של 2028 מקבלות ציון; לפחות שתיים מתוך שלוש מחטיאות בשגיאה הלוגית לפעולה")),
      t(L, ("the register's roadmap-feasibility verdicts and their dates", "вердикты реестра об осуществимости дорожных карт и их даты", "פסקי ההיתכנות של מפות הדרכים במרשם והתאריכים שלהם")), 'medium',
      t(L, ("a dated checkpoint met on qubits, error and gate budget together", "датированная точка, выполненная одновременно по кубитам, ошибке и бюджету вентилей", "נקודת ביקורת מתוארכת שעומדת בקיוביטים, בשגיאה ובתקציב השערים גם יחד")))
    H("**" + ("The forecast ledger (scored one and two years on)" if en else ("Реестр прогнозов (оценивается через год и через два)" if L == 'ru' else "פנקס התחזיות (מקבל ציון בעוד שנה ובעוד שנתיים)")) + "**")
    o.append(("| # | Indicator | Today (2026.09) | Expected at 2027.09 | Expected at 2028.09 | Basis | Confidence | Falsified if |" if en else
              ("| # | Индикатор | Сегодня (2026.09) | Ожидание к 2027.09 | Ожидание к 2028.09 | Основание | Уверенность | Опровергнуто, если |" if L == 'ru' else
               "| # | מדד | היום (2026.09) | צפוי ב-2027.09 | צפוי ב-2028.09 | בסיס | מידת הביטחון | מופרכת אם |")) + "\n|---|---|---|---|---|---|---|---|\n")
    for r in ledger:
        o.append(f"| {r['id']} | {mdcell(r['indicator'])} | {mdcell(r['now'])} | {mdcell(r['e2027'])} | {mdcell(r['e2028'])} | {mdcell(r['basis'])} | {t(L, CONF[r['confidence']])} | {mdcell(r['falsified_if'])} |\n")
    o.append("\n")
    def _rate_txt(en_):
        xs = [(f, er[f]) for f in ('SC', 'ION', 'ATOM') if efr.get(f) and er.get(f) and len(efr[f]) > 2]
        if not xs: return ''
        lo = min(xs, key=lambda x: x[1]); hi = max(xs, key=lambda x: x[1])
        return (f"×{lo[1]:.2f} ({t(L, FAMN[lo[0]])}) to ×{hi[1]:.2f} ({t(L, FAMN[hi[0]])}) a year" if en_ else (f"в ×{lo[1]:.2f} ({t(L, FAMN[lo[0]])}) — ×{hi[1]:.2f} ({t(L, FAMN[hi[0]])}) в год" if L == 'ru' else f"×{lo[1]:.2f} ({t(L, FAMN[lo[0]])}) עד ×{hi[1]:.2f} ({t(L, FAMN[hi[0]])}) בשנה"))
    def _lag_txt(en_):
        xs = [(f, lg[f]) for f in ('SC', 'ION', 'ATOM') if lg.get(f) is not None]
        return ', '.join(f"{t(L, FAMN[f])} {v}" for f, v in xs)
    o.append((f"Reading the ledger. The reliable part is the shape, not the digits: the count frontier of the two largest families has not moved for years while the announced frontier lies an order of magnitude above it (F1); the error frontier improves by {_rate_txt(True)} where the series has more than two points, and the medians reach the frontier's value with a lag of years ({_lag_txt(True)}) (F2); and the adoption curves — codes on hardware, links, integrated control — are set by the delivery of the machines the register already lists as planned, discounted by how often such rows have slipped (F3–F5). What the ledger cannot do is time a single machine; what it can do is be wrong in public, one edition later.\n\n" if en else
              (f"Как читать реестр прогнозов. Надёжна форма, а не цифры: фронт числа кубитов у двух крупнейших семейств не двигался годами, тогда как анонсированный фронт лежит на порядок выше (F1); фронт ошибок улучшается {_rate_txt(False)}, где в серии больше двух точек, а медианы доходят до значения фронта с отставанием в годы ({_lag_txt(False)}) (F2); кривые принятия — коды на железе, связи, интегрированное управление — задаются поставкой машин, которые реестр уже числит запланированными, с дисконтом на то, как часто такие строки сползали (F3–F5). Чего реестр прогнозов не может — датировать отдельную машину; что может — оказаться неправым публично, одним изданием позже.\n\n" if L == 'ru' else
               f"קריאת הפנקס. החלק האמין הוא הצורה, לא הספרות: חזית מספר הקיוביטים של שתי המשפחות הגדולות ביותר לא זזה זה שנים, בעוד שהחזית המוכרזת נמצאת סדר גודל אחד מעליה (F1); חזית השגיאה משתפרת בקצב של {_rate_txt(False)} היכן שבסדרה יש יותר משתי נקודות, והחציונים מגיעים לערך החזית בפיגור של שנים ({_lag_txt(False)}) (F2); ועקומות האימוץ — קודים על חומרה, קישורים, בקרה משולבת — נקבעות לפי האספקה של המכונות שהמרשם כבר מונה כמתוכננות, במשקל מופחת לפי התדירות שבה שורות כאלה נדחו (F3–F5). מה שהפנקס אינו יכול לעשות הוא לתזמן מכונה בודדת; מה שהוא יכול לעשות הוא לטעות בפומבי, מהדורה אחת מאוחר יותר.\n\n")))
    # ---------- two dated notes under the ledger (review R4, 28 Dec 2026). They change no forecast: the table above keeps its frozen wording
    # and ranges (data/ledger/<edition>.json); the notes say how the series behind F1 and F2 are dated, and where F3 and F6 stand against
    # their own thresholds.
    # (1) Finding REG-005: a frontier point is a device's present width, or its present ranked error, at the year its status date names.
    # The witnesses, read at their sources (the register's cells of H1, H2 and Heron r1 quote them with dates):
    #   System Model H1 — 10 qubits at its start (2020), 12 from 2021, 20 from June 2022 (Quantinuum, 14 Jun 2022 and 9 May 2023);
    #                     3.0(1)e-3 by parallel randomized benchmarking on the ten qubits (arXiv:2107.07505, 16 Jul 2021; the builder's
    #                     blog places that experiment on H1), where the ranked 1.0e-3 is the data sheet of 9 Jun 2025
    #   System Model H2 — 32 qubits at its launch (9 May 2023), 56 from June 2024 (arXiv:2406.02501, p. 2)
    #   IBM Heron r1    — the ranked 4.77e-3 is dated 3 Jul 2024 (arXiv:2410.00916, Table V)
    # One substitution at a time, with the series' own formulas, shows the size of the effect; neither is a rebuilt history.
    H1_START_Q, H1_ERR_2021 = 10, 3.0e-3
    _h1 = next((m for m in MS if m['id'] == 'quantinuum-h1'), None)
    _dated = ''
    if _h1 and ion_rate and fr['ION'] and efr['ION'] and er.get('ION') and _h1['year'] == fr['ION'][0][0] == efr['ION'][0][0]:
        _fr_alt = frontier('ION', [dict(m, qg=H1_START_Q) if m['id'] == 'quantinuum-h1' else m for m in bdev])
        _rate_alt = rate(_fr_alt)
        _2027_alt = _fr_alt[-1][1] * (_rate_alt ** (2027 - _fr_alt[-1][0]))
        _lo_alt = int(_2027_alt // 10 * 10)
        _d = {}
        for m in dev:
            if m['family'] == 'ION' and m['err'] is not None and m['year'] and not (m['flags'] & EXCL_ERR_FLAGS):
                _d[m['year']] = min(_d.get(m['year'], 1.0), H1_ERR_2021 if m['id'] == 'quantinuum-h1' else m['err'])
        _run = 1.0; _efr_alt = []
        for _y in sorted(_d):
            _run = min(_run, _d[_y]); _efr_alt.append((_y, _run))
        _er_alt = erate(_efr_alt)
        if _rate_alt and _er_alt and abs(_rate_alt - ion_rate) > 0.005 and abs(_er_alt - er['ION']) > 0.005:
            _dated = t(L, (
            f"Dating the series. A point of a frontier series is a device's present width, or its present ranked error, set at the year its status date names; it does not record what the device had reached by that year. Witnesses, each read at its source in December 2026: System Model H1 started in 2020 with {H1_START_Q} qubits, ran 12 from 2021 and has run {fmt_n(_h1['q'])} since June 2022; System Model H2 started in 2023 with 32 qubits and has run 56 since June 2024; the error of IBM Quantum Heron r1 that stands at 2023 was measured on 3 July 2024; and the error of H1 that stands at 2020 comes from a data sheet of June 2025, where the ten-qubit H1 of July 2021 measured 3.0(1)×10⁻³. One substitution at a time shows the size of the effect: with the width H1 started with, the trapped-ion count series grows by ×{_rate_alt:.2f} a year where ×{ion_rate:.2f} stands and gives ≈{fmt_n(round(_2027_alt))} for 2027, so that the lower end of F1c would read {_lo_alt} where {ion_lo} stands; with the error measured in 2021, the trapped-ion error frontier improves by ×{_er_alt:.2f} a year where ×{er['ION']:.2f} stands. Neither is a rebuilt history: that takes, for every device and every year, the width in service and the figure measured then, and the register holds each device's latest. The forecasts keep their frozen wording and ranges and are scored against them.\n\n",
            f"Как датированы серии. Точка серии фронта — это сегодняшняя ширина устройства или его сегодняшняя ранжированная ошибка, поставленная на год, который называет дата его статуса; она не говорит, чего устройство достигло к тому году. Свидетельства, каждое прочитано у источника в декабре 2026 года: System Model H1 начала работу в 2020 году с {H1_START_Q} кубитами, с 2021 года работала с 12, а с июня 2022 года работает с {fmt_n(_h1['q'])}; System Model H2 начала работу в 2023 году с 32 кубитами и с июня 2024 года работает с 56; ошибка IBM Quantum Heron r1, стоящая на 2023 годе, измерена 3 июля 2024 года; ошибка H1, стоящая на 2020 годе, взята из спецификации производителя от июня 2025 года, тогда как десятикубитная H1 в июле 2021 года показала 3.0(1)×10⁻³. Размер эффекта показывает замена по одной: с шириной, с которой H1 начинала, серия числа кубитов у ионов растёт в ×{_rate_alt:.2f} в год вместо ×{ion_rate:.2f} и даёт ≈{fmt_n(round(_2027_alt))} к 2027 году, так что нижняя граница F1c была бы {_lo_alt} вместо {ion_lo}; с ошибкой, измеренной в 2021 году, фронт ошибок у ионов улучшается в ×{_er_alt:.2f} в год вместо ×{er['ION']:.2f}. Ни то ни другое не восстановленная история: для неё нужны ширина в работе и измеренная тогда цифра для каждого устройства и каждого года, а реестр хранит последние значения каждого устройства. Прогнозы сохраняют замороженные формулировки и диапазоны и оцениваются по ним.\n\n",
            f"תיארוך הסדרות. נקודה בסדרת חזית היא הרוחב הנוכחי של ההתקן, או השגיאה המדורגת הנוכחית שלו, המוצבים בשנה שתאריך הסטטוס שלו נוקב בה; היא אינה מתעדת לאן הגיע ההתקן עד אותה שנה. עדויות, שכל אחת מהן נקראה במקור שלה בדצמבר 2026: System Model H1 החלה לפעול ב-2020 עם {H1_START_Q} קיוביטים, פעלה עם 12 החל מ-2021 ופועלת עם {fmt_n(_h1['q'])} מאז יוני 2022; System Model H2 החלה לפעול ב-2023 עם 32 קיוביטים ופועלת עם 56 מאז יוני 2024; השגיאה של IBM Quantum Heron r1 שעומדת בשנת 2023 נמדדה ב-3 ביולי 2024; והשגיאה של H1 שעומדת בשנת 2020 לקוחה מגיליון נתונים מיוני 2025, ואילו H1 בת עשרת הקיוביטים מדדה 3.0(1)×10⁻³ ביולי 2021. החלפה אחת בכל פעם מראה את גודל ההשפעה: עם הרוחב שבו החלה H1, סדרת מספר הקיוביטים של היונים הלכודים גדלה בקצב של ×{_rate_alt:.2f} בשנה במקום ×{ion_rate:.2f} ונותנת ≈{fmt_n(round(_2027_alt))} ל-2027, כך שהקצה התחתון של F1c היה {_lo_alt} במקום {ion_lo}; עם השגיאה שנמדדה ב-2021, חזית השגיאה של היונים הלכודים משתפרת בקצב של ×{_er_alt:.2f} בשנה במקום ×{er['ION']:.2f}. אף אחת מהשתיים אינה היסטוריה משוחזרת: לשם כך נדרשים, לכל התקן ולכל שנה, הרוחב שהיה בשימוש והנתון שנמדד אז, והמרשם מחזיק את הערכים האחרונים של כל התקן. התחזיות שומרות על הניסוח ועל הטווחים הקפואים שלהן ומקבלות ציון מולם.\n\n"))
    if _dated: o.append(_dated)
    # (2) Finding REG-012: where F3 and F6 stand against their own thresholds, and what their frozen text leaves unassigned. The frozen
    # values are read from the edition's ledger; the breakdown of F3's growth is a dated observation (the register of tag 2026.09 against
    # the register of 28 Dec 2026: 45 rows list a code in both, 3 no longer do, 23 rows of the frozen register gained a code entry and
    # 3 rows are new; of those 26, the earliest code source of 22 is older than 30 Sep 2026 — the four later ones are IBM Nighthawk r2,
    # D-Wave's dual-rail system, ETH Zurich's 41-qubit processor and Zhejiang's bivariate-bicycle processor).
    def _frozen_now(fid):
        try:
            _fz = json.load(open(os.path.join(ROOT, 'data', 'ledger', str(M.get('edition')) + '.json'), encoding='utf-8'))
        except (OSError, ValueError):
            return None
        return next((x.get('now') for x in _fz.get('forecasts', []) if x.get('id') == fid), None)
    _f3 = re.match(r'\s*(\d+)\s*/\s*(\d+)\s*$', _frozen_now('F3') or '')
    _single = [(rid, y) for rid, y in due if re.fullmatch(r'\s*20\d\d\s*', y or '')]
    _ne = [rid for rid, y in due if all(r['verdict'] == 'NOT EVALUABLE' for r in R if r['roadmap_id'] == rid)]
    if _f3 and due:
        _c0, _l0 = int(_f3.group(1)), int(_f3.group(2)); _ed = M.get('edition')
        _passed = 2 if len(codem) >= 65 else (1 if len(codem) >= 55 else 0)
        _and = t(L, (' and ', ' и ', ' ו-'))
        _sgl = _and.join(f"{mdcell(due_label(rid))} ({y})" for rid, y in _single); _nev = _and.join(mdcell(due_label(rid)) for rid in _ne)
        o.append(t(L, (
            f"Scoring F3 and F6. F3 counts the register rows that list a code, roadmap rows included. When the forecast was frozen with edition {_ed} the register held {_c0} such machines and {_l0} closed loops; it holds {len(codem)} and {len(inloop)} today"
            + ({2: ", so the count has already passed both of its lower bounds (55 for 2027.09, 65 for 2028.09) and what the forecast still risks is the number of closed loops", 1: ", so the count has already passed its lower bound for 2027.09 (55)", 0: ""}[_passed])
            + ". The count grew mostly by reading: on 28 December 2026, 26 of the rows that list a code had not listed one at the freeze (23 were in the register without it, three are new to it), and for 22 of the 26 the source is older than the freeze. The frozen text also leaves one outcome unassigned: 52 to 54 machines with six or more closed loops is below the expected value and above the falsifier. F6 expects that at least two of three checkpoints of 2028 miss and does not name the three. "
            + f"The register holds {len(due)} roadmaps with a date up to 2028" + (f"; a single year stands on {_sgl}, a range of years on the others" if _single else "; a range of years stands on each")
            + (f"; and no case of {_nev} can be evaluated for want of published figures" if _ne else "")
            + ". The frozen text does not say how a value between the range and the falsifier, a range of years or a roadmap without figures is scored.\n\n",
            f"Как оцениваются F3 и F6. F3 считает строки реестра, указывающие код, вместе со строками дорожных карт. Когда прогноз заморозили с изданием {_ed}, в реестре таких машин было {_c0}, а замкнутых циклов — {_l0}; сегодня их {len(codem)} и {len(inloop)}"
            + ({2: ", так что число уже прошло обе свои нижние границы (55 к 2027.09, 65 к 2028.09), и под риском у прогноза остаётся число замкнутых циклов", 1: ", так что число уже прошло нижнюю границу на 2027.09 (55)", 0: ""}[_passed])
            + ". Число выросло главным образом за счёт чтения: на 28 декабря 2026 года 26 строк с кодом не указывали его в момент заморозки (23 были в реестре без кода, три строки новые), и у 22 из этих 26 источник старше заморозки. Замороженный текст оставляет без оценки и один исход: от 52 до 54 машин при шести и более замкнутых циклах — ниже ожидаемого значения и выше порога опровержения. F6 ожидает, что как минимум две из трёх контрольных точек 2028 года промахнутся, и не называет эти три. "
            + f"Дорожных карт с датой не позже 2028 года в реестре {len(due)}" + (f"; один год стоит у {_sgl}, диапазон лет — у остальных" if _single else "; у каждой стоит диапазон лет")
            + (f"; ни один случай у {_nev} нельзя оценить из-за отсутствия опубликованных цифр" if _ne else "")
            + ". Замороженный текст не говорит, как оценивать значение между диапазоном и порогом опровержения, диапазон лет и дорожную карту без цифр.\n\n",
            f"מתן ציון ל-F3 ול-F6. F3 סופרת את שורות המרשם המציינות קוד, כולל שורות של מפות דרכים. כאשר התחזית הוקפאה עם מהדורת {_ed}, המרשם החזיק {_c0} מכונות כאלה ו-{_l0} לולאות סגורות; היום הוא מחזיק {len(codem)} ו-{len(inloop)}"
            + ({2: ", כך שהספירה כבר עברה את שני הספים התחתונים שלה (55 ל-2027.09, 65 ל-2028.09), ומה שהתחזית עדיין מסכנת הוא מספר הלולאות הסגורות", 1: ", כך שהספירה כבר עברה את הסף התחתון שלה ל-2027.09 (55)", 0: ""}[_passed])
            + ". הספירה גדלה בעיקר מתוך קריאה: ב-28 בדצמבר 2026, 26 מהשורות המציינות קוד לא ציינו קוד בעת ההקפאה (23 היו במרשם בלעדיו, ושלוש חדשות בו), ואצל 22 מתוך ה-26 המקור קודם להקפאה. הטקסט הקפוא גם משאיר תוצאה אחת ללא הכרעה: 52 עד 54 מכונות עם שש לולאות סגורות או יותר — מתחת לערך הצפוי ומעל סף ההפרכה. F6 מצפה שלפחות שתיים מתוך שלוש נקודות הביקורת של 2028 יחטיאו, ואינה נוקבת בשלוש. "
            + f"במרשם {len(due)} מפות דרכים עם תאריך עד 2028" + (f"; שנה אחת מופיעה אצל {_sgl}, טווח שנים — אצל האחרות" if _single else "; אצל כל אחת מהן מופיע טווח שנים")
            + (f"; ואי אפשר להעריך אף מקרה של {_nev} בהיעדר נתונים מפורסמים" if _ne else "")
            + ". הטקסט הקפוא אינו אומר כיצד מקבלים ציון ערך שבין הטווח לסף ההפרכה, טווח שנים ומפת דרכים ללא נתונים.\n\n")))
    if en:
        with open(os.path.join(ROOT, 'data', 'forecast-ledger.json'), 'w', encoding='utf-8', newline='\n') as fh:
            json.dump({'edition': M.get('edition'), 'written': 'by build/machines_chapter.py from the register of ' + str(src.get('register', '')), 'forecasts': ledger}, fh, ensure_ascii=False, indent=1); fh.write('\n')

    # ---------- 8.6 where the architecture goes
    H("### 8.6 " + ("Where the architecture is going" if en else ("Куда идёт архитектура" if L == 'ru' else "לאן מועדת הארכיטקטורה")))
    nsup = sum(1 for v in verdicts.values() if v == 'yes'); npart = sum(1 for v in verdicts.values() if v == 'part'); nno = sum(1 for v in verdicts.values() if v == 'no')
    def _empty(ln):
        a = voidshare.get(ln, (0, N)); b = undshare.get(ln, (0, N)); return pct(a[0] + b[0], N)
    o.append((f"Of the {_NW.word('en', nh)} hypotheses, {nsup} are supported, {npart} partly and {nno} not. **From count to encoded qubits and links.** The three layers most often empty on a machine — code, decoder and interconnect, with no technology or an undisclosed one on {_empty('7')}, {_empty('8')} and {_empty('9')} of the machines — are the layers every fault-tolerant roadmap must fill (H4, H5, H6): the next generation of quantum computers will be judged by the logical error per cycle and by the link between modules, not by the count (H1). **A division of roles between families rather than a winner.** The largest devices are tweezer arrays, the best gate is an ion trap and the fastest clock a transmon lattice; the medians no longer converge once each figure is read in its own comparability class (H2) while the extremes stay apart; hardware is shared only between kindred families while codes and decoders cross all of them (§8.1) — and the roadmaps assume many modules joined by links rather than one module grown large (H5). **The slow variable is control.** Integrated control is a necessity where the physics forces it and a plan elsewhere (H3); the map's placement attribute will move last. **The binding constraint is the error budget.** Roadmaps are short on qubits too (a median ×{med_q:,.0f}) but far more on error (×{med_e:,.0f}) (H6), so the machines that matter next are the ones that move the logical error per operation, whatever their qubit count.\n\n" if en else
              (f"Из {_NW.ru_gen(nh)} гипотез {nsup} подтверждены, {npart} — частично, {nno} — нет. **От числа кубитов — к закодированным кубитам и связям.** Три слоя, чаще всего пустые у машины, — код, декодер и межсоединение: без технологии или с нераскрытой у {_empty('7')}, {_empty('8')} и {_empty('9')} машин — это слои, которые должна заполнить каждая отказоустойчивая дорожная карта (H4, H5, H6): следующее поколение квантовых компьютеров будут судить по логической ошибке на цикл и по связи между модулями, а не по числу (H1). **Разделение ролей между семействами, а не победитель.** Крупнейшие устройства — массивы пинцетов, лучший вентиль — ионная ловушка, самый быстрый такт — трансмонная решётка; медианы перестают сходиться, когда каждая цифра читается в своём классе сравнимости (H2), крайние значения остаются врозь; железо делится только между родственными семействами, а коды и декодеры пересекают все границы (§8.1) — и дорожные карты предполагают много модулей, соединённых связями, а не один разросшийся модуль (H5). **Медленная переменная — управление.** Интегрированное управление — необходимость там, где его вынуждает физика, и план в остальных местах (H3); атрибут размещения на карте сдвинется последним. **Связывающее ограничение — бюджет ошибок.** Дорожные карты не дотягивают и по кубитам (медиана ×{med_q:,.0f}), но куда сильнее по ошибке (×{med_e:,.0f}) (H6), поэтому машины, которые важны дальше, — те, что сдвигают логическую ошибку на операцию, каково бы ни было их число кубитов.\n\n" if L == 'ru' else
               f"הפסק *נתמכת* ניתן ל-{nsup} מתוך {_NW.word('he', nh, 'f')} ההשערות, *נתמכת חלקית* ל-{npart} מהן ו*אינה נתמכת* ל-{nno} מהן. **ממספר הקיוביטים אל קיוביטים מקודדים ואל קישורים.** שלוש השכבות הריקות לרוב במכונה — קוד, מפענח וחיבור בין-מודולי, ללא טכנולוגיה או עם טכנולוגיה שלא נחשפה ב-{_empty('7')}, {_empty('8')} ו-{_empty('9')} מהמכונות — הן השכבות שכל מפת דרכים לחישוב סובלני לתקלות חייבת למלא (H4, H5, H6): הדור הבא של המחשבים הקוונטיים יישפט לפי השגיאה הלוגית למחזור ולפי הקישור בין מודולים, לא לפי מספר הקיוביטים (H1). **חלוקת תפקידים בין המשפחות, ולא מנצח.** ההתקנים הגדולים ביותר הם מערכי מלקחיים אופטיים, השער הטוב ביותר הוא במלכודת יונים, וקצב השעון המהיר ביותר — בסריג טרנסמונים; החציונים חדלים להתכנס משקוראים כל נתון במחלקת ההשוואה שלו (H2), בעוד שהקצוות נשארים מרוחקים; חומרה משותפת רק למשפחות קרובות, ואילו קודים ומפענחים חוצים את כולן (§8.1) — ומפות הדרכים מניחות מודולים רבים המחוברים בקישורים ולא מודול אחד שגדל (H5). **המשתנה האיטי הוא הבקרה.** בקרה משולבת היא הכרח היכן שהפיזיקה כופה אותה, ותוכנית במקומות אחרים (H3); תכונת מיקום הבקרה במפה תזוז אחרונה. **האילוץ המכריע הוא תקציב השגיאה.** מפות הדרכים חסרות גם בקיוביטים (בחציון ×{med_q:,.0f}), אך הרבה יותר בשגיאה (×{med_e:,.0f}) (H6), ולכן המכונות שחשובות מעתה הן אלה שמזיזות את השגיאה הלוגית לפעולה, יהיה מספר הקיוביטים שלהן אשר יהיה.\n\n")))

    # ---------- 8.7 verification and limits
    H("### 8.7 " + ("Verification and limits" if en else ("Проверка и границы" if L == 'ru' else "אימות ומגבלות")))
    ev_layer = {}
    for m in MS:
        for ln, cells in m['layers'].items():
            for c in cells:
                if c['role'] != 'primary': continue
                a = ev_layer.setdefault(ln, [0, 0]); a[1] += 1; a[0] += bool(c['evidence'].get('verified'))
    def eg(ln): a = ev_layer.get(ln, [0, 0]); return f"{pct(a[0], a[1])} ✅ ({a[0]}/{a[1]})"
    pressonly = sorted(m['name'] for m in MS if m['evidence_counts']['verified'] == 0)
    H("**" + ("What each verdict rests on" if en else ("На чём стоит каждый вердикт" if L == 'ru' else "על מה נשען כל פסק")) + "**")
    o.append(("| Hypothesis | Verdict | Sample | Filters applied | Evidence grade of the inputs | What would overturn it |" if en else
              ("| Гипотеза | Вердикт | Выборка | Применённые фильтры | Уровень доказательности входов | Что его опрокинуло бы |" if L == 'ru' else
               "| השערה | פסק | מדגם | מסננים שהופעלו | דרגת הראיות של הקלטים | מה היה הופך אותו |")) + "\n|---|---|---|---|---|---|\n")
    rows = [
        ('H1', f"{len(gdev)} " + t(L, ('gate-capable devices', 'устройств с вентилями', 'התקנים בעלי שערים')), t(L, ('status ∈ {deployed, demonstrated, retired}; no target/component/analogue/no-gate flag', 'статус ∈ {в эксплуатации, продемонстрирована, выведена}; без флагов цели/компонента/аналога/без вентиля', 'סטטוס ∈ {בהפעלה, הודגם, הוצא משימוש}; ללא סימון מטרה/רכיב/אנלוגי/ללא שער')), t(L, ('register field `physical_qubits_num` (press-level for most machines)', 'поле реестра `physical_qubits_num` (для большинства машин — уровень прессы)', 'שדה המרשם `physical_qubits_num` (ברמת עיתונות ברוב המכונות)')), t(L, ('a gate-capable median of another family above the atoms’, or a larger gate-capable device outside the atoms', 'медиана другого семейства по устройствам с вентилями выше атомной или крупнейшее устройство с вентилями не у атомов', 'חציון של משפחה אחרת בהתקנים בעלי שערים שגבוה מזה של האטומים, או התקן בעל שערים גדול יותר מחוץ לאטומים'))),
        ('H2', ', '.join(f"{t(L, FAMN[f])} {len(errs[f])}" for f in FAM_ORDER if errs[f]), t(L, ('devices; hero-pair, target and component numbers excluded', 'устройства; исключены рекордные пары, цели и компоненты', 'התקנים; בלי ערכי זוגות שיא, מטרות ורכיבים')), t(L, ('register field `err_2q_median` (paper-level where a figure is cited, else press)', 'поле реестра `err_2q_median` (уровень статьи, где цитируется рисунок, иначе пресса)', 'שדה המרשם `err_2q_median` (ברמת מאמר כאשר מצוטט איור, אחרת עיתונות)')), t(L, ('a family median more than ×2 from the others, or a non-ion best', 'медиана семейства дальше ×2 от остальных или лучшее значение не у ионов', 'חציון משפחה הרחוק יותר מ-×2 מהאחרים, או ערך טוב ביותר שאינו של יונים'))),
        ('H3', f"{N}", t(L, ('none (all rows); the ≥ 100-qubit clause on devices', 'нет (все строки); условие ≥ 100 кубитов — по устройствам', 'אין (כל השורות); התנאי של ≥ 100 קיוביטים — על התקנים')), t(L, ('control layer cells: ', 'ячейки слоя управления: ', 'תאי שכבת הבקרה: ')) + eg('5'), t(L, ('integrated control on more than 30 % of machines, or a ≥ 100-qubit superconducting device driven cryogenically', 'интегрированное управление более чем у 30 % машин или сверхпроводниковое устройство ≥ 100 кубитов с криогенным управлением', 'בקרה משולבת ביותר מ-30 % מהמכונות, או התקן מוליך-על של ≥ 100 קיוביטים המונע בבקרה קריוגנית'))),
        ('H4', f"{sum(c[1] for c in cohc.values())} " + t(L, ('machines in cohorts 2023–2026', 'машин в когортах 2023–2026', 'מכונות בעוקבות 2023–2026')), t(L, ('cohort = year of the status date', 'когорта = год даты статуса', 'עוקבה = שנת תאריך הסטטוס')), t(L, ('code layer cells: ', 'ячейки слоя кода: ', 'תאי שכבת הקוד: ')) + eg('7'), t(L, ('a falling share across three cohorts, or ten machines with a decoder in the loop', 'падающая доля на трёх когортах или десять машин с декодером в цикле', 'שיעור יורד לאורך שלוש עוקבות, או עשר מכונות עם מפענח בלולאה'))),
        ('H5', f"{N}", t(L, ('primary cells only; none, undisclosed, gap and in-module packaging counted as “no link”', 'только основные ячейки; none, undisclosed, пробел и сборка внутри модуля считаются «нет связи»', 'תאים ראשיים בלבד; none, undisclosed, פער וזיווד בתוך המודול נספרים כ“אין קישור”')), t(L, ('interconnect layer cells: ', 'ячейки слоя межсоединений: ', 'תאי שכבת החיבור הבין-מודולי: ')) + eg('9'), t(L, ('links between modules on a quarter of the machines', 'связи между модулями у четверти машин', 'קישורים בין מודולים ברבע מהמכונות'))),
        ('H6', f"{len(R)} " + t(L, ('roadmap × algorithm rows', 'строк карта × алгоритм', 'שורות של מפת דרכים × אלגוריתם')), t(L, ('verdict = SHORT', 'вердикт = SHORT', 'פסק = SHORT')), t(L, ('register table `roadmap-feasibility` (targets as published by the vendors)', 'таблица реестра `roadmap-feasibility` (цели, как опубликованы вендорами)', 'טבלת המרשם `roadmap-feasibility` (המטרות כפי שפרסמו אותן היצרנים)')), t(L, ('the error deficit larger than the qubit deficit in fewer than half of the SHORT rows', 'дефицит по ошибке больше дефицита по кубитам менее чем в половине строк SHORT', 'גירעון בשגיאה הגדול מהגירעון בקיוביטים בפחות ממחצית משורות ה-SHORT'))),
    ]
    for h, n_, filt, evg, over in rows:
        o.append(f"| {h} | {t(L, VER[verdicts[h]])} | {n_} | {filt} | {evg} | {over} |\n")
    o.append("\n")
    o.append((f"Limits. The cohort is the year of the register's status date, which mixes first light, general availability and the latest milestone; the classifiers are string rules over free-text fields, printed at the top of the chapter's generator in the Atlas's repository (`build/machines_chapter.py`) so that a reviewer can object to a rule rather than to a number; the population is the register's, which favours machines with an English-language document. {len(pressonly)} machines have no verified cell at all (press pages only) and enter the counts at press level: " + ', '.join(mdcell(x) for x in pressonly) + ". Every hypothesis is re-tested by each build; a verdict that flips between editions is itself a finding and will be reported in the changelog.\n\n" if en else
              (f"Границы. Когорта — год даты статуса в реестре, смешивающий первый запуск, общую доступность и последнюю веху; классификаторы — строковые правила над свободным текстом, напечатанные в начале `build/machines_chapter.py`, чтобы рецензент мог возразить правилу, а не числу; популяция — реестровая, с перекосом к машинам, у которых есть документ на английском языке. {len(pressonly)} машин не имеют ни одной подтверждённой ячейки (только пресс-релизы) и входят в подсчёты на уровне прессы: " + ', '.join(mdcell(x) for x in pressonly) + ". Каждая гипотеза перепроверяется при каждой сборке; вердикт, изменившийся между изданиями, — сам по себе результат и будет отмечен в списке изменений.\n\n" if L == 'ru' else
               f"מגבלות. העוקבה היא השנה של תאריך הסטטוס במרשם, שבה מתערבבים הפעלה ראשונה, זמינות כללית ואבן הדרך האחרונה; המסווגים הם כללי מחרוזות על שדות טקסט חופשי, המודפסים בראש המחולל של הפרק במאגר האטלס (`build/machines_chapter.py`) כדי שסוקר יוכל להתנגד לכלל ולא למספר; האוכלוסייה היא זו של המרשם, המעדיף מכונות שיש להן מסמך באנגלית. ל-{len(pressonly)} מכונות אין אף תא מאומת (דפי עיתונות בלבד), והן נכנסות לספירות ברמת עיתונות: " + ', '.join(mdcell(x) for x in pressonly) + ". כל השערה נבחנת מחדש בכל בנייה; פסק שמתהפך בין מהדורות הוא ממצא בפני עצמו, ויצוין ביומן השינויים.\n\n")))
    return ''.join(o)


if __name__ == '__main__':
    import sys
    lang = sys.argv[1] if len(sys.argv) > 1 else 'en'
    sys.stdout.write(sec_machines(lang))
