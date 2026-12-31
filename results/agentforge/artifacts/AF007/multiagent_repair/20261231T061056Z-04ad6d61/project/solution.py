def find_missing_ranges(nums: list[int], lower: int, upper: int) -> list[list[int]]:
    if not nums or lower > upper:
        return [[lower, upper]]
    
    missing_ranges = []
    nums = sorted(set(nums))
    
    if nums[0] > lower:
        missing_ranges.append([lower, nums[0] - 1])
    
    for i in range(len(nums) - 1):
        if nums[i + 1] - nums[i] > 1:
            missing_ranges.append([nums[i] + 1, nums[i + 1] - 1])
    
    if nums[-1] < upper:
        missing_ranges.append([nums[-1] + 1, upper])
    
    return missing_ranges