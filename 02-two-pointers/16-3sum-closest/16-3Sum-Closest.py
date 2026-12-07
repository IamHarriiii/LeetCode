class Solution:
    def threeSumClosest(self, nums: list[int], target: int) -> int:
        nums.sort()
        n = len(nums)
        closest_summ = float("-inf")

        for i in range(n):
            if i > 0 and nums[i] == nums[i - 1]:
                continue
            
            left = i + 1
            right = n - 1

            while left < right:
                currentsumm = nums[i] + nums[left] + nums[right]

                if currentsumm == target:
                    return currentsumm
                
                if abs(currentsumm - target) < abs(closest_summ - target):
                    closest_summ = currentsumm
                
                if currentsumm < target:
                    left += 1
                else:
                    right -= 1
        
        return closest_summ