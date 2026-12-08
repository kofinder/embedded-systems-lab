from vla_course.control import Command,validate,SafetyError
commands=[Command('MOVE',30,40),Command('OPEN'),Command('STOP'),
          Command('MOVE',900,10),Command('MOVE',float('nan'),5),Command('POWER_OFF')]
for c in commands:
    try: print('ACCEPT:',validate(c))
    except SafetyError as exc: print('REJECT:',c,'because',exc)
