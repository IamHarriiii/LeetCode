class Solution:
    def shipWithinDays(self, weights: list[int], days: int) -> int:
        low = max(weights)
        high = sum(weights)

        def can_ship(capacity):
            needed_days = 1
            current_load = 0

            for w in weights:
                if current_load + w > capacity:
                    needed_days += 1
                    current_load = w
                else:
                    current_load += w
            
            return needed_days <= days

        while low < high:
            mid = low + (high - low) // 2

            if can_ship(mid):
                high = mid
            else:
                low = mid + 1
        
        return low