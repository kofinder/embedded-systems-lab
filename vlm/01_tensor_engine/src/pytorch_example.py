
import torch

x = torch.arange(
    1, 7, dtype=torch.float32
)

matrix = x.reshape(2, 3)

transposed = matrix.transpose(0, 1)

print("Original tensor:")
print(matrix)

print("Rank:", matrix.ndim)
print("Shape:", tuple(matrix.shape))
print("Data type:", matrix.dtype)
print("Elements:", matrix.numel())
print("Element size:", matrix.element_size())
print("Strides:", matrix.stride())
print("Contiguous:", matrix.is_contiguous())

print("Transposed tensor:")
print(transposed)

print("Shape:", tuple(transposed.shape))
print("Strides:", transposed.stride())
print("Contiguous:",
      transposed.is_contiguous())

contiguous = transposed.contiguous()

print("Contiguous copy:")
print(contiguous)

print("New strides:", contiguous.stride())

print("Flattened result:")
print(contiguous.flatten())
