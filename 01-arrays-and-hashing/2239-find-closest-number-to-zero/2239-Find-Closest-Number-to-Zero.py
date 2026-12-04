class Solution:
    def findClosestNumber(self, nums: List[int]) -> int:
        closest_num = nums[0]
        for num in nums:
            if abs(closest_num) > abs(num) or (abs(num) == abs(closest_num) and num > closest_num):
                closest_num = num
        return closest_num