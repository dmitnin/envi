import operator
from collections.abc import Callable, Iterable, Iterator, Sequence
from typing import Any, Protocol, overload


class _SupportsLessOrEqual(Protocol):
    def __le__(self, other: Any, /) -> bool: ...


def all_of[T](items: Iterable[T], pred: Callable[[T], bool]) -> bool:
    return all(pred(item) for item in items)


def any_of[T](items: Iterable[T], pred: Callable[[T], bool]) -> bool:
    return any(pred(item) for item in items)


def none_of[T](items: Iterable[T], pred: Callable[[T], bool]) -> bool:
    return not any_of(items, pred)


def find_first_index[T](items: Sequence[T], pred: Callable[[T], bool]) -> int | None:
    for index, item in enumerate(items):
        if pred(item):
            return index
    return None


def find_first[T](items: Iterable[T], pred: Callable[[T], bool]) -> T | None:
    return next((item for item in items if pred(item)), None)


def filter_not_none[T](items: Iterable[T | None]) -> list[T]:
    return [item for item in items if item is not None]


@overload
def is_ordered[T: _SupportsLessOrEqual](items: Sequence[T]) -> bool: ...
@overload
def is_ordered[T](items: Sequence[T], comp: Callable[[T, T], bool]) -> bool: ...

def is_ordered(items: Sequence[Any], comp: Callable[[Any, Any], bool] = operator.le) -> bool:
    """True if comp holds for every pair of neighbors: by default, sorted ascending."""
    return all(comp(items[i], items[i + 1]) for i in range(len(items) - 1))


def is_unique[T, K](items: Iterable[T], key: Callable[[T], K] = lambda x: x) -> bool:
    seen: set[K] = set()
    for item in items:
        mapped = key(item)
        if mapped in seen:
            return False
        seen.add(mapped)
    return True


class _End:
    """Marks an iterator that has no more items: unlike None, it can't be an item."""


_END = _End()


def merged_iterators[U, V](left_iter: Iterator[U], right_iter: Iterator[V],
                           compare: Callable[[U, V], int]) -> Iterator[tuple[U | None, V | None]]:
    """
    Walk two iterators sorted by the same key together, like a merge join.
    compare(left, right) is negative, zero or positive as left's key is less
    than, equal to or greater than right's. Yield (left, right) for equal keys,
    and (left, None) or (None, right) for a key on one side only.
    """
    left: U | _End = next(left_iter, _END)
    right: V | _End = next(right_iter, _END)

    while True:
        if isinstance(left, _End):
            if isinstance(right, _End):
                return
            cmp = 1
        elif isinstance(right, _End):
            cmp = -1
        else:
            cmp = compare(left, right)

        if cmp < 0:
            assert not isinstance(left, _End)
            yield (left, None)
            left = next(left_iter, _END)
        elif cmp > 0:
            assert not isinstance(right, _End)
            yield (None, right)
            right = next(right_iter, _END)
        else:
            assert not isinstance(left, _End) and not isinstance(right, _End)
            yield (left, right)
            left = next(left_iter, _END)
            right = next(right_iter, _END)
