"""
Merge Sort Algorithm Implementation in Python

Time Complexity:
  - Best Case: O(n log n)
  - Average Case: O(n log n)
  - Worst Case: O(n log n)
Space Complexity: O(n) (Auxiliary space for sub-arrays)
"""

def merge_sort(arr):
    """
    Sorts an array using the Divide and Conquer Merge Sort algorithm.
    """
    if len(arr) <= 1:
        return arr
    
    mid = len(arr) // 2
    left_half = merge_sort(arr[:mid])
    right_half = merge_sort(arr[mid:])
    
    return merge(left_half, right_half)


def merge(left, right):
    """
    Merges two sorted lists into one sorted list.
    """
    sorted_arr = []
    i = j = 0
    
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            sorted_arr.append(left[i])
            i += 1
        else:
            sorted_arr.append(right[j])
            j += 1
            
    # Append remaining elements if any
    sorted_arr.extend(left[i:])
    sorted_arr.extend(right[j:])
    
    return sorted_arr


if __name__ == "__main__":
    sample_data = [38, 27, 43, 3, 9, 82, 10]
    print("Original array:", sample_data)
    sorted_data = merge_sort(sample_data.copy())
    print("Sorted array (Merge Sort):", sorted_data)
