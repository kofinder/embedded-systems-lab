from vla_course.language import parse,InstructionError
commands=['pick up the red ball','pick the blue box and place on the right',
          'inspect the green ball','wave','stop','fly to the moon']
for text in commands:
    try: print(text,'=>',parse(text).to_dict())
    except InstructionError as exc: print(text,'=> REJECTED:',exc)
