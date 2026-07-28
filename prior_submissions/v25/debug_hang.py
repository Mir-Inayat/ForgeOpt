import faulthandler
import threading
import sys
import os

faulthandler.enable()

def dump_trace():
    print("DUMPING TRACE", file=sys.stderr)
    faulthandler.dump_traceback(file=sys.stderr)
    os._exit(1)

t = threading.Timer(4.0, dump_trace)
t.start()

# Load main module and execute
import main
sys.argv = ['main.py', '--problem', '../../train/prob_6.json', '--seed', '13', '--time-limit', '5.0']
main.main()
t.cancel()
