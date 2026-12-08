from coursekit.offline import output
from pathlib import Path
import subprocess
p=output("10_cpp_action_bridge","command.txt")
p.write_text("shoulder 0.75\n",encoding="utf-8")
source=Path(__file__).with_name("controller.cpp")
exe=output("10_cpp_action_bridge","controller")
subprocess.run(["g++","-std=c++17","-Wall","-Wextra",str(source),"-o",str(exe)],check=True)
subprocess.run([str(exe),str(p)],check=True)
