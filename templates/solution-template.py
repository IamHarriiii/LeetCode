
"""
========================================================
Problem       : Problem Name
LeetCode      : Problem Number
Difficulty    : Easy / Medium / Hard
Topic         : Topic Name
Pattern       : Algorithmic Pattern

Approach      : Optimal Approach

Time          : O(?)
Space         : O(?)
========================================================

INTUITION:
Explain the fundamental observation behind the solution.

ALGORITHM:
1. Step one.
2. Step two.
3. Step three.

EDGE CASES:
- Case 1
- Case 2

========================================================
"""


class Solution:

    def solve(self, ...):
        """
        Explain the core intuition.

        Args:
            Describe the input parameters.

        Returns:
            Describe the expected output.
        """

        # Implementation
        pass


# ======================================================
# LOCAL TESTING
# ======================================================

if __name__ == "__main__":

    solution = Solution()

    test_cases = [
        # (input, expected_output)
    ]

    for index, (input_data, expected) in enumerate(test_cases, 1):

        # Adapt this invocation to the actual problem.
        result = solution.solve(input_data)

        assert result == expected, (
            f"Test {index} failed: "
            f"expected {expected}, got {result}"
        )

        print(f"Test {index}: PASSED")
