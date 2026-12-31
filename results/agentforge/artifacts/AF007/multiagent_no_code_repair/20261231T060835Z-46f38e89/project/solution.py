def find_missing_ranges(nums: list[int], lower: int, upper: int) -> list[list[int]]:
    def find_range(start: int, end: int) -> list[list[int]]:
        if start == end:
            return []
        return [[start, end]]

    if lower > upper:
        return []

    nums.sort()
    missing_ranges = []
    current_start = lower

    for i, num in enumerate(nums):
        if num == current_start:
            current_start += 1
        else:
            missing_ranges.extend(find_range(current_start, num - 1))
            current_start = num + 1

    if current_start <= upper:
        missing_ranges.extend(find_range(current_start, upper + 1))

    return missing_ranges