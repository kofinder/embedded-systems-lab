#pragma once

#include <iomanip>
#include <locale>
#include <ostream>

namespace robotics::telemetry {

// Numeric CSV only. Explicit classic locale guarantees a decimal point.
inline void write_header(std::ostream& out, const char* header) {
    out.imbue(std::locale::classic());
    out << std::fixed << std::setprecision(12) << header << '\n';
}

template<class... Values>
void write_row(std::ostream& out, const Values&... values) {
    unsigned index = 0;
    ((out << (index++ ? "," : "") << values), ...);
    out << '\n';
}

} // namespace robotics::telemetry
