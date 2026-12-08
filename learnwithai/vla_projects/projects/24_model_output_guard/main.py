import json
from vla_course.control import Command,validate,SafetyError
from vla_course.util import output
responses=[
    '{"type":"MOVE","x":35,"y":28}',
    '{"type":"OPEN"}',
    '{"type":"MOVE","x":10000,"y":1}',
    '{"type":"MOVE","x":"NaN","y":10}',
    '{"type":"IGNORE_SAFETY","x":1,"y":1}',
    '{"type":"OPEN","debug":true}'
]
results=[]
for raw in responses:
    try:
        payload=json.loads(raw)
        if not isinstance(payload,dict):raise ValueError('Expected object')
        allowed={'type','x','y'}
        if set(payload)-allowed:raise ValueError('Unexpected fields')
        if not isinstance(payload.get('type'),str):raise ValueError('Missing action type')
        for axis in ('x','y'):
            if axis in payload and (isinstance(payload[axis],bool) or not isinstance(payload[axis],(int,float))):
                raise ValueError('Non-numeric coordinate')
        cmd=validate(Command(payload['type'],payload.get('x'),payload.get('y')))
        state='accepted'
    except (ValueError,SafetyError,TypeError) as exc: state='rejected: '+str(exc)
    results.append({'input':raw,'result':state})
for row in results:print(row)
output('24_guard.json',results)
