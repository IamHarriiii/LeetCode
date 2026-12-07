class Solution:
    def trap(self, height: list[int]) -> int:
        if not height:
            return 0
        
        leftIndex, rightIndex = 0, len(height) - 1
        leftMax, rightMax, totalWater = 0, 0, 0

        while leftIndex < rightIndex:
            if height[leftIndex] < height[rightIndex]:
                if height[leftIndex] >= leftMax:
                    leftMax = height[leftIndex]
                else:
                    totalWater += leftMax - height[leftIndex]
                
                leftIndex += 1
            else:
                if height[rightIndex] >= rightMax:
                    rightMax = height[rightIndex]
                else:
                    totalWater += rightMax - height[rightIndex]
                rightIndex -= 1
        
        return totalWater