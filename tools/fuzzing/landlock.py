"""Forbid this process, and everything it starts, to write outside one folder (Linux Landlock).

The fuzzer runs random code on a real machine. This is what keeps the
machine's files safe: the kernel itself refuses to create, change or delete
anything outside the game's temporary folder.
"""

import ctypes
import os

CREATE_RULESET, ADD_RULE, RESTRICT_SELF = 444, 445, 446
PR_SET_NO_NEW_PRIVS = 38
PATH_BENEATH = 1
WRITE_FILE = 1 << 1
TRUNCATE = 1 << 14
# Writing, removing and making every kind of entry.
WRITE_V1 = WRITE_FILE
for bit in range(4, 13):
    WRITE_V1 = WRITE_V1 | (1 << bit)


class PathRule(ctypes.Structure):
    """struct landlock_path_beneath_attr."""

    _pack_ = 1
    _layout_ = "ms"
    _fields_ = [("allowed", ctypes.c_uint64), ("parent_fd", ctypes.c_int32)]


def abi_version():
    """Return the Landlock version of this kernel, or 0 if there is none."""
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        return max(0, libc.syscall(CREATE_RULESET, None, 0, 1))
    except (OSError, AttributeError, TypeError):  # TypeError: Windows
        return 0


def restrict_writes(folder):
    """Allow writing only under `folder` (and to devices such as the terminal).

    Raises OSError if the kernel cannot do it: the caller must then not go on.
    """
    version = abi_version()
    if version < 1:
        raise OSError("this kernel has no Landlock")
    libc = ctypes.CDLL(None, use_errno=True)
    access = WRITE_V1
    if version >= 3:
        access = access | TRUNCATE | (1 << 13)
    handled = ctypes.c_uint64(access)
    ruleset = libc.syscall(CREATE_RULESET, ctypes.byref(handled), ctypes.sizeof(handled), 0)
    if ruleset < 0:
        raise OSError(ctypes.get_errno(), "landlock_create_ruleset failed")
    rules = [(str(folder), access), ("/dev", access & (WRITE_FILE | TRUNCATE))]
    for path, allowed in rules:
        descriptor = os.open(path, os.O_PATH)
        rule = PathRule(allowed, descriptor)
        if libc.syscall(ADD_RULE, ruleset, PATH_BENEATH, ctypes.byref(rule), 0) != 0:
            raise OSError(ctypes.get_errno(), f"landlock_add_rule failed for {path}")
        os.close(descriptor)
    libc.prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0)
    if libc.syscall(RESTRICT_SELF, ruleset, 0) != 0:
        raise OSError(ctypes.get_errno(), "landlock_restrict_self failed")
    os.close(ruleset)
