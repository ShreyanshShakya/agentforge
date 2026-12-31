def find_missing_ranges(nums: list[int], lower: int, upper: int) -> list[list[int]]:
    if lower > upper:
        return []
    missing = []
    current = lower
    for value in sorted({number for number in nums if lower <= number <= upper}):
        if value > current:
            missing.append([current, value - 1])
        current = value + 1
    if current <= upper:
        missing.append([current, upper])
    return missing
