"""Shared-PARG raw syntax boundary over the amath-rs engine; typed language models are not provided."""
from __future__ import annotations
from dataclasses import dataclass
from importlib.resources import files
import json

try:  # the wheel's PyO3 extension over the amath-rs engine
    from . import _amath_native
except ImportError:  # pragma: no cover - a source checkout without a maturin build
    _amath_native = None

from .errors import ParseError, ModelParseError, ModelRuntimeUnavailable

__version__ = "0.1.0"
DECIMAL_ENTRIES = {".": "dot", ",": "comma", "٫": "arabic"}
# The model dialects, explicit: the legacy stage policy is the default and
# the dialect P (`pma`) model is never selected implicitly.
DIALECTS = ("legacy", "pma")


def _engine():
    if _amath_native is None:
        raise ModelRuntimeUnavailable(
            "the native extension is missing; install a platform wheel or build with maturin"
        )
    return _amath_native


@dataclass(frozen=True)
class RawParseResult:
    """The engine's raw-tree boundary, not a typed model.

    ``shape`` is the legacy raw tree (Hash/Array of slice wires with UTF-8
    offsets in ``text``, the tree the legacy stage producer returned);
    ``bindings`` preserves the names and shape of the authoritative
    artifact's declared binding output.
    """
    source: str
    text: str | None
    decimal: str
    entry: str
    shape: object
    bindings: dict
    label: str | None = None
    labeled: bool = False

    @property
    def tree(self):
        """Legacy raw tree values; native JSON object member order is retained."""
        return self.shape


def artifact_info() -> dict:
    """Return packaged source pins without requiring the native engine."""
    return json.loads(files(__package__).joinpath("artifacts/source-pins.json").read_text(encoding="utf-8"))


def _validate(source, decimal):
    if not isinstance(source, str):
        raise TypeError("input must be a str")
    source.encode("utf-8")
    if "\x00" in source:
        raise ValueError("input must not contain NUL")
    if decimal not in DECIMAL_ENTRIES:
        raise ValueError("unsupported decimal marker; expected '.', ',' or '٫'")
    return DECIMAL_ENTRIES[decimal]


def _envelope(source, decimal):
    reply = json.loads(_engine().parse_legacy_json(source, decimal))
    if reply.get("ok") is False and isinstance(reply.get("error"), dict):
        raise ParseError(reply["error"], source, reply.get("text") or source)
    return reply


def _raw(source, decimal):
    entry = _validate(source, decimal)
    reply = _envelope(source, decimal)
    return RawParseResult(source, reply["text"], decimal, entry,
                          reply["legacy_tree"], reply["bound"])


def parse_grammar(text: str, *, decimal: str = ".") -> RawParseResult:
    """Parse already-normalized grammar input. AsciiMath has no stage
    preprocessing, so the grammar input is the caller input."""
    return _raw(text, decimal)


def parse_raw(source: str, *, decimal: str = ".") -> RawParseResult:
    """Parse caller input at the raw syntax boundary (no preprocessing)."""
    return _raw(source, decimal)


def parse_legacy_raw(source: str, *, decimal: str = ".") -> RawParseResult:
    """The legacy stage policy (the producer's diagnostic boundary)."""
    return _raw(source, decimal)


def parse_model_json(source: str, *, decimal: str = ".", dialect: str = "legacy") -> dict:
    """Return the typed model as a Python dict through the engine's portable
    codec. The legacy refusal surfaces as ParseError, a dialect P (`pma`)
    refusal as ModelParseError."""
    _validate(source, decimal)
    if dialect not in DIALECTS:
        raise ValueError(f"unsupported dialect {dialect!r}; expected one of {', '.join(DIALECTS)}")
    engine = _engine()
    if dialect == "pma":
        reply = json.loads(engine.parse_pma_json(source, decimal))
        if reply.get("ok") is False and isinstance(reply.get("error"), dict):
            raise ModelParseError(reply["error"])
    else:
        reply = json.loads(engine.parse_model_json(source, decimal))
        if reply.get("ok") is False and isinstance(reply.get("error"), dict):
            error = reply["error"]
            if error.get("category") == "model_error":
                raise ModelParseError(error)
            raise ParseError(error, source, reply.get("text") or source)
    if reply.get("ok") is not True or not isinstance(reply.get("model"), dict):
        raise ModelRuntimeUnavailable("invalid canonical amath model payload")
    return reply["model"]


__all__ = ["parse_legacy_raw", "parse_model_json", "ModelParseError", "ModelRuntimeUnavailable",
           "parse_raw", "parse_grammar", "artifact_info", "RawParseResult", "ParseError",
           "DECIMAL_ENTRIES", "DIALECTS"]
