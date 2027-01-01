# holiday-gazette

Holidays for Indian states and union territories in 2027, with a link to an official source for every date.

- **26 of 36** regions so far. The rest, and every other known hole, are in [GAPS.md](GAPS.md).
- Plain CSV files, one per region and year: `data/IN-TN/2027.csv`.
- The same rows as one JSON array: `holidays.json`.

> **Check important dates yourself.** The first data was typed from the official documents with AI help. It was checked by program against the printed weekdays, but no person has compared every row yet. Moon-sighted festivals can move by a day or two, sometimes at short notice.

## Use it

```sh
npm install holiday-gazette
```

```js
const holidays = require('holiday-gazette');
const tamilNadu = holidays.filter(h => h.region === 'IN-TN' && h.type === 'public');
```

Or download any CSV file directly from the [`data`](data) folder.

## Columns

| Column | Meaning |
|---|---|
| `date` | `YYYY-MM-DD` |
| `name_local` | Name in the local language, as printed in the source. Often empty. |
| `name_en` | English name, as printed in the source. If the source has no English, a common English name. |
| `region` | Code from [regions.csv](regions.csv) |
| `type` | See below |
| `status` | `confirmed`, or `tentative` if the date may still move or needs checking |
| `source_url` | The official document for this date |
| `checked_on` | When the row was last compared with its source |

| Type | Meaning |
|---|---|
| `public` | Declared for the region under section 25 of the Negotiable Instruments Act, which covers banks |
| `government` | On a government office list, but not known to be under that Act |
| `bank` | Banks only |
| `optional` | Only certain employees may take it |

Not included: ordinary weekends, half days, district holidays, most optional lists, and school holidays.

## Add or fix data

One region and one year per pull request.

1. Find the official document: a gazette, a government order, or a government website. News and calendar sites are not enough.
2. Edit `data/<region>/<year>.csv`. Never guess a date or copy it from another state: states often differ.
3. Run `python check.py --write`. It needs Python 3.11 or later and nothing else.
4. Compare the printed weekdays with the ones in the document.
5. Open a pull request with a link to the document.

Rules:

- Two holidays on one date are two rows.
- Include a holiday on a Sunday if the document prints it.
- Moon-sighted festivals are `tentative` until a later order fixes the date, or the day passes with no change found.
- If an order moves a date, edit the row and use the new order as `source_url`. If it cancels a holiday, delete the row and link the order in the pull request.
- If there is no date yet, or it covers only some districts, add it to `GAPS.md` instead.

## Licence

The data and code are [CC0](LICENSE): use them for anything. The linked documents belong to their governments.
