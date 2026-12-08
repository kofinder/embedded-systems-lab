
#include <iostream>
#include <vector>
#include <stdexcept>
#include <numeric>
#include <functional>
#include <utility>
#include <limits>

class Tensor
{
private:

    std::vector<double> data_;
    std::vector<std::size_t> shape_;
    std::vector<std::size_t> strides_;

    static std::size_t num_elements(
        const std::vector<std::size_t>& shape)
    {
        std::size_t n = 1;

        for (auto dim : shape)
        {
            if (dim == 0)
                throw std::invalid_argument(
                    "Invalid dimension"
                );

            if (n >
                std::numeric_limits<std::size_t>::max()
                / dim)
                throw std::overflow_error(
                    "Tensor size overflow"
                );

            n *= dim;
        }

        return n;
    }

    void compute_strides()
    {
        strides_.assign(shape_.size(), 1);

        for (std::size_t i = shape_.size();
             i > 1; --i)
        {
            strides_[i - 2] =
                strides_[i - 1] * shape_[i - 1];
        }
    }

public:

    Tensor(
        std::vector<double> data,
        std::vector<std::size_t> shape)
        : data_(std::move(data)),
          shape_(std::move(shape))
    {
        if (data_.size() != num_elements(shape_))
            throw std::invalid_argument(
                "Invalid tensor shape"
            );

        compute_strides();
    }

    std::size_t rank() const
    {
        return shape_.size();
    }

    std::size_t numel() const
    {
        return data_.size();
    }

    const auto& shape() const
    {
        return shape_;
    }

    const auto& strides() const
    {
        return strides_;
    }

    const auto& data() const
    {
        return data_;
    }

    std::size_t offset(
        const std::vector<std::size_t>& indices) const
    {
        if (indices.size() != rank())
            throw std::invalid_argument(
                "Incorrect rank"
            );

        std::size_t result = 0;

        for (std::size_t i = 0; i < rank(); ++i)
        {
            if (indices[i] >= shape_[i])
                throw std::out_of_range(
                    "Invalid index"
                );

            result += indices[i] * strides_[i];
        }

        return result;
    }

    double get(
        const std::vector<std::size_t>& indices) const
    {
        return data_[offset(indices)];
    }

    void set(
        const std::vector<std::size_t>& indices,
        double value)
    {
        data_[offset(indices)] = value;
    }

    void reshape(
        const std::vector<std::size_t>& new_shape)
    {
        if (num_elements(new_shape) != numel())
            throw std::invalid_argument(
                "Invalid reshape"
            );

        shape_ = new_shape;

        compute_strides();
    }

    Tensor flatten() const
    {
        return Tensor(data_, {numel()});
    }

    Tensor transpose() const
    {
        if (rank() != 2)
            throw std::invalid_argument(
                "Expected a matrix"
            );

        auto rows = shape_[0];
        auto cols = shape_[1];

        std::vector<double> output;

        output.reserve(numel());

        for (std::size_t j = 0; j < cols; ++j)
        {
            for (std::size_t i = 0; i < rows; ++i)
            {
                output.push_back(get({i, j}));
            }
        }

        return Tensor(
            std::move(output),
            {cols, rows}
        );
    }

    void print() const
    {
        std::cout << "Data: ";

        for (double v : data_)
            std::cout << v << ' ';

        std::cout << "\nShape: ";

        for (auto dim : shape_)
            std::cout << dim << ' ';

        std::cout << "\nStrides: ";

        for (auto stride : strides_)
            std::cout << stride << ' ';

        std::cout << '\n';
    }
};


int main()
{
    Tensor x(
        {1, 2, 3, 4, 5, 6},
        {2, 3}
    );

    std::cout << "Original tensor:\n";

    x.print();

    std::cout << "x[1,1] = "
              << x.get({1, 1})
              << '\n';

    Tensor y = x.transpose();

    std::cout << "\nTranspose:\n";

    y.print();

    x.reshape({3, 2});

    std::cout << "\nReshape:\n";

    x.print();

    return 0;
}
