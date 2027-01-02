# The organisations of the Atlas: three files

| File | What it holds | Written by |
|---|---|---|
| `organisations.json` | The snapshot of the register of organisations joined with the Atlas: names, country, the machines each has built, built with others or hosts, the briefs that name it. No people, no money. | `build/orgs.py --import` |
| `profiles.json` | The researched facts of the companies (2 Jan 2027): who a company is, its money, what it makes and for whom, its history. Every fact carries the page it was read on and the words of that page. | by hand, by the rules below; `build/audit/profiles_check.py` checks the form |
| `parties.json` | The organisations that make no machine of the register and stand at one in another role (3 Jan 2027): they own, run or host it, supplied a part, or took part in the work. Name, other names, kind, country, city, site. Apart from the first file, which an import rewrites. | by hand, with the rows of `data/register/machine-parties.csv` that name them; `build/audit/parties_check.py` checks both |

The card of an organisation (`build/org_card.py`) and the two lists of the main page (`build/lists.py`) are computed from these files and
from the table of roles, `data/register/machine-parties.csv` (who made, owns, runs, hosts or supplied which machine; its definitions stand
beside it). An organisation without a profile prints what the other files and the Atlas hold.

## What a fact needs to enter `profiles.json`

1. **A page that says it.** The company's own pages and releases, filings (SEC, exchanges, company registers), public bodies and universities
   come first; then established press; then trade press. Encyclopaedias, people's profiles and company databases (Wikipedia, Crunchbase,
   PitchBook, CB Insights, Tracxn, Dealroom, LinkedIn) are never a source.
2. **The words of that page** (`q`): a fragment that holds the value itself, in the language of the page.
3. **Two readings.** One reader finds the page and notes the value. A second reader opens the same page with the question alone, without
   the first answer, and the two values are compared by a program. Where they differ, the page is read again and the difference settled;
   what stays unclear is left out. `chk` is the number of readings that agree.
4. **A date** (`asof`): the date of the page or of the statement. What changes (head, staff, money, machines sold) is the newest statement found.
5. **Plans stay plans.** "Will", "by 2029", "target" stand under `roadmap` only.

If two good sources disagree, the newer one is the value and the other stands beside it in `conflict`, with its own link. What was looked for
and not found is named in `gaps`, and the card says so.

## The form

```
{"_doc": {…}, "checked": "2027-01-02",
 "usd": {"asof", "src", "per_eur": {"USD": 1.0585, …}},            the rates by which the list orders sums in different currencies; the sums themselves are printed in the currency of the source
 "profiles": {"<slug>": {
   "kind":   public | private | subsidiary | division | company | state | university | laboratory | computing-centre
   "city":   {"en","ru","he"}, "cc": "FI"                           the head office; for a unit of a corporation, the unit's; an empty city: no source read names the head office, `hq` stands in `gaps`
   "about":  {"en","ru","he"}                                       two or three sentences, nothing the facts below do not carry
   "links":  {"site","news","investors","docs","roadmap"}
   "checked": "2027-01-02"                                          the day the pages were read
   "facts":  {"<key>": {"v", "asof", "src": [urls], "q": [words], "chk": 2, …}}
   "events": [{"date", "kind", "text": {"en","ru","he"}, "src": [urls], "q": [words], "chk": 2}]
   "gaps":   ["employees", …] }}}
```

`v` is a string where it is the same in every language (a name), `{"en","ru","he"}` where it is words, a list of either where there are several.

| key | what it says | further fields |
|---|---|---|
| `legal_name` | the registered name | |
| `kind` | `public`: its own shares trade; `subsidiary`: most of it belongs to another company, with a name of its own; `division`: a unit of a larger corporation; `company`: no source read says who owns it, and `kind` stands in `gaps` | |
| `parent` | the owner of a subsidiary or a unit | `since` |
| `listing` | list of `{exchange, ticker, since}`; for a unit, the corporation's | |
| `founded` | `YYYY`, `YYYY-MM` or `YYYY-MM-DD`; for a unit, when the quantum group began | |
| `founders` | list of names | |
| `origin` | the institute or company it came out of, or the merger that formed it | |
| `hq`, `sites` | the head office; other places as `{place, what}` | |
| `ceo` | the chief executive, or the head of a unit | `title`, `since` |
| `employees` | `n`, the number stated; `over`: the source says "more than" | `covers` |
| `funding_total` | `n`, `cur`, `over`; what the company has raised in total | `covers`: equity, loans, grants, as the source counts |
| `valuation` | the newest published valuation of a private company | `covers` |
| `revenue` | the last full year or the newest period reported | `period` |
| `systems` | quantum computers built, sold or delivered, as stated | |
| `products`, `access`, `fab`, `customers`, `partners`, `roadmap` | what it offers, how one can use its machines, where the processors are made, named customers, named partners, the plan with its years | |

Any fact and any event may carry a `note`: one line printed under the value, for what the value needs to be read rightly (who controls a listed
company, what a sum does not include).

Money is written in full units of the currency of the source (`320000000`, `USD`). An event of the kind `funding` may leave `text` out: the card
then writes the line from `round`, `n`, `cur`, `over` and `lead`. Kinds of events: founding, funding, grant, contract, listing, merger,
acquisition, product, delivery, facility, leadership, partnership, record, programme.

## Changing a fact

Read the new page, replace `v`, `asof`, `src`, `q` in all three languages, set `chk` to 1 and have a second reading raise it to 2; the card
prints "read once" until then. Run `python3 build/audit/profiles_check.py`, then the build.
