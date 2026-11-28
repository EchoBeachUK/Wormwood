import sys, json; sys.path.insert(0,'/root/work/bot')
import route4
plan=route4.castle_plan([tuple(p) for p in json.load(open('/root/work/bot/plan.json'))])
P=route4.Player('/root/work/src2/wormwood.sna', verbose=False)
P.play(plan, sys.argv[1])
b=P.b
import pickle
exec(open(sys.argv[2]).read())
