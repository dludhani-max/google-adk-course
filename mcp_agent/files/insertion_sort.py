"""
Insertion Sort Algorithm Implementation in Python

Time Complexity:
  - Best Case: O(n) (when array is already sorted)
  - Average Case: O(n^2)
  - Worst Case: O(n^2)
Space Complexity: O(1) (In-place)
"""

def insertion_sort(arr):
    """
    Sorts an array using the Insertion Sort algorithm.
    Builds the final sorted array one item at a time by inserting
    each element into its correct position.
    """
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        
        # Move elements of arr[0..i-1], that are greater than key,
        # to one position ahead of their current position
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
        
    return arr


if __name__ == "__main__":
    sample_data = [12, 11, 13, 5, 6]
    print("Original array:", sample_data)
    sorted_data = insertion_sort(sample_data.copy())
    print("Sorted array (Insertion Sort):", sorted_data)
