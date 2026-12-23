"""Denoise float images with the Open Image Denoise library that ships inside bpy."""
import ctypes as C, glob, numpy as np, os
_L = sorted(glob.glob('/usr/local/lib/python3.13/dist-packages/bpy/lib/libOpenImageDenoise.so.2*'))[0]
import bpy  # loads the sibling libraries
lib = C.CDLL(_L)
lib.oidnNewDevice.restype = C.c_void_p
lib.oidnNewFilter.restype = C.c_void_p
lib.oidnNewFilter.argtypes = [C.c_void_p, C.c_char_p]
lib.oidnCommitDevice.argtypes = [C.c_void_p]
lib.oidnSetSharedFilterImage.argtypes = [C.c_void_p, C.c_char_p, C.c_void_p, C.c_int, C.c_size_t, C.c_size_t, C.c_size_t, C.c_size_t, C.c_size_t]
lib.oidnSetFilterBool.argtypes = [C.c_void_p, C.c_char_p, C.c_bool]
lib.oidnCommitFilter.argtypes = [C.c_void_p]
lib.oidnExecuteFilter.argtypes = [C.c_void_p]
lib.oidnReleaseFilter.argtypes = [C.c_void_p]
lib.oidnGetDeviceError.argtypes = [C.c_void_p, C.POINTER(C.c_char_p)]
_dev = None


def denoise(col, alb=None, nrm=None):
    global _dev
    if _dev is None:
        _dev = lib.oidnNewDevice(1)
        lib.oidnCommitDevice(_dev)
    h, w = col.shape[:2]
    c = np.ascontiguousarray(col[..., :3], np.float32).copy()
    o = np.zeros_like(c)
    f = lib.oidnNewFilter(_dev, b'RT')
    keep = [c, o]
    def im(n, a):
        lib.oidnSetSharedFilterImage(f, n, a.ctypes.data_as(C.c_void_p), 3, w, h, 0, 0, 0)
    im(b'color', c)
    if alb is not None:
        a = np.ascontiguousarray(np.clip(alb[..., :3], 0, 1), np.float32).copy()
        keep.append(a)
        im(b'albedo', a)
        if nrm is not None:
            n = np.ascontiguousarray(nrm[..., :3], np.float32).copy()
            keep.append(n)
            im(b'normal', n)
    im(b'output', o)
    lib.oidnSetFilterBool(f, b'hdr', True)
    lib.oidnCommitFilter(f)
    lib.oidnExecuteFilter(f)
    e = C.c_char_p()
    if lib.oidnGetDeviceError(_dev, C.byref(e)):
        raise RuntimeError(e.value)
    lib.oidnReleaseFilter(f)
    return o
