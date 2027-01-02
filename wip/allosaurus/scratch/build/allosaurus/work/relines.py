"""relines.py PKL: the course of the wrinkles drawn again after a change in ways.py, without a new layout of the scales."""
import pickle, sys
sys.path[:0] = ["/home/user/mesozoic-skins/allosaurus_fragilis/sculpt", "/home/user/mesozoic-skins/tools"]
import skin, ways
from sculptkit import creases
made = pickle.load(open(sys.argv[1], "rb"))
made.skin.way = ways.lines(made.places, made.share, made.f)
made.lines = creases.Lines(made.v, made.f, made.skin.way, skin.CELL["head"])
pickle.dump(made, open(sys.argv[1], "wb"))
