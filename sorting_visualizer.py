# sorting_visualizer.py

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random

# --- Sorting Algorithms (as Generators) ---

def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
            yield arr, {j: "lightcoral", j + 1: "lightgreen"}, {} # Yield array and colors for comparison/swap

def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
            yield arr, {i: "lightgreen", j + 1: "lightcoral"}, {}
        arr[j + 1] = key
        yield arr, {j + 1: "lightgreen"}, {}

def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
            yield arr, {i: "lightgreen", j: "lightcoral", min_idx: "orange"}, {}
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
        yield arr, {i: "lightgreen", min_idx: "blue"}, {}

def merge_sort(arr, l=0, r=None):
    if r is None:
        r = len(arr) - 1

    if l < r:
        m = (l + r) // 2
        yield from merge_sort(arr, l, m)
        yield from merge_sort(arr, m + 1, r)
        yield from merge(arr, l, m, r)

def merge(arr, l, m, r):
    n1 = m - l + 1
    n2 = r - m
    L = [arr[l + i] for i in range(n1)]
    R = [arr[m + 1 + i] for i in range(n2)]

    i = j = 0
    k = l

    while i < n1 and j < n2:
        if L[i] <= R[j]:
            arr[k] = L[i]
            i += 1
        else:
            arr[k] = R[j]
            j += 1
        yield arr, {k: "lightgreen"}, {l + i: "lightblue", m + 1 + j: "lightblue"}
        k += 1

    while i < n1:
        arr[k] = L[i]
        yield arr, {k: "lightgreen"}, {}
        i += 1
        k += 1

    while j < n2:
        arr[k] = R[j]
        yield arr, {k: "lightgreen"}, {}
        j += 1
        k += 1

def quick_sort(arr, low=0, high=None):
    if high is None:
        high = len(arr) - 1
    
    if low < high:
        pi, gen = partition(arr, low, high)
        yield from gen
        
        yield from quick_sort(arr, low, pi - 1)
        yield from quick_sort(arr, pi + 1, high)

def partition(arr, low, high):
    pivot = arr[high]
    i = low - 1
    yield arr, {high: "orange"}, {k: "lightblue" for k in range(low, high)} # Pivot and comparison range
    for j in range(low, high):
        if arr[j] < pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
            yield arr, {i: "lightgreen", j: "lightcoral", high: "orange"}, {}
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    yield arr, {i + 1: "blue"}, {} # Final pivot position
    
    # This function is special, it needs to return the generator and the partition index
    return i + 1, (y for y in ()) # Empty generator


# --- Visualization Function ---

def visualize_sorting(algorithm_generator, arr, speed):
    """
    Animates the sorting process.
    `algorithm_generator`: A generator function (e.g., bubble_sort) that yields the array state.
    `arr`: The list of numbers to sort.
    `speed`: Delay between frames in milliseconds.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_title(algorithm_generator.__name__.replace('_', ' ').title())
    container = ax.bar(range(len(arr)), arr, align='edge', width=0.8)
    ax.set_xlim(0, len(arr))
    ax.set_ylim(0, int(1.1 * max(arr)))

    text = ax.text(0.02, 0.95, "", transform=ax.transAxes)

    # Use a list to hold the generator to "exhaust" it and get all frames
    frames = list(algorithm_generator(arr.copy()))
    
    def update(frame_data):
        arr_state, colors, highlights = frame_data
        for i, (bar, val) in enumerate(zip(container, arr_state)):
            bar.set_height(val)
            # Default color
            bar.set_color('skyblue')
            # Highlighted for comparison
            if i in highlights:
                bar.set_color(highlights[i])
            # Specific colors for actions
            if i in colors:
                bar.set_color(colors[i])
        
        text.set_text(f"Step: {update.counter}")
        update.counter += 1
        return container
    
    update.counter = 0

    # Create the animation
    ani = animation.FuncAnimation(
        fig, 
        update, 
        frames=frames,
        blit=False, # blit=False is often more compatible
        repeat=False, 
        interval=speed,
        cache_frame_data=False # Important for generators
    )
    
    return ani