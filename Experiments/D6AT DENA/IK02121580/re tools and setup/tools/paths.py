"""Where everything lives. Import this instead of writing a path."""
import os
TOOLS = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(TOOLS)
BINS = os.path.join(os.path.dirname(ROOT), 'bins'); OUT = os.path.join(ROOT, 'out')
OLD, NEW = 'IK01301780', 'IK02121580'          # NEW is the file every address refers to
image = lambda n: os.path.join(BINS, 'DAE_D6AT_DENA_%s.bin' % n)
state = lambda n: os.path.join(OUT, 'state_%s.pkl' % n)
out = lambda name: os.path.join(OUT, name)
