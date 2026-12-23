from collections.abc import Callable, Iterable, Iterator, Sequence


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


def is_ordered[T](items: Sequence[T], comp: Callable[[T, T], bool] = lambda a, b: a <= b) -> bool:
    """True if comp holds for every pair of neighbors, e.g. sorted ascending by default."""
    return all(comp(items[i], items[i + 1]) for i in range(len(items) - 1))


def is_unique[T, K](items: Iterable[T], key: Callable[[T], K] = lambda x: x) -> bool:
    seen: set[K] = set()
    for item in items:
        mapped = key(item)
        if mapped in seen:
            return False
        seen.add(mapped)
    return True


_END = object()


def merged_iterators[U, V](left_iter: Iterator[U], right_iter: Iterator[V],
                           compare: Callable[[U, V], int]) -> Iterator[tuple[U | None, V | None]]:
    """
    Walk two iterators sorted by the same key together, like a merge join.
    compare(left, right) is negative, zero or positive as left's key is less
    than, equal to or greater than right's. Yield (left, right) for equal keys,
    and (left, None) or (None, right) for a key on one side only.
    """
    left = next(left_iter, _END)
    right = next(right_iter, _END)

    while left is not _END or right is not _END:
        if right is _END:
            cmp = -1
        elif left is _END:
            cmp = 1
        else:
            cmp = compare(left, right)

        if cmp < 0:
            yield (left, None)
            left = next(left_iter, _END)
        elif cmp > 0:
            yield (None, right)
            right = next(right_iter, _END)
        else:
            yield (left, right)
            left = next(left_iter, _END)
            right = next(right_iter, _END)
