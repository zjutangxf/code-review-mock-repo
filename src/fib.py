def fib(n):
    """Return the n-th Fibonacci number (0-indexed, iterative)."""
    if n < 0:
        raise ValueError("n must be a non-negative integer")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def fib_sequence(n):
    """Return a list of the first n Fibonacci numbers."""
    if n < 0:
        raise ValueError("n must be a non-negative integer")
    seq = []
    a, b = 0, 1
    for _ in range(n):
        seq.append(a)
        a, b = b, a + b
    return seq


if __name__ == "__main__":
    print(fib_sequence(10))
