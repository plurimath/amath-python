"""Rejections raised on purpose, and the unavailable-extension guard."""


def char_at(text, byte_offset):
    """The character offset of a UTF-8 byte offset in +text+ (None stays None)."""
    if byte_offset is None:
        return None
    return len(text.encode("utf-8")[:byte_offset].decode("utf-8", errors="replace"))


class ParseError(Exception):
    """The engine refused the input.

    ``error`` is the engine's refusal envelope. AsciiMath has no stage
    preprocessing, so the ``byte_offset`` addresses the caller input and the
    grammar offsets are equal to it. Neither is the legacy Plurimath
    testsuite ``error.index``, which counts characters in Plurimath's own
    preprocessed text (it rewrites ``{:`` ``:}`` ``(:`` ``:)`` to U+2112
    U+211B U+1455 U+1450): ``{:a/`` fails at byte 3 here and at character 2
    there, both at the same ``/``.
    """

    def __init__(self, error, source, text):
        self.error = error
        self.input = source
        self.grammar_input = text
        self.byte_offset = error.get("byte_offset")
        self.char_offset = char_at(source, self.byte_offset)
        self.grammar_byte_offset = error.get("grammar_byte_offset", self.byte_offset)
        self.grammar_char_offset = char_at(text, self.grammar_byte_offset)
        where = (f"at character {self.char_offset} (byte {self.byte_offset})"
                 if self.char_offset is not None else "at an unmapped position")
        self.args = (f"input rejected {where}: {error.get('message', '')}",)


class ModelParseError(ValueError):
    """The engine rejected the model parse; ``error`` retains its payload."""

    def __init__(self, error):
        self.error = error
        super().__init__(str(error.get("message", "canonical model parse rejected")))


class ModelRuntimeUnavailable(RuntimeError):
    """The native extension could not be loaded (a source checkout without a
    maturin build); platform wheels always carry it."""
