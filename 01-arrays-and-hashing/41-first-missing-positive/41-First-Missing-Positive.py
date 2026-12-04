class Solution:
    def firstMissingPositive(self, nums: list[int]) -> int:
        current_index = 0
        n = len(nums)

        while current_index < n:
            correct_index = nums[current_index] - 1

            if (1 <= nums[current_index] <= n) and (nums[current_index] != nums[correct_index]):
                nums[correct_index], nums[current_index] = nums[current_index], nums[correct_index]
            else:
                current_index += 1
        
        for i in range(n):
            if nums[i] != i + 1:
                return i + 1
        
        return n + 1