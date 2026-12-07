class Solution:
    def validPalindrome(self, s: str) -> bool:
        def isPalindrome(left: int, right: int) -> bool:
            while left < right:
                if s[left] != s[right]:
                    return False
                left += 1
                right -= 1
            return True

        leftIndex = 0
        rightIndex = len(s) - 1

        while leftIndex < rightIndex:
            if s[leftIndex] != s[rightIndex]:
                return isPalindrome(leftIndex + 1, rightIndex) or isPalindrome(leftIndex, rightIndex - 1)
            leftIndex += 1
            rightIndex -= 1

        return True
