"""What I measured on open-access videos of living octopuses. Ratios and times are measured; millimetres that hang on an estimated body weight are labelled estimated."""
import json
from common import C, M, NF, S
W = "/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/"
AM = "wild Octopus vulgaris, 100 to 150 g by the authors' estimate (mantle length 6.1 to 7.0 cm by the weight formula), Capri, 5 m deep, jetting backward in open water"
V = "amodio2021"
W1 = "supplementary video 1 (30 pictures per second), 7.4 to 10.0 s"
HOW = "twelve skin spots on the mantle followed from picture to picture, one affine map per picture fitted to them (misfit 0.75 pixels); checked by eye on 15 pictures and against outline widths read by eye"

cyc = json.load(open(W + "amodio_cycle.json"))
JETTAB = [[0, 1.000, 1.000, .67], [.05, .992, 1.008, .71], [.10, .976, 1.011, .75], [.15, .960, 1.011, .81], [.20, .945, 1.010, .89], [.25, .931, 1.010, .98], [.30, .918, 1.010, 1.10], [.35, .904, 1.011, 1.20], [.40, .891, 1.012, 1.27], [.45, .877, 1.011, 1.31], [.50, .865, 1.011, 1.33], [.55, .854, 1.010, 1.32], [.60, .845, 1.009, 1.30], [.65, .838, 1.007, 1.23], [.70, .840, 1.006, 1.12], [.75, .858, 1.002, .98], [.80, .892, .996, .86], [.85, .933, .992, .77], [.90, .970, .992, .71], [.95, .994, .995, .70], [1.0, 1.000, 1.000, .73]]

M("oct_jet_periods", "time from one widest moment of the mantle to the next, three jets in a row", [0.90, 0.62, 0.80], "s (mean 0.77 s = 1.3 jets per second)", AM, V, W1, "measured", HOW, "the first jet cycle of a living octopus measured for this project; the printed papers give only speeds")
M("oct_jet_contract", "duration of the contraction (widest to narrowest), three jets", [0.63, 0.41, 0.44], "s", AM, V, W1, "measured", HOW)
M("oct_jet_refill", "duration of refilling (narrowest to widest), three jets", [0.27, 0.21, 0.37], "s", AM, V, W1, "measured", HOW)
M("oct_jet_contract_share", "share of the cycle in which the mantle narrows, three jets and mean", [0.70, 0.66, 0.54, 0.63], "share of the cycle", AM, V, W1, "measured", HOW, "slow squeeze, quick spring back: the opposite of the 'one third contraction' that is quoted for escape jets")
M("oct_jet_width_drop", "loss of visible mantle width in each jet", [-19.4, -9.1, -11.9], "% of the widest width (mean -13)", AM, V, W1, "measured", HOW, "outline widths read by eye on the same pictures give -15, -5 and -10 %: the skin spots give the order of size, +/- 5 points")
M("oct_jet_length_gain", "gain of mantle length while the width is lost", [1.6, 2.3, 4.7], "%", AM, V, W1, "measured", HOW, "the mantle works like a tube: only its girth changes")
M("oct_jet_speed", "speed over the ground: the highest of three jets and the lows between them", [[2.13, 2.83, 3.05], [0.79, 1.19, 1.80, 1.08]], "mantle lengths/s", AM, V, W1, "measured", "bottom stones followed against the animal, mantle length read in the same pictures", "a lower bound: the stones lie farther from the camera than the animal (5 to 15 %)")
M("oct_jet_speed_mean", "mean speed through the three jets", 1.94, "mantle lengths/s", AM, V, W1, "measured", "as above", "about 0.12 to 0.135 m/s with the estimated mantle length")
M("oct_jet_speed_mean_ms", "the same in metres", [0.12, 0.135], "m/s", AM, V, W1, "estimated", "1.94 mantle lengths/s x 6.1 to 7.0 cm; the mantle length comes from the authors' weight estimate and W = 0.452 x ML^2.989")
M("oct_jet_way", "way covered in one jet cycle", 1.5, "mantle lengths", AM, V, W1, "measured", "mean speed x mean period")
M("oct_jet_peak_time", "time by which the highest speed comes before the narrowest moment", [0.05, 0.10], "s", AM, V, W1, "measured", "same tracks", "so the animal is fastest late in the squeeze and slowest when the mantle is full")
M("oct_jet_cycle_table", "mean jet cycle: phase (0 = mantle widest), mantle width, mantle length, speed over ground as a share of the mean speed", JETTAB, "share of the value at phase 0; speed as a share of the mean", AM, V, W1, "measured", HOW + "; three cycles stretched to the same length and averaged", "each jet is measured against the straight line between the widest moments before and after it; the mantle grew wider from jet to jet, so the table falls to 0.84 (single jets 0.80 to 0.88) although the loss against the moment before is 9 to 19 %, mean 13 %. Raw table: work/amodio_cycle.json")

BC = "wild Octopus vulgaris of about 1600 g by the authors' estimate (mantle length about 15 cm by the weight formula), sandy bottom, 2 m deep"
B = "bluecrab2025"
M("crab_refill", "time the inhalant opening beside the head stands open between two jets", 0.75, "s", BC, B, "supplementary video S2, 13.45 to 14.2 s", "measured", "dark opening followed picture by picture", "one jet only; larger animal, slower breath")
M("crab_launch", "time from lying as a rosette to trailing arms", 1.0, "s", BC, B, "supplementary video S2, 11.1 to 12.3 s", "measured", "looked at 10 pictures per second", "the arms unroll, spread, then are drawn together behind the body")
M("crab_fan", "angle between the outermost arms seen from behind, at 12.8, 13.2, 13.6, 13.8, 14.0, 14.2, 14.6, 15.8 and 16.1 s", [8, 8, 21, 26, 23, 24, 30, 13, 15], "degrees in the picture", BC, B, "supplementary video S2", "measured", "lines drawn along the outermost arms; the view is oblique, perspective not corrected", "narrow while the mantle squeezes, wide while it refills and coasts")
M("crab_trail_dirs", "direction of each trailing arm (first to last visible point) against the axis of the arm bundle", [-6, -3, 4, 7, 4, 5, 6, 6], "degrees in the picture, arms from left to right", BC, B, "supplementary video S2, 15.75 s", "measured", "arm lines digitised, see outline trail_arm_*")
M("crab_trail_turn", "sum of all bends along each trailing arm", [13, 14, 32, 49, 15, 12, 7, 19], "degrees in the picture, arms from left to right", BC, B, "supplementary video S2, 15.75 s", "measured", "from the digitised lines", "so a trailing arm is nearly straight: 7 to 49 degrees in all, most of it in the outer half")
M("crab_rosette", "width of the resting animal with its folded arms, from above, over the width of its mantle", [2.0, 2.1], "ratio", "the 1600 g and the 1250 g animal", B, "supplementary videos S2 (9.5 s) and S1", "measured", "292 and 148 pixels in S2")
S("trailing arms", "Behind a jetting Octopus vulgaris the arms hang in two loose bundles, left and right, with the web folded between them; the tips are free, S-bends are gentle, and one or two tips are hooked", "video looked at 12.3 to 16.3 s", B, "measured")
S("trailing arms", "The fan of arms opens while the mantle refills and closes when the jet starts", "angles between the outermost arms, 8 to 15 degrees in the squeeze, 21 to 30 degrees in refilling and coasting", B, "measured")
S("ink", "Ink leaves the funnel during a squeeze of the mantle, one cloud, about 2.5 s after the launch", "video, 14.75 s", B, "measured")
S("defence posture while swimming", "One Octopus vulgaris jets backward for three strokes with the head raised, the front pair of arms lifted in an S with coiled tips and the other arms tucked and coiled, mantle end drawn to a point", "video looked at", V, "measured")

PO = "Octopus laqueus, small, 22 C, in a pot"
P = "pophale2023"
M("breath_awake_period", "time from one full mantle to the next, awake at rest", [0.97, 0.97, 1.13], "s (about 58 breaths per minute)", PO, P, "supplementary video 2, 10.4 to 13.5 s", "measured", "skin patch on the mantle followed, linear size; checked on enlarged pictures", "just after moving; quiet breathing is slower")
M("breath_awake_fill", "duration of filling and of emptying", [[0.30, 0.37, 0.40, 0.40], [0.60, 0.57, 0.73, 0.87]], "s", PO, P, "supplementary video 2", "measured", "as above", "filling takes 35 to 40 % of a breath")
M("breath_awake_size", "growth of the linear size of the mantle skin in filling and loss in emptying", [[13.7, 12.2, 6.5, 5.2], [-7.5, -5.2, -9.1, -8.1]], "%", PO, P, "supplementary video 2", "measured", "as above")
M("breath_gape", "gape of the mantle opening beside the head at the start of filling", 3, "mm, against 0 when full", PO, P, "supplementary video 2, 11.0 and 11.4 s", "measured", "30 pixels at 102 pixels per cm; see the conflict about the scale bar", "about 0.12 of the mantle width")
M("breath_asleep_period", "time between breaths asleep", [1.1, 2.4], "s (range; median 1.2 to 1.3 over 60 s)", PO, P, "supplementary video 1", "measured", "as above", "about 40 to 48 per minute")
M("breath_asleep_size", "change of the linear size of the mantle skin in one breath asleep", [3, 4], "%", PO, P, "supplementary video 1", "measured", "as above", "the top of the mantle falls 0.8 to 2.2 mm, 4 to 11 % of its depth")
M("rest_eye_above_mantle", "height of the pupil above the highest point of the mantle, awake at rest", 0.28, "x mantle width", PO, P, "supplementary video 2, 11.4 s", "measured", "outline awake_*")
M("rest_eye_above_arms", "height of the pupil above the arms the animal sits on, at least", 1.25, "x mantle width", PO, P, "supplementary video 2, 11.4 s", "measured", "outline awake_*", "the arms leave the picture: a lower bound")
M("sleep_tilt", "slope of the long axis of the mantle asleep, head end lower", 11, "degrees", PO, P, "supplementary video 1, 3.16 s", "measured", "outline asleep_*")
S("rest awake", "Awake and alert the head stands up as the highest point with the pupil a level bar, and the mantle sags behind it as a soft ball", "video 2 looked at and outlined", P, "measured")
S("rest asleep", "Asleep the animal is pale, the mantle lies flat on the ground, the pupil is a slanted slit, and the arms lie folded along the body with the suckers outward", "video 1 looked at and outlined", P, "measured")
C("size of the small Octopus laqueus in the sleep study", "mantle length about 3 cm (text)", "57 mm from the mantle end to the eye by the scale bar printed in the video", "use only the ratios", "one of the two scales is wrong; I cannot tell which")

KE = "Octopus bimaculoides, 400 to 700 g, laboratory tank"
M("arm_swim_period", "time of one arm-swimming stroke (open and close) in mid-water", [1.8, 2.0], "s", KE, "kennedy2020", "supplementary video 2, 37.75 to 43 s", "measured", "counted by eye on 8 pictures per second", "left and right arms slightly out of step, tips hooked")

# scaling to Keuppia
M("jet_time_scaling", "jet times of a Keuppia with an 11.2 cm mantle: refill, contraction, whole cycle", [0.5, 0.85, 1.35], "s (defensible 1.0 to 1.8 s for the cycle)", "Keuppia levante, adult", "amodio2021 and bluecrab2025", "computed", "estimated", "refill 0.28 s at 6.5 cm and 0.75 s at 15.4 cm mantle length: time grows with length to the power 1.1; the share of the contraction (0.63) is kept", "two animals only; squids agree in direction (5 jets/s at 1 mm, 2.7 at 10 mm, 1.5 at 100 mm, read off Fig. 3A of gemmell2021)")
M("squid_jet_rate_size", "jets per second against mantle length", [[1, 5.0], [10, 2.7], [100, 1.5], [1000, 0.8]], "mm, 1/s", "squids of several species", "gemmell2021", "Fig. 3A (redrawn there from Staaf et al. 2014)", "estimated", "read off the plotted line by eye")
M("squid_hyperinflation", "widening of the mantle above rest before a strong jet, and the gain of cavity volume", [10, 22], "% diameter, % volume", "squid", "gemmell2021", "text, citing Gosline & DeMont 1985", "measured", note="second-hand")
M("cuttle_hatch_cycle", "share of contraction, contraction time, refill time of young cuttlefish", [0.52, 0.44, 0.39], "share, s, s", "Sepia officinalis, hatchlings and juveniles, 15 C", "gladman_askew2023", "Results", "measured")
