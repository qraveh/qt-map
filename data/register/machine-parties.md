# machine-parties.csv — the organisations of a machine and the role of each (3 Jan 2027)

One row is one statement: this organisation stands in this role at this machine, or at this unit of it, and this page says so. A machine
has as many rows as its sources name organisations. `build/parties.py` reads the file; the machine's page prints the roles first, an
organisation's card lists its machines by role, and the lists of the main page filter by maker, owner and operator.

## The roles

| `role` | who it is | belongs to |
|---|---|---|
| `maker` | designed and built the machine as a whole; for a row of the register that is a processor, the processor. Several where a source says that they developed it together. For a machine that only a paper describes, the laboratory that made the device by the paper's statement of contributions, else the one under which the register files it | the machine |
| `partner` | took part in the development, and no part of the machine is named as its delivery: the release says so, or the authors of the paper that describes the machine carry its name. Of the institutions of a paper, those stand here that the register's entry names or that have a card in the Atlas for another reason; the paper names the rest | the machine |
| `supplier` | delivered a named part of the machine (`part`) | the machine |
| `owner` | bought it, ordered it, or keeps what it built | a unit |
| `operator` | runs it, or gives its users access to a unit that stands on its premises; two organisations may share this (a maker that services the machine and a centre that admits the users) | a unit |
| `site` | the unit stands on its premises, and it is neither the owner nor the operator | a unit |

Who pays is not a role: a programme that funds a machine and does not own it is left to the texts about the machine.

## The columns

| column | meaning |
|---|---|
| `machine_id` | the key of machines.csv |
| `unit` | one installed, ordered or planned copy of the machine: its own name where it has one (Euro-Q-Exa, Ruby, Reimei), else the name of the customer or of the place; empty for the machine itself, and for its units where the sources know only one; `*` = the units that the maker keeps and runs itself beside those of its customers |
| `role` | one of the six above |
| `org` | the organisation: a slug of `data/orgs/organisations.json` (the makers) or of `data/orgs/parties.json` (those that make no machine of the register) |
| `as` | the name under which it stands there, where that is not its name in the Atlas: a centre or a brand of it (JUNIQ of Forschungszentrum Jülich, TGCC of CEA), or the company it took over (Oxford Ionics, now IonQ) |
| `part` | for a supplier: what it delivered, from the list `PARTS` of `build/parties.py`; several divided by `; ` |
| `city`, `cc` | where the unit stands or is to stand: the city as the source names it, the country by ISO 3166. One row of a unit carries them |
| `state` | `in operation`, `installed` (stands there; no source says that it works for users), `delivered` (handed over, not yet reported as installed), `under construction`, `ordered`, `planned`, `retired`. One row of a unit carries it |
| `since` | the day, month or year of that state: of the opening, the delivery, the contract; where the source gives only the day of its report, that day |
| `url`, `quote` | the page that names the organisation in this role, and its words, in the language of the page |
| `chk` | 1 — read once; 2 — confirmed by a second, independent reading |

## What follows from no row

- **No `maker`**: the maker is the organisation under which the register files the machine (`org` in machines.csv). Rows of makers are
  written where that is another organisation (a centre that runs a machine which a company made) or where several made it together.
- **No `owner`, `operator` or `site` at all**, and the register's access entry says that only the builders use the machine, that they open
  it through a cloud, by application or to partners, or that such access has ended, and its status is deployed, demonstrated or
  retired: the maker keeps and runs it itself. The page prints that reason. Not so where the register files the machine under an
  organisation that is neither its maker nor a partner of it (a centre that runs it).
- **No unit at all and the machine is announced or planned**: nobody owns it yet, and the page says so.
- **Otherwise** a role without a row is printed as not named in the sources read. Nothing is inferred: «installed at a centre» is a site, and
  becomes an owner or an operator only when a page says who bought it or runs it.

A row of the maker's own units (`unit` = `*`) needs no page: it repeats the access entry of the register.
