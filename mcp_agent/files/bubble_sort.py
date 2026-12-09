"""
Bubble Sort Algorithm Implementation in Python

Time Complexity:
  - Best Case: O(n) (when already sorted, with optimization flag)
  - Average Case: O(n^2)
  - Worst Case: O(n^2)
Space Complexity: O(1) (In-place)
"""

def bubble_sort(arr):
    """
    Sorts an array using the Bubble Sort algorithm.
    Repeatedly steps through the list, compares adjacent elements,
    and swaps them if they are in the wrong order.
    """
    n = len(arr)
    for i in range(n):
        swapped = False
        # Last i elements are already in place
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        # If no two elements were swapped by inner loop, then list is sorted
        if not swapped:
            break
    return arr


if __name__ == "__main__":
    sample_data = [64, 34, 25, 12, 22, 11, 90]
    print("Original array:", sample_data)
    sorted_data = bubble_sort(sample_data.copy())
    print("Sorted array (Bubble Sort):", sorted_data)
