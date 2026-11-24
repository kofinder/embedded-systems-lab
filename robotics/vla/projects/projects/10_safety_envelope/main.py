from vla_course.control import World,Command,validate,SafetyError
w=World()
for cmd in (Command('MOVE',1000,50),Command('MOVE',30,20)):
    try: validate(cmd); print('Validated:',cmd)
    except SafetyError as e: print('Rejected:',e)
w.move(30,20)
w.stop()
try: w.move(25,25)
except SafetyError as e: print('STOP ACTIVE:',e)
print('Final state:',w.state())
