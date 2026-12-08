###############################################################################
#
# Copyright (c) typedef int GmbH. Licensed under MIT.
#
###############################################################################
"""Verify that zLMDB is usable without NumPy installed (crossbario/zlmdb#224).

NumPy is an optional dependency: it is only required for the datetime64
timestamp ORM types (the ``Map*Timestamp*`` classes). Plain LMDB and all
non-timestamp ORM types must work without it, and using a timestamp type
without NumPy must raise a clear ``NumpyRequiredForThisFeature`` rather than an
opaque ``NameError``.

The check runs in a child interpreter where NumPy is made un-findable (by
wrapping ``importlib.machinery.PathFinder.find_spec``), so both a plain
``import numpy`` and the vendored flatbuffers ``import_numpy()`` behave exactly
as on a NumPy-free interpreter. It is therefore meaningful even though the test
environment itself has NumPy installed.
"""

import subprocess
import sys
import textwrap


def test_zlmdb_usable_without_numpy():
    code = textwrap.dedent(
        """
        import importlib.machinery as _machinery

        # Make NumPy un-findable, exactly as if it were not installed: both a
        # plain `import numpy` and the vendored flatbuffers `import_numpy()`
        # (which probes PathFinder.find_spec) then behave as on a NumPy-free
        # interpreter.
        _orig_find_spec = _machinery.PathFinder.find_spec

        def _no_numpy(name, path=None, target=None):
            if name.split(".")[0] == "numpy":
                return None
            return _orig_find_spec(name, path, target)

        _machinery.PathFinder.find_spec = _no_numpy

        import zlmdb
        from zlmdb._types import HAS_NUMPY, np
        from zlmdb.flatbuffers.compat import NumpyRequiredForThisFeature

        # zLMDB imported fine, and detected the absence of NumPy.
        assert HAS_NUMPY is False, HAS_NUMPY

        # Non-timestamp ORM types are available without NumPy.
        assert zlmdb.MapStringString is not None
        assert zlmdb.MapOidCbor is not None

        # Timestamp support is feature-gated: a clear error, not a NameError.
        try:
            np.datetime64
        except NumpyRequiredForThisFeature:
            pass
        else:
            raise AssertionError("expected NumpyRequiredForThisFeature")

        print("OK-NO-NUMPY")
        """
    )
    res = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, "child failed:\n" + res.stdout + res.stderr
    assert "OK-NO-NUMPY" in res.stdout, res.stdout
