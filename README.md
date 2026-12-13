# amath Python

Python runtime for the AsciiMath grammar: the `amath-rs` engine bound to
CPython through a PyO3 extension module. Python 3.10+.

```python
import amath
result = amath.parse_raw("x+1")
print(result.bindings)
```

Platform wheels carry the compiled extension (`amath._amath_native`); one
wheel per platform serves every Python >= 3.10 through the abi3 stable API.
No native discovery, environment override or external library is involved.
Source builds require Git and a Rust toolchain: `maturin develop` builds and
installs the extension in the active environment.

`parse_raw(source, decimal=".")` parses caller text and returns a
`RawParseResult` with source, engine text, the legacy raw tree and the
declared binding output. AsciiMath has no stage preprocessing, so the
grammar input is the caller input. Slice leaves retain
`{offset,length,line,column,value}` wires; offsets are UTF-8 bytes and
lengths count Unicode characters in grammar input.
`parse_grammar(text, decimal=".")` consumes already-normalized grammar input;
`parse_legacy_raw(source, decimal=".")` names the legacy stage policy
explicitly (it matches Ruby `Amath.parse`). Decimal markers `.`, `,` and `٫`
select the shared grammar entry. `ParseError` carries `.error`, the engine's
refusal envelope: `.byte_offset`/`.char_offset` locate the failure in caller
input and `.grammar_byte_offset`/`.grammar_char_offset` locate it in
`.grammar_input` (equal here). The engine reports the Ruby producer's
position, which is not the legacy Plurimath testsuite `error.index` — that
counts characters in Plurimath's own preprocessed text (`{:` `:}` `(:` `:)`
become U+2112 U+211B U+1455 U+1450): `{:a/` fails at byte 3 here and at
character 2 there. Invalid arguments raise `TypeError`/`ValueError`; a
source checkout without a maturin build raises `ModelRuntimeUnavailable`.

This is the raw syntax boundary. There is no `parse` alias claiming Ruby's
typed model contract, model construction, serializer, or writer parity.
`artifact_info()` records exact upstream source and engine pins.

The engine's JSON wire retains list order, slice metadata and object member
order of the raw tree; Ruby Hash insertion order cannot be recovered from
any JSON wire.

## Canonical model JSON

`amath.parse_model_json(source, decimal=".")` returns a Python dict
containing the JSON emitted by the pinned engine's generated LutaML codecs —
the same portable model the Ruby gem serves. The dialect P (`pma`) model is
explicit only: `parse_model_json(source, dialect="pma")`; it is never
selected implicitly and a refusal raises `ModelParseError` with the refusal
category preserved in `.error`.

`ModelParseError.error` preserves the native error payload. This is portable
model JSON, not generated Python classes. The upstream serializer's
empty/nil omission policy is retained; lossless or idempotent model
serialization is not claimed.

## Verification

`ci.yml` builds the extension in place on Linux, macOS and Windows (Python
3.10 and 3.12) and runs the suite; `wheels.yml` builds one release wheel per
platform from the engine revision pinned in `native/Cargo.toml`, smokes the
installed wheel on the platform that built it (inside the musllinux container
for the musl tier), and uploads it as an artifact. Publishing to PyPI is the
separate, owner-gated `publish.yml` (trusted publishing).

```sh
python -m pip install maturin pytest
python -m maturin develop
python -m pytest tests -q
```

The pinned fixtures (`tests/raw-cases.json`, `tests/legacy-cases.json`,
`tests/model-cases.json`, `tests/fixtures/full-raw.json`) are upstream
producer output; their origins are recorded in
`tests/fixtures-provenance.json`.
