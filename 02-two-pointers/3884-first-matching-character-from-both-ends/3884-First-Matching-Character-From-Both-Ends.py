class Solution:
    def firstMatchingIndex(self, s: str) -> int:
        i = 0
        n = len(s)

        while i <= (n - 1) // 2:
            if s[i] == s[n - i - 1]:
                return i
            else:
                i += 1
        return -1