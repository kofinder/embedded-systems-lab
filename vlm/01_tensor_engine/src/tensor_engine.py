
import math


class Tensor:

    def __init__(self, data, shape):
        self.data = list(data)
        self.shape = tuple(shape)

        self.validate_shape(self.shape)

        if len(self.data) != math.prod(self.shape):
            raise ValueError("Invalid tensor shape")

        self.strides = self.compute_strides()

    @staticmethod
    def validate_shape(shape):
        for dim in shape:
            if not isinstance(dim, int) or dim <= 0:
                raise ValueError("Invalid dimension")

    @property
    def rank(self):
        return len(self.shape)

    @property
    def numel(self):
        return len(self.data)

    def compute_strides(self):
        strides = [1] * self.rank

        for i in range(self.rank - 2, -1, -1):
            strides[i] = (
                strides[i + 1] * self.shape[i + 1]
            )

        return tuple(strides)

    def offset(self, indices):

        if len(indices) != self.rank:
            raise ValueError("Incorrect rank")

        offset = 0

        for index, dim, stride in zip(
            indices, self.shape, self.strides
        ):
            if index < 0 or index >= dim:
                raise IndexError("Index out of range")

            offset += index * stride

        return offset

    def get(self, *indices):
        return self.data[self.offset(indices)]

    def set(self, value, *indices):
        self.data[self.offset(indices)] = value

    def reshape(self, new_shape):
        new_shape = tuple(new_shape)

        self.validate_shape(new_shape)

        if math.prod(new_shape) != self.numel:
            raise ValueError("Invalid reshape")

        self.shape = new_shape
        self.strides = self.compute_strides()

        return self

    def flatten(self):
        return Tensor(self.data, (self.numel,))

    def transpose(self):

        if self.rank != 2:
            raise ValueError("Expected a matrix")

        rows, cols = self.shape

        output = []

        for j in range(cols):
            for i in range(rows):
                output.append(self.get(i, j))

        return Tensor(output, (cols, rows))


if __name__ == "__main__":

    x = Tensor(
        [1, 2, 3, 4, 5, 6],
        (2, 3)
    )

    print("Data:", x.data)
    print("Shape:", x.shape)
    print("Rank:", x.rank)
    print("Elements:", x.numel)
    print("Strides:", x.strides)

    print("x[1,1]:", x.get(1, 1))

    y = x.transpose()

    print("Transpose:", y.data)
    print("New shape:", y.shape)

    x.reshape((3, 2))

    print("Reshape:", x.data)
    print("New shape:", x.shape)
