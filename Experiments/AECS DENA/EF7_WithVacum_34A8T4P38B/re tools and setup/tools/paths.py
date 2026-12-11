"""Where everything lives. Import this instead of writing a path."""
import os
TOOLS = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(TOOLS)
BINS = os.path.join(os.path.dirname(ROOT), 'bins'); OUT = os.path.join(ROOT, 'out')
AUTO = os.path.join(BINS, 'AECS_EF7_WithVacum_34A8T4P38B.bin')      # the file every address refers to
MANUAL = os.path.join(BINS, 'AECS_Turbo_MT6_IK01412680.bin')
MAPPACK = os.path.join(BINS, 'Mappack_AECS_EF7_WithVacum_34A8T4P38B.kp')
out = lambda name: os.path.join(OUT, name)
