#!/usr/bin/env python3
"""Shared numeric CSV checks plus opt-in lesson-specific physical checks.
Uses only the Python standard library. Profiles assume the supplied XML/gains.
"""
import argparse
import csv
import math
import statistics
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('file')
parser.add_argument('--profile', choices=['generic', 'free_fall', 'passive_pendulum', 'joint_control', 'pendulum', 'double_pendulum', 'robot_arm', 'inverse_kinematics', 'trajectory_tracking', 'gripper', 'mobile_robot', 'quadruped', 'humanoid', 'mpc'], default='generic')
parser.add_argument('--mode', default='')
args = parser.parse_args()
try:
    with open(args.file, newline='') as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames or []
        if len(fields) < 2 or len(set(fields)) != len(fields):
            raise ValueError('Invalid CSV header')
        rows = []
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError('Malformed CSV record')
            rows.append({k: float(v) for k, v in row.items()})
    time_key = 'time' if 'time' in fields else 'time_s'
    if len(rows) < 2 or time_key not in fields:
        raise ValueError('Expected at least two rows and time or time_s column')
    if not all(math.isfinite(v) for row in rows for v in row.values()):
        raise ValueError('Non-finite values')
    times = [row[time_key] for row in rows]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError('Timestamps must strictly increase')
except (OSError, ValueError, csv.Error) as exc:
    sys.exit(f'ERROR: {exc}')

print(f'=== {args.profile} / {args.mode or "default"} analysis ===')
print(f'Samples: {len(rows)} | Last timestamp: {times[-1]:.6f} s')
checks = []
def check(label, condition, detail=''):
    checks.append(bool(condition))
    print(f'[{"PASS" if condition else "FAIL"}] {label}' + (f' ({detail})' if detail else ''))
def clip(x, lim):
    return max(-lim, min(lim, x))
def require(*names):
    if not set(names).issubset(fields):
        sys.exit(f'ERROR: Profile requires columns: {", ".join(names)}')
check('Finite data and strictly increasing time', True)

if args.profile in ('pendulum', 'joint_control'):
    require('target', 'position', 'velocity', 'error', 'torque')
    kp, kd, limit = (20., 2., 20.) if args.profile == 'pendulum' else (15., 2., 10.)
    mode = args.mode or 'pd'
    if mode not in ('pd', 'pid', 'pd_gravity') or (args.profile == 'joint_control' and mode != 'pd'):
        sys.exit('ERROR: Unsupported controller mode for this profile')
    errors = [r['target'] - r['position'] for r in rows]
    print(f'Final position: {rows[-1]["position"]:.6f} rad | Final error: {errors[-1]:.6f} rad')
    print(f'RMSE: {math.sqrt(statistics.mean(e*e for e in errors)):.6f} rad')
    print(f'Sampled peak velocity: {max(abs(r["velocity"]) for r in rows):.6f} rad/s')
    print(f'Sampled peak torque: {max(abs(r["torque"]) for r in rows):.6f} Nm')
    check('Tracking error equation', max(abs(r['error']-e) for r,e in zip(rows,errors)) <= .0011)
    check('Motor torque limits', all(abs(r['torque']) <= limit + .001 for r in rows))
    dt = statistics.median(b-a for a,b in zip(times,times[1:]))
    if mode == 'pid' and (abs(times[0]) > 1e-8 or any(abs(b-a-dt)>1e-8 for a,b in zip(times,times[1:]))):
        sys.exit('ERROR: PID verification requires uniform, every-step data starting at t=0')
    integral = 0.
    predicted = []
    for r,e in zip(rows,errors):
        base = kp*e-kd*r['velocity']
        if mode == 'pd_gravity':
            base += 9.81*.275*math.sin(r['position'])
        elif mode == 'pid':
            candidate = integral + e*dt
            raw = base + 10*candidate
            if -limit <= raw <= limit or (raw > limit and e < 0) or (raw < -limit and e > 0):
                integral = candidate
            base += 10*integral
        predicted.append(clip(base,limit))
    residual = max(abs(r['torque']-p) for r,p in zip(rows,predicted))
    check('Controller equation', residual <= .012, f'max residual {residual:.6g} Nm')
    if args.profile == 'pendulum':
        if mode == 'pd':
            # Bisection for the independent static balance, no SciPy dependency.
            a,b = -1.57,1.57
            ref = rows[-1]['target']
            def balance(q): return kp*(ref-q)-9.81*.275*math.sin(q)
            if balance(a)*balance(b)>0:
                sys.exit('ERROR: Equilibrium not bracketed by joint limits')
            for _ in range(70):
                c=(a+b)/2
                if balance(c)>0: a=c
                else: b=c
            expected=(a+b)/2
        else:
            expected=rows[-1]['target']
        check('Expected final equilibrium', abs(rows[-1]['position']-expected)<=.001, f'expected {expected:.6f} rad')
        check('Stationary final state', abs(rows[-1]['velocity'])<=.001)
        check('Target tracking within 0.01 rad', abs(errors[-1])<=.01)
    else:
        check('Reference trajectory', max(abs(r['target']-.4*math.sin(2*t)) for t,r in zip(times,rows))<=.001)
        print('No fixed-position acceptance test for a moving target.')
elif args.profile == 'free_fall':
    require('height_m')
    # Check only well before contact; the default 2 ms Euler integration has discretization error.
    early = [(t,r['height_m']) for t,r in zip(times,rows) if 0 <= t <= .4]
    if len(early)<2:
        sys.exit('ERROR: Need at least two pre-contact samples')
    error = max(abs(h-(1.-.5*9.81*t*t)) for t,h in early)
    check('Pre-contact ballistic height', error<=.01, f'max difference {error:.6g} m')
    if 'velocity_z' in fields:
        early_rows = [r for r in rows if 0 <= r[time_key] <= .4]
        check('Pre-contact velocity', max(abs(r['velocity_z']+9.81*r[time_key]) for r in early_rows)<=.001)
        check('Pre-contact acceleration', max(abs(r['acceleration_z']+9.81) for r in early_rows)<=.001)
        check('No early contact', all(r['contacts']==0 for r in early_rows))
        check('Floor contact observed', any(r['contacts']>0 for r in rows))
    print('Contact/bounce behavior is not validated quantitatively by this test.')
elif args.profile == 'passive_pendulum':
    require('position','velocity','acceleration','tip_x','tip_z','potential','kinetic','energy','dissipated','energy_balance','contacts')
    mode = args.mode or 'damped'
    if mode not in ('damped','undamped'):
        sys.exit('ERROR: Choose damped or undamped')
    check('Released from 0.8 rad at rest', abs(rows[0]['position']-.8)<1e-8 and abs(rows[0]['velocity'])<1e-8)
    check('Full 10-second trial', times[-1]>=9.999)
    check('No contacts', all(r['contacts']==0 for r in rows))
    tip_error=max(math.hypot(r['tip_x']+.55*math.sin(r['position']),r['tip_z']-.7+.55*math.cos(r['position'])) for r in rows)
    check('Analytical tip position',tip_error<=1e-8,f'max {tip_error:.6g} m')
    check('Energy accounting',all(abs(r['energy']-r['potential']-r['kinetic'])<=1e-8 for r in rows))
    check('Energy balance accounting',all(abs(r['energy_balance']-r['energy']-r['dissipated'])<=1e-8 for r in rows))
    b=.2 if mode=='damped' else 0.
    loss=0.; residual=0.
    for i,r in enumerate(rows):
        if i:
            loss += .5*b*(r['velocity']**2+rows[i-1]['velocity']**2)*(times[i]-times[i-1])
        residual=max(residual,abs(loss-r['dissipated']))
    check('Damping work calculation',residual<=1e-7,f'max {residual:.6g} J')
    drift=max(abs(r['energy_balance']-rows[0]['energy']) for r in rows)
    check('Mechanical energy plus damping work conserved',drift<=.002,f'max {drift:.6g} J')
    check('Pendulum swings through zero',min(r['position'] for r in rows)<0)
    if mode=='damped':
        check('Settles near downward equilibrium',abs(rows[-1]['position'])<=.01 and abs(rows[-1]['velocity'])<=.05)
    else:
        check('Undamped motion persists',max(abs(r['position']) for r in rows if r[time_key]>=times[-1]-2)>.7)

elif args.profile == 'double_pendulum':
    require('potential','kinetic','energy')
    scale=max(1.,max(abs(r['energy']) for r in rows))
    drift=max(abs(r['energy']-rows[0]['energy']) for r in rows)/scale
    check('Energy accounting',all(abs(r['energy']-r['potential']-r['kinetic'])<1e-8 for r in rows))
    check('Relative energy drift <= 0.1%',drift<=.001,f'{drift:.6g}')
elif args.profile == 'robot_arm':
    require('q1','q2','tip_x','tip_y','tip_z')
    err=max(math.sqrt((r['tip_x']-.4*math.cos(r['q1'])-.3*math.cos(r['q1']+r['q2']))**2+(r['tip_y']-.4*math.sin(r['q1'])-.3*math.sin(r['q1']+r['q2']))**2+(r['tip_z']-.65)**2) for r in rows)
    check('Analytical forward kinematics',err<=1e-8,f'max {err:.6g} m')
elif args.profile == 'inverse_kinematics':
    require('target_x','target_y','tip_x','tip_y','q1','q2')
    r=rows[-1]; error=math.hypot(r['target_x']-r['tip_x'],r['target_y']-r['tip_y'])
    check('Final Cartesian error <= 1 mm',error<=.001,f'{error:.6g} m')
    check('Joint limits',all(abs(r[k])<=2.800001 for r in rows for k in ('q1','q2')))
elif args.profile == 'trajectory_tracking':
    for j in (1,2):
        target,position,torque,error=[f'{k}{j}' for k in ('target','position','torque','error')]
        require(target,position,torque,error)
        errors=[r[target]-r[position] for r in rows]
        print(f'Joint {j} RMSE: {math.sqrt(statistics.mean(e*e for e in errors)):.6g} rad')
        check(f'Joint {j} error equation',max(abs(r[error]-e) for r,e in zip(rows,errors))<=1e-8)
        check(f'Joint {j} torque bounds',max(abs(r[torque]) for r in rows)<=20.000001)
        check(f'Joint {j} final tracking',abs(errors[-1])<=.01)
elif args.profile == 'gripper':
    require('target_force','contact_force','command','contacts')
    check('Touch force nonnegative',min(r['contact_force'] for r in rows)>=-1e-8)
    check('Contact observed',any(r['contact_force']>.05 for r in rows))
    check('Command within bounds',all(0<=r['command']<=10.000001 for r in rows))
    tail=[r for r in rows if r[time_key]>=times[-1]-.5]
    mean=statistics.mean(r['contact_force'] for r in tail)
    check('Final half-second mean force within 0.5 N',abs(mean-rows[-1]['target_force'])<=.5,f'{mean:.4f} N')
elif args.profile == 'mobile_robot':
    require('x','y','yaw','left_speed','right_speed','linear_speed','yaw_rate')
    v=.06*(3+5)/2;w=.06*(5-3)/.32
    err=max(math.hypot(r['x']-v/w*math.sin(w*t),r['y']-v/w*(1-math.cos(w*t))) for t,r in zip(times,rows))
    check('Ideal circular odometry',err<=1e-8,f'max {err:.6g} m')
    check('Yaw integration',max(abs(r['yaw']-w*t) for t,r in zip(times,rows))<=1e-8)
    check('Wheel-speed mapping',all(abs(r['linear_speed']-v)<1e-8 and abs(r['yaw_rate']-w)<1e-8 for r in rows))
elif args.profile == 'quadruped':
    require('base_x','base_y','base_z','fallen','max_command')
    check('Torque limits',all(0<=r['max_command']<=12.000001 for r in rows))
    check('No detected fall over full trial',times[-1]>=4.99 and all(r['fallen']==0 and r['base_z']>=.18 for r in rows))
    print(f'Net planar displacement: {math.hypot(rows[-1]["base_x"]-rows[0]["base_x"],rows[-1]["base_y"]-rows[0]["base_y"]):.4f} m (not a walking-success test)')
elif args.profile == 'humanoid':
    require('hand_error','max_torque','hand_x','hand_z','target_x','target_z')
    check('Torque limits',all(0<=r['max_torque']<=35.000001 for r in rows))
    check('Hand error calculation',max(abs(r['hand_error']-math.hypot(r['hand_x']-r['target_x'],r['hand_z']-r['target_z'])) for r in rows)<=1e-8)
    check('Final hand error improved',rows[-1]['hand_error']<rows[0]['hand_error'],f'{rows[-1]["hand_error"]:.5f} m')
    print('Supported-body experiment; balance is not assessed.')
elif args.profile == 'mpc':
    require('target','position','velocity','force','predicted_cost')
    check('Discrete force bounds',all(min(abs(r['force']-f) for f in (-4,-2,0,2,4))<=1e-8 for r in rows))
    check('Nonnegative predicted cost',all(r['predicted_cost']>=0 for r in rows))
    check('Final position within 0.05 m',abs(rows[-1]['target']-rows[-1]['position'])<=.05)
    check('Final speed within 0.1 m/s',abs(rows[-1]['velocity'])<=.1)
else:
    print('Generic profile checks data integrity only; add a physics profile for the new model.')
print('RESULT: ' + ('ALL TESTS PASSED' if all(checks) else 'SOME TESTS FAILED'))
sys.exit(0 if all(checks) else 1)
