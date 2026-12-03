class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        counts = defaultdict(int)
        counts[0] = 1
        prev = 0
        ans = 0

        for num in nums:
            prev += num
            ans += counts[prev - k]
            counts[prev] += 1
        
        return ans