import sys, os, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
import critter
from critter import *

# Origin = between the feet on the ground, front (towards the camera when walking at it) = -Y.


def sidle(name):
	"""how far round from the way it goes this one's face is turned: the game's own number (scripts/units/puppet.gd)"""
	src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "units", "puppet.gd")).read()
	return float(dict(re.findall(r'"(\w+)": ([\d.]+)', re.search(r"const SIDLE := \{(.*?)\}", src)[1])).get(name, 0.0))


def feet(legs, body, step=0.0, lift=0.0, way=(0, -1), stand=0.55):
	"""legs in alternating pairs whose feet stay where they were put down: each is pushed straight back, away from the way it goes, and carried
	forward again through the air. body = how the body moves meanwhile, so that it can rock on feet that do not. step and lift in degrees of a
	leg's reach; without them everything stands still"""
	out_, count = {}, {-1: 0, 1: 0}
	way = Vector((way[0], way[1], 0.0)).normalized()
	for leg_ in legs:
		ln = leg_[0] if isinstance(leg_, tuple) else leg_
		ob = kit.P(ln).obj
		# with whatever is jointed on below it
		vs = [v.co.copy() for v in ob.data.vertices] + [v.co + c.location for c in ob.children if c.type == "MESH" for v in c.data.vertices]
		side = 1 if ob.location.x > 0 else -1
		off = 0.5 * ((count[side] + (side > 0)) % 2)
		count[side] += 1
		low = min(v.z for v in vs)
		tip = [v for v in vs if v.z < low + 0.05 * (max(v.z for v in vs) - low)]
		tip = sum(tip, Vector()) / len(tip)
		hip = ob.location.copy()
		out = Vector((tip.x, tip.y, 0.0)).normalized()
		tall, across = max(0.05, -tip.z), Vector((-out.y, out.x, 0.0))
		reach = max(Vector((tip.x, tip.y)).length, 0.5 * tall)
		def fn(ph, off=off, tip=tip, hip=hip, out=out, reach=reach, tall=tall, across=across):
			p = (ph + off) % 1.0
			if p < stand:
				s, up = 1.0 - 2.0 * p / stand, 0.0
			else:
				q = (p - stand) / (1.0 - stand)
				s, up = -math.cos(math.pi * q), math.sin(math.pi * q)
			d = way * s * reach * math.radians(step)
			h = up * reach * math.radians(lift) * 0.55
			turn = Matrix.Rotation(d.dot(across) / reach, 3, "Z") @ Matrix.Rotation(-d.dot(out) / tall * 0.35 - h / reach, 3, across)
			lo, ro, _sc = body(ph)
			back = Euler([math.radians(a) for a in (ro or (0, 0, 0))]).to_matrix().inverted()
			turn = back @ turn
			at = back @ (hip + tip + d + Vector((0, 0, h)) - Vector(lo or (0, 0, 0))) - turn @ tip - hip
			return (tuple(at), tuple(math.degrees(a) for a in turn.to_euler("XYZ")), None)
		out_[ln] = fn
	return out_


def gaits(name, legs, walk, body, step, lift):
	"""the walk of something with a face turned away from the way it goes needs doing twice: once for each side it can turn it to"""
	off = sidle(name)
	acts = {"walk": {**walk, **feet(legs, body, step, lift, (-math.sin(off), -math.cos(off)))}}
	if off:
		acts["walk_b"] = {**walk, **feet(legs, body, step, lift, (math.sin(off), -math.cos(off)))}
	return acts


def crab_walk_spec(name, legs, claws, body="body", bob=0.04, step=14, lift=16, extra=None):
	"""walk + idle for any crab: legs in alternating pairs, body bobbing, claws swaying and snapping"""
	walk, idle = {}, {}
	walk[body] = lambda ph: ((0, 0, abs(S(ph * 2, bob))), (S(ph * 2, 2.5), S(ph, 3), 0), None)
	idle[body] = lambda ph: ((0, 0, S(ph, bob * 0.4)), (S(ph, 1.2), 0, 0), None)
	idle.update(feet(legs, idle[body]))
	for cn, side in claws:
		walk[cn] = lambda ph, side=side: (None, (S(ph, 8, 0.25 * side), 0, S(ph, 6) * side), None)
		idle[cn] = lambda ph, side=side: (None, (S(ph, 10, 0.1 * side), 0, S(ph, 4) * side), None)
		walk[cn + "_f"] = lambda ph: (None, (max(0, S(ph * 2, 22)), 0, 0), None)
		idle[cn + "_f"] = lambda ph: (None, (max(0, S(ph * 2, 26)), 0, 0), None)
	spec = {k: (16, w) for k, w in gaits(name, legs, walk, walk[body], step, lift).items()}
	spec["idle"] = (40, idle)
	if extra:
		spec.update(extra)
	return spec
