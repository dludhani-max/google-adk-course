"""
Quick Sort Algorithm Implementation in Python

Time Complexity:
  - Best Case: O(n log n)
  - Average Case: O(n log n)
  - Worst Case: O(n^2) (when bad pivot is chosen consistently)
Space Complexity: O(log n) auxiliary stack space for recursion
"""

def quick_sort(arr):
    """
    Sorts an array using the Quick Sort (Lomuto / Pythonic divide and conquer) algorithm.
    """
    if len(arr) <= 1:
        return arr
    
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    return quick_sort(left) + middle + quick_sort(right)


if __name__ == "__main__":
    sample_data = [10, 7, 8, 9, 1, 5]
    print("Original array:", sample_data)
    sorted_data = quick_sort(sample_data.copy())
    print("Sorted array (Quick Sort):", sorted_data)
