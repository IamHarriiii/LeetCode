class Solution:
    def maxArea(self, heights: list[int]) -> int:
        leftIndex, rightIndex = 0, len(heights) - 1
        maxWater = 0
        width, height = 0, 0

        while leftIndex < rightIndex:
            width = rightIndex - leftIndex
            height = min(heights[rightIndex] , heights[leftIndex])

            maxWater = max(maxWater, (width * height))

            if heights[leftIndex] < heights[rightIndex]:
                leftIndex += 1
            else:
                rightIndex -= 1

        return maxWater