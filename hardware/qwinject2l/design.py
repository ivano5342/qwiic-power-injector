"""2-layer build of the qwinject circuit (layer-count reuse test): same parts and nets.

    python scripts/gen_schematic.py hardware/qwinject2l/design.py
"""
import os

_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "qwinject", "design.py")
with open(_src, encoding="utf-8") as _f:
    exec(compile(_f.read(), _src, "exec"))
NAME = "qwinject2l"
TITLE = "Qwiic power injector, 2-layer (script reuse test)"
