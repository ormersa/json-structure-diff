# json-structure-diff

Walk two JSON documents and print every structural difference with a path.
Objects, arrays, scalars and type changes are all reported; nothing is patched.

## Quick start

python jsondiff.py before.json after.json

## Flags

| flag | default | behaviour |
| --- | --- | --- |
| `left` | required | baseline document |
| `right` | required | document compared against the baseline |
| `--ignore-keys` | empty | comma separated keys skipped at every depth |
| `--format` | `text` | `text` for lines, `json` for machine output |
| `--quiet` | off | drop the output, keep the exit code |

Exit codes are part of the contract: `0` means the documents match, `1` means
at least one difference was printed, `2` means a file could not be read or
parsed.

## Sample

`before.json`

{"user": {"name": "ada", "tags": ["cli"]}, "ts": 1700000000}

`after.json`

{"user": {"name": "ada", "tags": ["cli", "json"]}, "ts": 1700000100}

`python jsondiff.py before.json after.json --ignore-keys ts`

+ $.user.tags[1]: "json"

## Path syntax

The root is `$`. Identifier keys are joined with a dot (`$.user.name`), other
keys use brackets (`$['a b']`), and list positions are indexed (`$.tags[0]`).

## How it works

`diffcore.compare` walks both values in parallel and returns `Diff` records
tagged `added`, `removed`, `changed` or `retyped`. `jsondiff.run` loads the
files, applies the ignore set, renders the records and picks the exit code.

## Tests

python -m unittest discover -s tests -t .

## License

MIT, see LICENSE.
