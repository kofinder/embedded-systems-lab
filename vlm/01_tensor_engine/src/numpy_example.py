
import numpy as np

x = np.arange(1, 7, dtype=np.float32)

matrix = x.reshape(2, 3)

transposed = matrix.T

print("Original buffer:")
print(x)

print("Original matrix:")
print(matrix)

print("Rank:", matrix.ndim)
print("Shape:", matrix.shape)
print("Data type:", matrix.dtype)
print("Elements:", matrix.size)
print("Memory:", matrix.nbytes)
print("Byte strides:", matrix.strides)

print("Indexed value:", matrix[1, 1])

print("Transposed matrix:")
print(transposed)

print("Transposed shape:", transposed.shape)
print("Transposed strides:", transposed.strides)

print("Flattened transpose:")
print(transposed.flatten())

print("Shares memory:",
      np.shares_memory(matrix, transposed))
