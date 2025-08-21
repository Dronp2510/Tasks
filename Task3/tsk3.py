# matrix = [
#     ["1","0","1","0","0"],
#     ["1","0","1","1","1"],
#     ["1","1","1","1","1"],
#     ["1","0","0","1","0"]
# ]
# area = 0
# max_area = 0
# for i in range(len(matrix)):
#     for j in range(len(matrix[1])):
#         if matrix[i][j] == 0:
#             if area > max_area:
#                 max_area = area
#             area = 0
#         else:
#             area += 1
        
# print(max_area)

def largestRectangleArea(heights):
    stack = []  # (index, height)
    max_area = 0
    
    for i, h in enumerate(heights):
        start = i
        while stack and stack[-1][1] > h:
            index, height = stack.pop()
            max_area = max(max_area, height * (i - index))
            start = index
        stack.append((start, h))
    
    # Cleanup for remaining heights
    for i, h in stack:
        max_area = max(max_area, h * (len(heights) - i))
    
    return max_area


def maximalRectangle(matrix):
    if not matrix:
        return 0
    
    rows, cols = len(matrix), len(matrix[0])
    heights = [0] * cols
    max_area = 0
    
    for row in matrix:
        for j in range(cols):
            if row[j] == "1" or row[j] == 1:  # handle str or int input
                heights[j] += 1
            else:
                heights[j] = 0
        
        max_area = max(max_area, largestRectangleArea(heights))
    
    return max_area


# Example usage
matrix = [
  ["1","0","1","0","0"],
  ["1","0","1","1","1"],
  ["1","1","1","1","1"],
  ["1","0","0","1","0"]
]

print(maximalRectangle(matrix))  # Output: 6
