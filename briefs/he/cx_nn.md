---
id: cx_nn
name: סריג סטטי של שכנים קרובים
layer: "4 קישוריות והובלה"
status: demonstrated
since: 2014
one_line: גרף צימוד שנקבע ברמת המסכה, שבו כל קיוביט מקיים אינטראקציה רק עם שכניו הליתוגרפיים; טופולוגיית ברירת המחדל שבבסיס כל מעבד מוליך-על וכל מעבד ספינים שהוצבו בשטח.
verdict: לא בחירת תכנון אלא שארית של הליתוגרפיה המישורית. מטעמי גאומטריה הוא מגביל את הקודים למשפחת קודי המשטח והצבע, וכל מפלט ממנו שהוכרז הוא מפת דרכים, לא חומרה.
updated: 2026-09-30
---

Λ = מקדם דיכוי השגיאות לכל צעד במרחק הקוד; QBI = DARPA Quantum Benchmarking Initiative (שלב A — רעיון → B — תוכנית מו״פ → C — אימות ותיקוף (V&V) ממשלתיים); G1–G7 = מחלקות היעדים של הדוח (ראו "שחקנים וכלכלה").

## זהות ומוצא
פרימיטיב של קישוריות, לא סוג של קיוביט: גרף האינטראקציות מוקפא ברמת המסכה, וכל אתר מצומד רק לשכניו הליתוגרפיים, משום שצימודים קיבוליים/השראתיים וצימודי חילוף דועכים על פני מיקרונים וננומטרים. נקודת העוגן היא Barends et al. (Google/UCSB, 2014-02): חמישה קיוביטי Xmon במערך ליניארי של שכנים קרובים, 2Q עד 99.4%, בסף של קוד המשטח [D][284]. סריג ה-heavy-hex של IBM הופיע ב-2019 כבנייה של *קוד* — הכלאה של קוד המשטח וקוד Bacon–Shor עם קיוביטי דגל, שהפחיתה את התנגשויות התדר בין קיוביטים בתדר קבוע "בכמה סדרי גודל" במחיר מספר התיאום [S][476]; מעבד הדגל חזר מאז לסריג ריבועי [C][49].
תכונות: זיקה מיוצרת לחלוטין; אין לו קבוע זמן, קריאה או בקרה משלו — טופולוגיה, לא התקן; סטטי, ליתוגרפי, שגיאה קוהרנטית: "סריג heavy-hex (דרגה 2.3) או סריג ריבועי (דרגה 3.5–3.6) עם מצמדים על השבב; ההפרעה ההדדית ZZ היא המס" (רשומת הגרף).

## פיזיקה וגבולות
הרצפה אינה רצפת קוהרנטיות. צימוד הפועל תמיד משאיר ZZ שיורי; מצמדים ברי-כוונון מאפסים את החלק הסטטי, אך מוסיפים קו שטף, מסלול דליפה ורגישות לרעש שטף [S][476]. בתקציב השגיאות המלא היחיד שפורסם בקנה מידה של קוד — הריצה של Google במרחק d=7 על Willow — ההפרעה ההדדית של ה-CZ תורמת 5.5×10⁻⁴ [D][1]. האילוץ המכריע הוא גאומטרי: קוד מייצב עם בדיקות מקומיות דו-ממדיות מקיים את חסם Bravyi–Poulin–Terhal, kd² ≲ n, ולכן הטופולוגיה הזאת מארחת רק את משפחת קודי המשטח והצבע, בסדר גודל של 2d² קיוביטים פיזיים לכל קיוביט לוגי — קצב שאף קיוביט טוב יותר אינו יכול להעלות. המס השני הוא הניתוב: אינטראקציה שרירותית על גרף מדרגה 2.3–3.6 עולה בעומק SWAP הגדל עם קוטר הסריג. רק שבירת המקומיות הדו-ממדית מזיזה את הרצפה.

לסימולציה ספרתית של המילטוניאנים סריגיים שאינם תלויים בזמן ובעלי טווח סופי, בממד קבוע, קישוריות של שכנים קרובים היא כמעט מיטבית: מעגל של שכנים קרובים מגיע לעומק O(T log(nT/ε)) עם O(nT log(nT/ε)) שערים ו-O(n) קיוביטי עזר, עבור n קיוביטים, זמן התפתחות T ושגיאה ε, לעומת חסם תחתון בלתי מותנה של Ω(log n / log log n) לעומק, עבור דינמיקת XXZ אחידה בזמן קבוע [P][894]. הספירה מניחה סיבובים חד-קיוביטיים מדויקים; סינתזה מעל ערכת שערים סופית מוסיפה גורם פולי-לוגריתמי.

## מצב ההנדסה העדכני
המיטב שהודגם הוא זוג מבודד: CZ של IQM במצמד בר-כוונון בשטף, 99.93% לאורך 40 שעות, עם 1Q של 99.98% וקריאה בו-זמנית של >99.94% באותו התקן [D][38]. הטיפוסי בקנה מידה הוא השגיאה לכל שער בשכבה בצי המכונות של IBM, 3.7×10⁻³ טיפוסית ו-1.9×10⁻³ במיטבה (יולי 2026), שנמדדה על כל הרוחב [D][33]. הפער של ≈5× בין זוג מאופיין לשכבה ברוחב מלא הוא מס הסריג; בתוכו שולט השער הדו-קיוביטי, כ-40% מתקציב קוד הצבע של Google [D][41]. מערכי ספין ממפעלי ייצור נמצאים דור אחד מאחור, 2Q של 99.04–99.56% [D][189].

| שנה | נתון | מי | תג+מפתח |
|---|---|---|---|
| 2014-02 | מערך ליניארי של חמישה קיוביטים, 2Q עד 99.4% | Google/UCSB | [D][284] |
| 2024-12 | קוד משטח d=7, 105 q, Λ=2.14; הפרעה הדדית של CZ 5.5×10⁻⁴ | Google Quantum AI | [D][1] |
| 2025-11 | Nighthawk: 120 q, 218 מצמדים, 5,000 שערי 2Q למעגל | IBM | [C][49] |
| 2026-04 | שנים-עשר שבבונים בריצוף של 108 q, חציון 2Q 99.1% (99.5% ב-36 q) | Rigetti | [C][36] |

## ייצור, חומרים ושרשרת האספקה
סריגי מוליכי-על הם שכבות דקות של צמתי Nb/Al המעוצבות בליתוגרפיית DUV או בקרן אלקטרונים; EUV אינו נדרש, ואף סריג טרנסמונים שהוצב בשטח אינו משתמש בו — IBM מייצרת על 300 mm ב-Albany, ו-Google בתוך הבית. מערכי נקודות ספין מתאימים מלכתחילה למפעלי ייצור ותלויים ב-EUV: Intel על 300 mm, >24,000 התקנים לפרוסה [D][199] ו-96% הצלחה בכוונון ב-232 התקנים בפרוסה אחת [D][766]; GlobalFoundries 22FDX עבור Quantum Motion; FD-SOI של STMicroelectronics עבור Quobly [C][G:QUOBLY-115M-2026-06]. האחידות, לא הנאמנות המרבית, היא שמגבילה את הענף הזה: בהתקן שמונת הקיוביטים של imec היה שער דו-קיוביטי מתוקף באחד מארבעת הזוגות [D][197]. החשיפה לפיקוח על יצוא נצמדת למכונה, לא לטופולוגיה (ECCN 4A906, 3A904, 3A901.a) [G][301].

## בקרה, קריאה ועומס הקלט-פלט
הסריג אינו קונה חיסכון בחיווט. Nighthawk נושא 218 מצמדים ברי-כוונון עבור 120 קיוביטים: מספר המצמדים — כ-1.8 קווי שטף לקיוביט מעבר לקווי ההנעה והקריאה — קובע את צמת החיווט [C][49]. ב-10³ אפשר לבנות את צמת החיווט; ב-10⁴ היא נתקלת במגבלות השטח והעומס התרמי של הקריוסטט, שלפיהן מתוכננים שטח החיווט של 0.53 m² ונפח הוואקום של 2.75 m³ לכל תא מודולרי של IBM [C][50]; ב-10⁶ שום פתרון בטמפרטורת החדר אינו סוגר את החשבון. שתי דרכי ההפחתה נמצאות הרחק מתחת לקנה המידה של סריג: בקרת ה-SFQ של SEEQC בטמפרטורת מיליקלווין, המשולבת עם הקיוביטים בשיטת השבב ההפוך, 1Q עד 99.9% [D][304], ומתזמן ה-CMOS הקריוגני של HRL ב-4 K, המריץ 18 קיוביטים ללא אלקטרוניקת זמן אמת בטמפרטורת החדר [D][190].

## תפקיד במחסנית
הוא עומד בבסיס ארכיטקטורת הטרנסמונים (IBM, Google, Rigetti, IQM, Fujitsu), הארכיטקטורה הבוזונית וארכיטקטורת המסילה הכפולה במוליכי-על, ארכיטקטורת הספינים בנקודות קוונטיות בצורן ובגרמניום (Intel, Diraq, Quantum Motion, HRL→IBM), ארכיטקטורת ספיני התורמים בצורן, צומתי ספיני הפגם וארכיטקטורת הטטרון הטופולוגית (מיורנה). הוא מספק את הבדיקות המקומיות הדו-ממדיות שקוד המשטח המסובב וקוד הצבע צריכים, והוא החלופה למצמדים לטווח ארוך על השבב, לספינים מוסעים ול-crossbar בקווים משותפים; המעבר עולה בתכנון מחדש של המסכה. הוא מתנגש עם קודי qLDPC מדרגה ≥6, קודים בעלי קצב גבוה בקישוריות כל-לכל, סכמות של תמורות טרנסוורסליות ומהודים תלת-ממדיים בסדר גודל של cm. מאחר שאין בו שלב הובלה, הוא מוסיף אפס לאיבר ההובלה של השעון הנגזר (= סכום סבב הסינדרום: שכבות שערים + הובלה + קריאה + איפוס); העלות שלו מסתתרת באיבר השערים כעומק SWAP. המשבצת הריקה הסמוכה היא סריג סטטי מדרגה ≥6 בנאמנות שווה לזו של דרגה 3.5.

## ראיות — כיצד נמדדו המספרים
נתוני ההפרעה ההדדית והמצמדים מגיעים מבחינת ביצועים אקראית או מבחינת ביצועים באנטרופיה צולבת על זוגות או על תת-קבוצות קטנות. ההפרעה ההדדית של ה-CZ, 5.5×10⁻⁴, היא רכיב מותאם בתקציב השגיאות של ההתקן כולו של Google, לא מדידה עצמאית; אף ספק אינו מפרסם הפרעה הדדית בו-זמנית על פני הסריג כולו. השגיאה לכל שער בשכבה היא המדד היחיד ברוחב מלא שבשימוש בצי מכונות, ורק IBM מדווחת עליו, ולכן השוואה בין ספקים של מס הסריג אינה אפשרית כיום. הירידה בחציון של Rigetti, 99.5%→99.1%, לאורך הריצוף 36→108 קיוביטים, אינה מיוחסת לגורם כלשהו [C][36].

ספירות הפטנטים של PatSnap לקוחות ממקורות משניים.

## שחקנים וכלכלה
**מי.**
| ארגון | תפקיד | מדינה | מה בדיוק הם עושים | ראיות |
|---|---|---|---|---|
| IBM | מפתח | ארה״ב | סריגי heavy-hex ואחריהם סריגים ריבועיים; Nighthawk עם 120 q | [C][49] |
| Google | מפתח | ארה״ב | סריגים ריבועיים; קוד d=7 על 105 קיוביטים | [D][1] |
| Rigetti | מפתח | ארה״ב | מרצפת שבבונים ל-108 קיוביטים | [C][36] |
| IQM | מפתח | פינלנד | קו טרנסמונים; CZ של 99.93% בזוג מבודד | [D][38] |
| GlobalFoundries | ספק | ארה״ב | פרוסות 22FDX לנקודות ספין | [C][G:GF-QTS-2026-05] |

**כספים.**
- 2026-05-21 · US Dept of Commerce · מכתבי כוונות של CHIPS, תשע חברות (IBM/Anderon $1 B, GlobalFoundries $375 M, Diraq ≤$38 M) · $2.013 B · מכתבי כוונות, לא מחייבים [G:CHIPS-LOI-2026-05]
- 2026-06-02 · IBM · התחייבות קוונטית לחמש שנים · >$10 B · הוכרזה [C][G:IBM-10B-2026-06]
- 2026-07-02 · IQM · רישום למסחר ב-Nasdaq/Helsinki · מזומנים €337 M פרו-פורמה · נסגר [C][G:IQM-LISTING-2026-07]
- 2026-08 · Rigetti · תוצאות הרבעון השני של 2026 · הכנסות $5.1 M, מזומנים $541.3 M · דווחו [C][G:RIGETTI-FIN-2026]

**שוק ושרשרת אספקה.** סריגי טרנסמונים צורכים כלי DUV וקרן אלקטרונים, מכונות הדבקה בשיטת השבב ההפוך, מגברי TWPA ומסדי בקרה; סריגי ספינים צורכים EUV של ASML בתוך Intel, GlobalFoundries ו-STMicroelectronics — נקודת כשל יחידה שענף מוליכי-העל אינו חולק. G1–G3 משלמים על הסריג; G4 הוא היעד שהסריג אינו יכול להשיג בכוחות עצמו.

**קניין רוחני ותקנים.** הקניין הרוחני הוא ברמת המצמד: US 11,727,297 B2 של IBM (הוענק 2023-08-15) תובע מסלול צימוד שני בסימן הפוך המבטל שגיאה קוהרנטית [P][G:IBM-TCOUPLER-PATENT-2023]. סך משפחות הפטנטים הקוונטיים בסקירה של PatSnap שפורסמה ב-2026-06-30: IBM 4,388, Google 2,385 [P][312]. אין תקן לטופולוגיה.

**מפות דרכים ועמידה בהבטחות.** IBM Nighthawk (הובטח 2025-06-10, ל-2025, סופק 2025-12) [C][G:IBM-ROADMAP]; Kookaburra, הצעד הראשון אל מחוץ לקישוריות טהורה של שכנים קרובים (הובטח 2022-05-10 ל-2025, הוגדר מחדש ל-2026, לא סופק נכון ל-2026-09-04) [R][G:IBM-ROADMAP-2022]; Rigetti, חציון של 99.5% ב-108 q (הובטח לסוף 2025, נדחה ל"מאוחר יותר ב-2026", לא קוים) [R][G:RIGETTI-FIN-2026]. IBM מספקת את הסריג הבסיסי בזמן ומחטיאה כל תאריך שמעבר לו.

**פרשנות אסטרטגית.** אם הטופולוגיה הזאת תישאר היחידה שניתן לייצר, המנצחים יהיו מי שמחזיקים בפענוח המקומי הדו-ממדי ובשיעור התקינות — IBM ו-Google במוליכי-על, מפעלי CMOS בספינים — והמפסידות יהיו חברות הזנק של קודים בעלי קצב גבוה, המהמרות על קישוריות שאיש אינו יכול לייצר. אם הדרגה תעלה, המנוף יעבור לקניין הרוחני של המצמדים והזיווד — מה שהפטנטים של IBM על מצמדים ורכישת HRL קונים.

## תחזית ושאלות פתוחות
לאשר או להוריד בדרגה בתוך 12–24 חודשים: האם Kookaburra יסופק עם זיכרון qLDPC על חומרה עם מצמדי c, או יידחה שוב; האם Rigetti תגיע לחציון של 99.5% ב-108 קיוביטים; האם ספק כלשהו יפרסם נתון של הפרעה הדדית בו-זמנית על פני הסריג כולו. התרחיש הטוב ביותר עד 2029: ניתוב מדרגה 6 על השבב מסופק ללא פגיעה בנאמנות, וסריג מישורי מארח זיכרון בעל קצב גבוה. התרחיש הגרוע ביותר: מספר התיאום נשאר סביב 3.5, וקנה המידה נקנה בתקורה של 2d². פתוח: האם הפער בין זוג לרוחב מלא הוא מהותי.

## מקורות
[1] Google Quantum AI and Collaborators, “Quantum error correction below the surface code threshold,” *Nature*, vol. 638, no. 8052, pp. 920–926, Dec. 2024, doi: [10.1038/s41586-024-08449-y](https://doi.org/10.1038/s41586-024-08449-y). [D]
[33] IBM, “IBM Quantum Computing — Hardware and roadmap.” [Online]. Available: https://www.ibm.com/quantum/hardware [D]
[36] Rigetti Computing, Inc., “Rigetti Announces General Availability of 108-Qubit System,” Apr. 7, 2026. [Online]. Available: https://investors.rigetti.com/news-releases/news-release-details/rigetti-announces-general-availability-108-qubit-system [C]
[38] F. Marxer *et al.*, “Above 99.9% Fidelity Single-Qubit Gates, Two-Qubit Gates, and Readout in a Single Superconducting Quantum Device,” *PRX Quantum*, vol. 7, Art. no. 020333, 2026, doi: [10.1103/n86s-2b88](https://doi.org/10.1103/n86s-2b88). [arXiv:2508.16437](https://arxiv.org/abs/2508.16437). [D]
[41] N. Lacroix *et al.*, “Scaling and logic in the color code on a superconducting quantum processor,” *Nature*, vol. 645, no. 8081, pp. 614–619, May 2025, doi: [10.1038/s41586-025-09061-4](https://doi.org/10.1038/s41586-025-09061-4). [arXiv:2412.14256](https://arxiv.org/abs/2412.14256). [D]
[49] IBM, “IBM Delivers New Quantum Processors, Software, and Algorithm Breakthroughs on Path to Advantage and Fault Tolerance,” Nov. 12, 2025. [Online]. Available: https://newsroom.ibm.com/2025-11-12-ibm-delivers-new-quantum-processors,-software,-and-algorithm-breakthroughs-on-path-to-advantage-and-fault-tolerance [C]
[50] C. Dundon, S. Hall, M. Hollister, and A. Lindler, “IBM's new modular architecture for cryogenic systems,” IBM Quantum Computing Blog, Aug. 19, 2026. [Online]. Available: https://www.ibm.com/quantum/blog/modular-cryogenics [C]
[189] P. Steinacker *et al.*, “Industry-compatible silicon spin-qubit unit cells exceeding 99% fidelity,” *Nature*, vol. 646, no. 8083, pp. 81–87, Sep. 2025, doi: [10.1038/s41586-025-09531-9](https://doi.org/10.1038/s41586-025-09531-9). [D]
[190] Members of the HRL Quantum Team and Collaborators, “A digitally controlled silicon quantum processing unit,” [arXiv:2604.16216](https://arxiv.org/abs/2604.16216), Apr. 2026. [D]
[197] A. Nickl *et al.*, “Eight-qubit operation of a 300 mm SiMOS foundry-fabricated device,” *Nat. Commun.*, vol. 17, no. 1, Art. no. 5878, Jul. 2026, doi: [10.1038/s41467-026-74597-6](https://doi.org/10.1038/s41467-026-74597-6). [D]
[199] H. C. George *et al.*, “12-spin-qubit arrays fabricated on a 300 mm semiconductor manufacturing line,” *Nano Lett.*, vol. 25, no. 2, pp. 793–799, Dec. 2024, doi: [10.1021/acs.nanolett.4c05205](https://doi.org/10.1021/acs.nanolett.4c05205). [arXiv:2410.16583](https://arxiv.org/abs/2410.16583). [D]
[284] R. Barends *et al.*, “Superconducting quantum circuits at the surface code threshold for fault tolerance,” *Nature*, vol. 508, no. 7497, pp. 500–503, Apr. 2014, doi: [10.1038/nature13171](https://doi.org/10.1038/nature13171). [arXiv:1402.4848](https://arxiv.org/abs/1402.4848). [D]
[301] US Department of Commerce, Bureau of Industry and Security, “Commerce Control List Additions and Revisions; Implementation of Controls on Advanced Technologies Consistent With Controls Implemented by International Partners,” *Federal Register*, vol. 89, p. 72926, Sep. 6, 2024. [Online]. Available: https://www.federalregister.gov/documents/2024/09/06/2024-19633/commerce-control-list-additions-and-revisions-implementation-of-controls-on-advanced-technologies [G]
[304] C. Jordan *et al.*, “A quantum computer controlled by superconducting digital electronics at millikelvin temperature,” *Nat. Electron.*, vol. 9, no. 3, pp. 287–294, Mar. 2026, doi: [10.1038/s41928-026-01576-6](https://doi.org/10.1038/s41928-026-01576-6). [arXiv:2503.09879](https://arxiv.org/abs/2503.09879). [D]
[312] PatSnap, “Quantum Computing Patent Landscape 2026,” Jun. 30, 2026. [Online]. Available: https://www.patsnap.com/resources/blog/rd-blog/quantum-computing-patent-landscape/ [P]
[476] C. Chamberland, G. Zhu, T. J. Yoder, J. B. Hertzberg, and A. W. Cross, “Topological and subsystem codes on low-degree graphs with flag qubits,” [arXiv:1907.09528](https://arxiv.org/abs/1907.09528), Jul. 2019. [S]
[766] S. F. Neyens *et al.*, “Probing single electrons across 300-mm spin qubit wafers,” *Nature*, vol. 629, no. 8010, pp. 80–85, May 2024, doi: [10.1038/s41586-024-07275-6](https://doi.org/10.1038/s41586-024-07275-6). [D]
[894] Z. Shen, Y. Wu, P. Yao, X. Yuan, and Y. Zhang, “Toward optimal circuit depth for geometrically local Hamiltonian simulation,” [arXiv:2610.01839](https://arxiv.org/abs/2610.01839), Oct. 2026. [P]
