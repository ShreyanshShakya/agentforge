### Technical Specification

#### Function: `find_missing_ranges`
- **Description**: Takes a list of integers `nums`, and two integers `lower` and `upper`. Returns a list of lists, where each inner list represents an inclusive range of integers that are absent from `nums` within the range `[lower, upper]`.
- **Parameters**:
  - `nums: list[int]` - A list of integers.
  - `lower: int` - The lower bound of the range.
  - `upper: int` - The upper bound of the range.
- **Returns**: A list of lists, where each inner list represents a missing range.
- **Edge Cases**:
  - If `lower > upper`, return an empty list.
  - If `nums` is empty, return a list containing a single range from `lower` to `upper`.
- **Output Types**:
  - Each inner list should be of type `list[int]` with two integers representing the start and end of the range.

#### Function Signature:
```python
def find_missing_ranges(nums: list[int], lower: int, upper: int) -> list[list[int]]:
```

#### Implementation:
```python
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
```

#### Deliverables:
- **Microservice Implementation**: The `find_missing_ranges` function implemented in Python, ensuring the function works as expected.
- **External Services Setup**: Configuration files for API Gateway, Database, and Load Balancer, and service interaction diagrams.
- **Testing**: Test results, including unit tests, integration tests, and end-to-end tests.
- **Deployment**: Production deployment artifacts, including logs and configuration files.
- **Security Measures**: Documentation of security measures implemented, including