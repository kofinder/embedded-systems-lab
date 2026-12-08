#include <telemetry/CsvWriter.hpp>
#include <sstream>
#include <stdexcept>
int main() {
    std::ostringstream out;
    robotics::telemetry::write_header(out, "time,position,contacts");
    robotics::telemetry::write_row(out, 0.1, -0.25, 2);
    if (out.str() != "time,position,contacts\n0.100000000000,-0.250000000000,2\n")
        throw std::runtime_error("CSV format mismatch");
}
