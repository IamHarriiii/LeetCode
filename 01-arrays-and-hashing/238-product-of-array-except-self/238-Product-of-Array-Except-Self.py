from typing import List

class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        answer = [1] * n
        
        # Prefix products
        for i in range(1, n):
            answer[i] = answer[i - 1] * nums[i - 1]
        
        # Suffix products
        product = 1
        for i in range(n - 1, -1, -1):
            answer[i] *= product
            product *= nums[i]
        
        return answer