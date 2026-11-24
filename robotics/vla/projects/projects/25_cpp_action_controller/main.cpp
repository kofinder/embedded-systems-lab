#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>

// Educational bounded command executor. No real motor or hardware connections.
int main() {
  double x = 0.5, y = 0.5;
  bool gripping = false, stopped = false;
  std::cout << std::fixed << std::setprecision(3);
  std::string line;
  while (std::getline(std::cin, line)) {
    if (line.empty() || line[0] == '#') continue;
    std::istringstream ss(line);
    std::string action, arg, extra;
    ss >> action;
    if (action == "STOP") {
      if (ss >> extra) { std::cerr << "STOP extra argument rejected\n"; return 2; }
      stopped = true;
      std::cout << "STOP latched\n";
      continue;
    }
    if (stopped) { std::cerr << "Rejected after STOP: " << line << '\n'; return 3; }
    if (action == "MOVE") {
      double nx, ny;
      if (!(ss >> nx >> ny) || (ss >> extra) || !std::isfinite(nx) || !std::isfinite(ny)
          || nx < 0 || nx > 1 || ny < 0 || ny > 1) {
        std::cerr << "Rejected MOVE: " << line << '\n';
        return 2;
      }
      const double dx = nx-x, dy = ny-y, distance = std::hypot(dx,dy);
      const double scale = distance > 0.2 ? 0.2/distance : 1.0;
      x = std::clamp(x + dx*scale, 0.0, 1.0);
      y = std::clamp(y + dy*scale, 0.0, 1.0);
      std::cout << "MOVE -> (" << x << "," << y << ")\n";
    } else if (action == "GRIP") {
      if (!(ss >> arg) || (ss >> extra) || (arg != "OPEN" && arg != "CLOSE")) {
        std::cerr << "Rejected GRIP: " << line << '\n';
        return 2;
      }
      gripping = (arg == "CLOSE");
      std::cout << "GRIP -> " << (gripping ? "CLOSED" : "OPEN") << '\n';
    } else {
      std::cerr << "Rejected unknown action: " << line << '\n';
      return 2;
    }
  }
  std::cout << "Final x=" << x << " y=" << y << " gripping=" << gripping << '\n';
  return 0;
}
