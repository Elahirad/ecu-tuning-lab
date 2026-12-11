"""Where everything lives. Import this instead of writing a path."""
import os
TOOLS = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(TOOLS)
BINS = os.path.join(os.path.dirname(ROOT), 'bins')
NEW_BIN = os.path.join(BINS, 'KESENS_207_2001BA0095.bin')           # the file every address refers to
OLD_BIN = os.path.join(BINS, 'KESENS_207_2001B30083.bin')
MAPPACK = os.path.join(BINS, 'Mappack_KESENS_207_2001BA0095.kp')
