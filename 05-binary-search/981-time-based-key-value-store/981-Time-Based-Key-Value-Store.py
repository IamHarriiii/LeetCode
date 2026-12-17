class TimeMap:

    def __init__(self):
        self.store = defaultdict(list)

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.store[key].append((value, timestamp))

    def get(self, key: str, timestamp: int) -> str:
        if not key in self.store:
            return ""
        
        entries = self.store[key]
        left = 0
        right = len(entries) - 1
        result = ""

        while left <= right:
            mid = left + (right - left) // 2
            mid_val, mid_time = entries[mid]

            if mid_time == timestamp:
                return mid_val
            
            elif mid_time < timestamp:
                result = mid_val
                left = mid + 1
            else:
                right = mid - 1
        
        return result


# Your TimeMap object will be instantiated and called as such:
# obj = TimeMap()
# obj.set(key,value,timestamp)
# param_2 = obj.get(key,timestamp)