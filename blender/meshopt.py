# The few functions of meshoptimizer (https://github.com/zeux/meshoptimizer, MIT licence) that slim.py needs.
# tools/setup.sh builds the library; TL_S is where it lands.
import ctypes as C, os
import numpy as np

_L = C.CDLL(os.path.join(os.environ.get("TL_S", "/tmp/claude-0/s/398655380597/scratchpad"), "mopt", "libmeshopt.so"))
_Z, _P, _F, _U = C.c_size_t, C.c_void_p, C.c_float, C.c_uint
_L.meshopt_simplifyWithAttributes.restype = _Z
_L.meshopt_simplifyWithAttributes.argtypes = [_P, _P, _Z, _P, _Z, _Z, _P, _Z, _P, _Z, _P, _Z, _F, _U, _P]
_L.meshopt_simplifyPrune.restype = _Z
_L.meshopt_simplifyPrune.argtypes = [_P, _P, _Z, _P, _Z, _Z, _F]
_L.meshopt_optimizeVertexCache.argtypes = [_P, _P, _Z, _Z]
_L.meshopt_optimizeVertexFetchRemap.restype = _Z
_L.meshopt_optimizeVertexFetchRemap.argtypes = [_P, _P, _Z, _Z]
ERROR_ABSOLUTE, PERMISSIVE = 4, 32


def simplify(ix, pos, attrs, weights, error, options=ERROR_ABSOLUTE | PERMISSIVE):
	# fewer faces, none of them more than "error" metres from where the surface was. Returns (indices, error reached)
	ix = np.ascontiguousarray(ix, np.uint32).reshape(-1)
	pos = np.ascontiguousarray(pos, np.float32)
	attrs = np.ascontiguousarray(attrs, np.float32)
	weights = np.asarray(weights, np.float32)
	out = np.zeros(len(ix), np.uint32)
	got = C.c_float(0.0)
	n = _L.meshopt_simplifyWithAttributes(out.ctypes.data, ix.ctypes.data, len(ix), pos.ctypes.data, len(pos), 12, attrs.ctypes.data, attrs.shape[1] * 4,
		weights.ctypes.data, len(weights), None, 0, error, options, C.addressof(got))
	return out[:n], got.value


def without_crumbs(ix, pos, size):
	# the same faces, but without the loose bits that are smaller than "size" metres
	ix = np.ascontiguousarray(ix, np.uint32).reshape(-1)
	pos = np.ascontiguousarray(pos, np.float32)
	out = np.zeros(len(ix), np.uint32)
	n = _L.meshopt_simplifyPrune(out.ctypes.data, ix.ctypes.data, len(ix), pos.ctypes.data, len(pos), 12, size / max(1e-6, float(np.ptp(pos, axis=0).max())))
	return out[:n]


def cache_order(ix, n):
	ix = np.ascontiguousarray(ix, np.uint32).reshape(-1)
	out = np.zeros(len(ix), np.uint32)
	_L.meshopt_optimizeVertexCache(out.ctypes.data, ix.ctypes.data, len(ix), n)
	return out


def fetch_remap(ix, n):
	# where each point goes so that points are stored in the order they are used; the number of points used
	ix = np.ascontiguousarray(ix, np.uint32).reshape(-1)
	out = np.zeros(n, np.uint32)
	return out, _L.meshopt_optimizeVertexFetchRemap(out.ctypes.data, ix.ctypes.data, len(ix), n)
