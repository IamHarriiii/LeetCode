class Solution:
    def splitArray(self, nums: list[int], k: int) -> int:
        low = max(nums)
        high = sum(nums)

        def can_split(max_sum):
            subarray_count = 1
            current_sum = 0

            for num in nums:
                if current_sum + num > max_sum:
                    subarray_count += 1
                    current_sum = num
                else:
                    current_sum += num
            
            return subarray_count <= k

        while low < high:
            mid = low + (high - low) // 2

            if can_split(mid):
                high = mid 
            else:
                low = mid + 1
        
        return low
