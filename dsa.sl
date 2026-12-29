# ============================================================
#  BOLO data structures and algorithms demo
#  Run: python3 bolo.py examples/dsa.sl
# ============================================================

# 1. Lists
let nums = [5, 2, 9, 1]
print(nums)
print(nums[2])
print(len(nums))
push(nums, 7)
print(nums)
let last = pop(nums)
print(last)

# 2. Bubble sort
let n = len(nums)
let i = 0
while i < n - 1
    let j = 0
    while j < n - 1 - i
        if nums[j] > nums[j + 1]
            swap(nums, j, j + 1)
        end
        let j = j + 1
    end
    let i = i + 1
end
print(nums)

# 3. Binary search (the list must be sorted)
func binary_search(arr, target)
    let low = 0
    let high = len(arr) - 1
    while low <= high
        let mid = (low + high) // 2
        if arr[mid] == target
            return mid
        end
        if arr[mid] < target
            let low = mid + 1
        else
            let high = mid - 1
        end
    end
    return -1
end
print(binary_search(nums, 5))
print(binary_search(nums, 4))

# 4. Recursion
func factorial(n)
    if n <= 1
        return 1
    end
    return n * factorial(n - 1)
end
print(factorial(5))

func fib(n)
    if n < 2
        return n
    end
    return fib(n - 1) + fib(n - 2)
end
print(fib(10))

# 5. A loop over a list, with continue and break
let data = [4, 8, 15, 16, 23, 42]
for x in data
    if x < 10
        continue
    end
    print(x)
    if x > 20
        break
    end
end
