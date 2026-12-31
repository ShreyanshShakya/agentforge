def find_missing_ranges(nums: list[int], lower: int, upper: int) -> list[list[int]]:
    if lower > upper:
        return []
    
    nums = sorted(set(nums))
    missing_ranges = []
    start = lower
    
    for num in nums:
        if num > upper:
            break
        if num > start:
            missing_ranges.append([start, num - 1])
        start = num + 1
    
    if start <= upper:
        missing_ranges.append([start, upper])
    
    return missing_ranges
