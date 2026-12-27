"""at.py n07:5 a1:2 ... -> absolute seconds"""
import json,os,sys
T=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/timing.json'));print(*[round(T['S'][a.split(':')[0]]+float(a.split(':')[1]),2) for a in sys.argv[1:]])
