from envi.term.string_utils import Alignment, align_string

from enum import Enum


class FitPolicy(Enum):
    """
    Which end of a text too long for a label gets cut, marked with an ellipsis.
    """
    TRIM_TAIL = "TRIM_TAIL"
    TRIM_HEAD = "TRIM_HEAD"
    TRIM_BOTH = "TRIM_BOTH"


class Label:
    """
    A text in a fixed number of columns: padded, or cut with an ellipsis.
    """

    ELLIPSIS = "…"

    DEFAULT_ALIGNMENT = Alignment.LEFT
    DEFAULT_FIT_POLICY = FitPolicy.TRIM_TAIL

    _MIN_LENGTH = {
        FitPolicy.TRIM_TAIL: 1,
        FitPolicy.TRIM_HEAD: 1,
        FitPolicy.TRIM_BOTH: 2,
    }

    def __init__(self,
                 length: int,
                 text: str = "",
                 alignment: Alignment = DEFAULT_ALIGNMENT,
                 fit_policy: FitPolicy = DEFAULT_FIT_POLICY):
        self._length = length
        self._text = text
        self._alignment = alignment
        self._fit_policy = fit_policy

        if self._length < self._MIN_LENGTH[self._fit_policy]:
            raise ValueError(f"Cannot create {type(self).__name__}: length={self._length} is less than the minimum allowed")

    @property
    def length(self) -> int:
        return self._length

    @property
    def text(self) -> str:
        return self._text

    @property
    def alignment(self) -> Alignment:
        return self._alignment

    @property
    def fit_policy(self) -> FitPolicy:
        return self._fit_policy

    def update(self, text: str | None) -> None:
        if text is not None:
            self._text = text

    def render(self) -> str:
        return align_string(self._get_fit_text(), length=self._length, alignment=self._alignment)

    def _get_fit_text(self) -> str:
        if len(self._text) <= self._length:
            return self._text

        match self._fit_policy:
            case FitPolicy.TRIM_TAIL:
                fit_length = self._length - len(Label.ELLIPSIS)
                return self._text[:fit_length] + Label.ELLIPSIS
            case FitPolicy.TRIM_HEAD:
                fit_length = self._length - len(Label.ELLIPSIS)
                return Label.ELLIPSIS + self._text[len(self._text) - fit_length:]
            case FitPolicy.TRIM_BOTH:
                fit_length = self._length - 2 * len(Label.ELLIPSIS)
                fit_start = (len(self._text) - fit_length) // 2
                return Label.ELLIPSIS + self._text[fit_start:fit_start + fit_length] + Label.ELLIPSIS
            case _:  # pragma: no cover
                raise ValueError(f"Unknown fit policy {self._fit_policy}")
