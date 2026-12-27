"""pipcheck.py : SARA's bubble must be filled from the very first frame of every shot that has it (first two frames against pip.mp4)"""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
T = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/timing.json')); W = os.environ['LF_WORK']


def grab(p, crop, *lim):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', p, *lim, '-vf', f'crop=140:140:{crop},format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, 19600).astype(np.float32)


P = grab(f'{W}/pip.mp4', '46:46')


def f(n):
    a = grab(f'{W}/seg/{n:03d}.mp4', '90:792', '-frames:v', '2'); i = round(T['shots'][n]['pip'] % 22 * 30); near = P[max(0, i - 2):i + 4]
    return n, max(min(abs(x - y).mean() for y in near) for x in a)      # distance to the closest expected SARA picture


ids = [i for i, s in enumerate(T['shots']) if 'pip' in s]
with ThreadPoolExecutor(4) as ex: R = list(ex.map(f, ids))
bad = [(n, round(float(d), 1)) for n, d in R if d > 6]; print(len(R), 'bubbles, worst distance', round(float(max(d for _, d in R)), 1), '| PROBLEM empty first frame in:' if bad else '| all filled', bad or '')
