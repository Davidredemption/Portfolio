"""Sorting examples adapted from GSAUC3/Algorithm_visualizer (MIT License)."""

import random
import statistics
import timeit


ALGORITHMS = {
    'bubble': 'Bubble sort',
    'selection': 'Selection sort',
    'insertion': 'Insertion sort',
    'merge': 'Merge sort',
}


def _record(steps, values, active=(), sorted_positions=()):
    steps.append({
        'values': values.copy(),
        'active': list(active),
        'sorted': list(sorted_positions),
    })


def bubble_sort(values, steps=None):
    result = values.copy()
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for index in range(end):
            if steps is not None:
                _record(steps, result, (index, index + 1), range(end + 1, len(result)))
            if result[index] > result[index + 1]:
                result[index], result[index + 1] = result[index + 1], result[index]
                swapped = True
                if steps is not None:
                    _record(steps, result, (index, index + 1), range(end + 1, len(result)))
        if steps is not None:
            _record(steps, result, sorted_positions=range(end, len(result)))
        if not swapped:
            break
    return result


def selection_sort(values, steps=None):
    result = values.copy()
    for start in range(len(result)):
        smallest = start
        for index in range(start + 1, len(result)):
            if steps is not None:
                _record(steps, result, (smallest, index), range(start))
            if result[index] < result[smallest]:
                smallest = index
        if smallest != start:
            result[start], result[smallest] = result[smallest], result[start]
            if steps is not None:
                _record(steps, result, (start, smallest), range(start + 1))
        elif steps is not None:
            _record(steps, result, sorted_positions=range(start + 1))
    return result


def insertion_sort(values, steps=None):
    result = values.copy()
    for index in range(1, len(result)):
        current = result[index]
        position = index
        while position > 0:
            if steps is not None:
                _record(steps, result, (position - 1, position), range(index))
            if result[position - 1] <= current:
                break
            result[position] = result[position - 1]
            position -= 1
            if steps is not None:
                _record(steps, result, (position, position + 1), range(index))
        result[position] = current
        if steps is not None:
            _record(steps, result, (position,), range(index + 1))
    return result


def merge_sort(values, steps=None):
    result = values.copy()
    sorted_positions = set()

    def split_and_merge(start, end):
        if end - start < 2:
            if end > start:
                sorted_positions.add(start)
                if steps is not None:
                    _record(steps, result, sorted_positions=sorted_positions)
            return
        middle = (start + end) // 2
        split_and_merge(start, middle)
        split_and_merge(middle, end)
        left = result[start:middle]
        right = result[middle:end]
        left_index = 0
        right_index = 0
        write_index = start
        sorted_positions.difference_update(range(start, end))
        while left_index < len(left) and right_index < len(right):
            if steps is not None:
                _record(steps, result, (start + left_index, middle + right_index), sorted_positions=sorted_positions)
            if left[left_index] <= right[right_index]:
                result[write_index] = left[left_index]
                left_index += 1
            else:
                result[write_index] = right[right_index]
                right_index += 1
            if steps is not None:
                sorted_positions.add(write_index)
                _record(steps, result, (write_index,), sorted_positions=sorted_positions)
            else:
                sorted_positions.add(write_index)
            write_index += 1
        while left_index < len(left):
            result[write_index] = left[left_index]
            left_index += 1
            sorted_positions.add(write_index)
            if steps is not None:
                _record(steps, result, (write_index,), sorted_positions=sorted_positions)
            write_index += 1
        while right_index < len(right):
            result[write_index] = right[right_index]
            right_index += 1
            sorted_positions.add(write_index)
            if steps is not None:
                _record(steps, result, (write_index,), sorted_positions=sorted_positions)
            write_index += 1

    split_and_merge(0, len(result))
    return result


SORT_FUNCTIONS = {
    'bubble': bubble_sort,
    'selection': selection_sort,
    'insertion': insertion_sort,
    'merge': merge_sort,
}


def generate_random_numbers(amount):
    if not 1 <= amount <= 100:
        raise ValueError("Choose a quantity between 1 and 100.")
    return [random.randint(1, 100) for _ in range(amount)]


def compare_sort_times(values):
    results = []
    for key, name in ALGORITHMS.items():
        runs = timeit.repeat(
            lambda sort=SORT_FUNCTIONS[key]: sort(values),
            repeat=3,
            number=100,
        )
        average_ms = statistics.median(runs) * 1000 / 100
        results.append({'name': name, 'milliseconds': average_ms})
    return results


def sort_with_steps(values, algorithm):
    if algorithm not in SORT_FUNCTIONS:
        raise ValueError("Choose bubble, selection, insertion, or merge sort.")
    steps = []
    _record(steps, values)
    sorted_values = SORT_FUNCTIONS[algorithm](values, steps)
    _record(steps, sorted_values, sorted_positions=range(len(sorted_values)))
    return sorted_values, steps
