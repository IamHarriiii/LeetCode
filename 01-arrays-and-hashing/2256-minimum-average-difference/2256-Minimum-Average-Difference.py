class Solution:
    def minimumAverageDifference(self, nums: list[int]) -> int:
        n = len(nums)
        total_sum = sum(nums)
        left_sum = 0
        right_sum = 0

        min_diff = float("inf")
        best_idx = 0

        for index, value in enumerate(nums):
            left_sum += value
            left_count = index + 1
            left_average = left_sum // left_count

            right_count = n - index - 1
            if right_count > 0:
                right_sum = total_sum - left_sum
                right_average = right_sum // right_count
            else:
                right_average = 0
            
            diff = abs(left_average - right_average)
            if diff < min_diff:
                min_diff = diff
                best_idx = index

                if diff == 0:
                    break
        return best_idx