"""
Selection Sort Algorithm Implementation in Python

Time Complexity:
  - Best Case: O(n^2)
  - Average Case: O(n^2)
  - Worst Case: O(n^2)
Space Complexity: O(1) (In-place)
"""

def selection_sort(arr):
    """
    Sorts an array using the Selection Sort algorithm.
    Repeatedly finds the minimum element from the unsorted part
    and puts it at the beginning.
    """
    n = len(arr)
    for i in range(n):
        # Find the minimum element in unsorted array
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
                
        # Swap the found minimum element with the first element of unsorted part
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
        
    return arr


if __name__ == "__main__":
    sample_data = [64, 25, 12, 22, 11]
    print("Original array:", sample_data)
    sorted_data = selection_sort(sample_data.copy())
    print("Sorted array (Selection Sort):", sorted_data)
