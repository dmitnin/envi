import envi.utils.list

import unittest


class TestUtilsList(unittest.TestCase):

    def test_all_of(self):
        self.assertEqual(envi.utils.list.all_of([], lambda x: True), True)
        self.assertEqual(envi.utils.list.all_of([], lambda x: False), True)
        self.assertEqual(envi.utils.list.all_of(list[int](), lambda x: x % 2 == 0), True)

        self.assertEqual(envi.utils.list.all_of([42], lambda x: True), True)
        self.assertEqual(envi.utils.list.all_of([42], lambda x: False), False)
        self.assertEqual(envi.utils.list.all_of([42], lambda x: x % 2 == 0), True)

        self.assertEqual(envi.utils.list.all_of([137], lambda x: True), True)
        self.assertEqual(envi.utils.list.all_of([137], lambda x: False), False)
        self.assertEqual(envi.utils.list.all_of([137], lambda x: x % 2 == 0), False)

        self.assertEqual(envi.utils.list.all_of([42, 137], lambda x: True), True)
        self.assertEqual(envi.utils.list.all_of([42, 137], lambda x: False), False)
        self.assertEqual(envi.utils.list.all_of([42, 137], lambda x: x % 2 == 0), False)
        self.assertEqual(envi.utils.list.all_of([42, 137], lambda x: x > 0), True)

    def test_any_of(self):
        self.assertEqual(envi.utils.list.any_of([], lambda x: True), False)
        self.assertEqual(envi.utils.list.any_of([], lambda x: False), False)
        self.assertEqual(envi.utils.list.any_of(list[int](), lambda x: x % 2 == 0), False)

        self.assertEqual(envi.utils.list.any_of([42], lambda x: True), True)
        self.assertEqual(envi.utils.list.any_of([42], lambda x: False), False)
        self.assertEqual(envi.utils.list.any_of([42], lambda x: x % 2 == 0), True)

        self.assertEqual(envi.utils.list.any_of([137], lambda x: True), True)
        self.assertEqual(envi.utils.list.any_of([137], lambda x: False), False)
        self.assertEqual(envi.utils.list.any_of([137], lambda x: x % 2 == 0), False)

        self.assertEqual(envi.utils.list.any_of([42, 137], lambda x: True), True)
        self.assertEqual(envi.utils.list.any_of([42, 137], lambda x: False), False)
        self.assertEqual(envi.utils.list.any_of([42, 137], lambda x: x % 2 == 0), True)
        self.assertEqual(envi.utils.list.any_of([42, 137], lambda x: x > 0), True)

    def test_none_of(self):
        self.assertEqual(envi.utils.list.none_of([], lambda x: True), True)
        self.assertEqual(envi.utils.list.none_of([], lambda x: False), True)
        self.assertEqual(envi.utils.list.none_of(list[int](), lambda x: x % 2 == 0), True)

        self.assertEqual(envi.utils.list.none_of([42], lambda x: True), False)
        self.assertEqual(envi.utils.list.none_of([42], lambda x: False), True)
        self.assertEqual(envi.utils.list.none_of([42], lambda x: x % 2 == 0), False)

        self.assertEqual(envi.utils.list.none_of([137], lambda x: True), False)
        self.assertEqual(envi.utils.list.none_of([137], lambda x: False), True)
        self.assertEqual(envi.utils.list.none_of([137], lambda x: x % 2 == 0), True)

        self.assertEqual(envi.utils.list.none_of([42, 137], lambda x: True), False)
        self.assertEqual(envi.utils.list.none_of([42, 137], lambda x: False), True)
        self.assertEqual(envi.utils.list.none_of([42, 137], lambda x: x % 2 == 0), False)
        self.assertEqual(envi.utils.list.none_of([42, 137], lambda x: x > 0), False)

    def test_find_first_index(self):
        self.assertEqual(envi.utils.list.find_first_index([], lambda x: True), None)
        self.assertEqual(envi.utils.list.find_first_index([], lambda x: False), None)
        self.assertEqual(envi.utils.list.find_first_index(list[int](), lambda x: x % 2 == 0), None)

        self.assertEqual(envi.utils.list.find_first_index([42], lambda x: True), 0)
        self.assertEqual(envi.utils.list.find_first_index([42], lambda x: False), None)
        self.assertEqual(envi.utils.list.find_first_index([42], lambda x: x % 2 == 0), 0)

        self.assertEqual(envi.utils.list.find_first_index([137], lambda x: True), 0)
        self.assertEqual(envi.utils.list.find_first_index([137], lambda x: False), None)
        self.assertEqual(envi.utils.list.find_first_index([137], lambda x: x % 2 == 0), None)

        self.assertEqual(envi.utils.list.find_first_index([42, 137], lambda x: True), 0)
        self.assertEqual(envi.utils.list.find_first_index([42, 137], lambda x: False), None)
        self.assertEqual(envi.utils.list.find_first_index([42, 137], lambda x: x % 2 == 0), 0)
        self.assertEqual(envi.utils.list.find_first_index([42, 137], lambda x: x % 2 != 0), 1)

    def test_find_first(self):
        self.assertEqual(envi.utils.list.find_first([], lambda x: True), None)
        self.assertEqual(envi.utils.list.find_first([], lambda x: False), None)
        self.assertEqual(envi.utils.list.find_first(list[int](), lambda x: x % 2 == 0), None)

        self.assertEqual(envi.utils.list.find_first([42], lambda x: True), 42)
        self.assertEqual(envi.utils.list.find_first([42], lambda x: False), None)
        self.assertEqual(envi.utils.list.find_first([42], lambda x: x % 2 == 0), 42)

        self.assertEqual(envi.utils.list.find_first([137], lambda x: True), 137)
        self.assertEqual(envi.utils.list.find_first([137], lambda x: False), None)
        self.assertEqual(envi.utils.list.find_first([137], lambda x: x % 2 == 0), None)

        self.assertEqual(envi.utils.list.find_first([42, 137], lambda x: True), 42)
        self.assertEqual(envi.utils.list.find_first([42, 137], lambda x: False), None)
        self.assertEqual(envi.utils.list.find_first([42, 137], lambda x: x % 2 == 0), 42)
        self.assertEqual(envi.utils.list.find_first([42, 137], lambda x: x % 2 != 0), 137)

    def test_filter_not_none(self):
        self.assertEqual(envi.utils.list.filter_not_none([]), [])
        self.assertEqual(envi.utils.list.filter_not_none([1]), [1])
        self.assertEqual(envi.utils.list.filter_not_none([1, 2, 3]), [1, 2, 3])
        self.assertEqual(envi.utils.list.filter_not_none([None]), [])
        self.assertEqual(envi.utils.list.filter_not_none([None, None, None]), [])
        self.assertEqual(envi.utils.list.filter_not_none([None, 1]), [1])
        self.assertEqual(envi.utils.list.filter_not_none([1, None]), [1])
        self.assertEqual(envi.utils.list.filter_not_none([None, 1, None]), [1])
        self.assertEqual(envi.utils.list.filter_not_none([1, None, None, 2, 3, None]), [1, 2, 3])

    def test_is_ordered(self):
        self.assertEqual(envi.utils.list.is_ordered([]), True)
        self.assertEqual(envi.utils.list.is_ordered([1]), True)
        self.assertEqual(envi.utils.list.is_ordered([1, 2, 3]), True)
        self.assertEqual(envi.utils.list.is_ordered([1, 2, 2, 3]), True)
        self.assertEqual(envi.utils.list.is_ordered([1, 2, 1, 3]), False)
        self.assertEqual(envi.utils.list.is_ordered([5, 2, 2, 3]), False)
        self.assertEqual(envi.utils.list.is_ordered([1, 2, 2, 1]), False)

        def less(a: int, b: int) -> bool:
            return a < b

        self.assertEqual(envi.utils.list.is_ordered([], less), True)
        self.assertEqual(envi.utils.list.is_ordered([1], less), True)
        self.assertEqual(envi.utils.list.is_ordered([1, 2, 3], less), True)
        self.assertEqual(envi.utils.list.is_ordered([1, 2, 2, 3], less), False)
        self.assertEqual(envi.utils.list.is_ordered([1, 2, 1, 3], less), False)
        self.assertEqual(envi.utils.list.is_ordered([5, 2, 2, 3], less), False)
        self.assertEqual(envi.utils.list.is_ordered([1, 2, 2, 1], less), False)

    def test_is_unique(self):
        self.assertEqual(envi.utils.list.is_unique([]), True)
        self.assertEqual(envi.utils.list.is_unique([1]), True)
        self.assertEqual(envi.utils.list.is_unique([1, 2]), True)
        self.assertEqual(envi.utils.list.is_unique([1, 2, 3]), True)
        self.assertEqual(envi.utils.list.is_unique([1, 1]), False)
        self.assertEqual(envi.utils.list.is_unique([1, 2, 3, 1]), False)
        self.assertEqual(envi.utils.list.is_unique([1, 2], key=lambda x: x % 2), True)
        self.assertEqual(envi.utils.list.is_unique([1, 2, 3], key=lambda x: x % 2), False)


    def test_merged_iterators(self):
        def merged(left: list[int], right: list[int]) -> list[tuple[int | None, int | None]]:
            return list(envi.utils.list.merged_iterators(iter(left), iter(right), compare=lambda a, b: (a > b) - (a < b)))

        self.assertEqual(merged([], []), [])
        self.assertEqual(merged([1, 3, 4], [2, 3]), [(1, None), (None, 2), (3, 3), (4, None)])
        self.assertEqual(merged([1], []), [(1, None)])
        self.assertEqual(merged([], [1]), [(None, 1)])

    def test_merged_iterators_with_none_items(self):
        # None is an item here, not the end: the old implementation stopped at it.
        items = list(envi.utils.list.merged_iterators(iter([None, None]), iter([]), compare=lambda a, b: 0))
        self.assertEqual(items, [(None, None), (None, None)])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
