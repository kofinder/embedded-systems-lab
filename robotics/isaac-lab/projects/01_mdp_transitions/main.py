from coursekit.io import json_file
# State is a robot reaching toward a target; action is one fixed discrete step.
transitions = {
    'far': {'approach': [('near', 0.85, 0.1), ('far', 0.15, -0.05)],
            'wait': [('far', 1.0, -0.02)]},
    'near': {'approach': [('goal', 0.65, 1.0), ('near', 0.35, -0.05)],
             'wait': [('near', 1.0, -0.02)]},
    'goal': {'approach': [('goal', 1.0, 0.0)], 'wait': [('goal', 1.0, 0.0)]},
}
for state, actions in transitions.items():
    for action, options in actions.items():
        assert abs(sum(p for _,p,_ in options)-1)<1e-10
        print(state,action,'=>',options)
json_file('01_mdp_transitions','mdp.json',transitions)
