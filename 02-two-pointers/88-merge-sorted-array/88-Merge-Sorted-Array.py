class Solution:
    def merge(self, nums1: list[int], m: int, nums2: list[int], n: int) -> None:
        """
        Do not return anything, modify nums1 in-place instead.
        """
        if len(nums1) == 0:
            return
         
        nums1_index = m - 1
        nums2_index = n - 1
        write_index = m + n - 1

        while nums2_index >= 0:
            if nums1_index >= 0 and nums1[nums1_index] > nums2[nums2_index]: 
                nums1[write_index] = nums1[nums1_index]
                nums1_index -= 1
            else:
                nums1[write_index] = nums2[nums2_index]
                nums2_index -= 1
            write_index -= 1