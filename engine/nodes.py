"""Short hand for writing shader nodes as formulas."""


class Net:
    """Tiny helper: call for a math node, returns its output socket."""

    def __init__(self, nt):
        self.nt = nt

    def put(self, sock, v):
        if hasattr(v, "is_output"):
            self.nt.links.new(v, sock)
        elif v is not None:
            sock.default_value = v

    def n(self, kind, **kw):
        n = self.nt.nodes.new("ShaderNode" + kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def m(self, op, a, b=None, c=None, clamp=False):
        n = self.n("Math", operation=op, use_clamp=clamp)
        for s, v in zip(n.inputs, (a, b, c)):
            self.put(s, v)
        return n.outputs[0]

    def v(self, op, a, b=None, out=0, scale=None):
        n = self.n("VectorMath", operation=op)
        self.put(n.inputs[0], a)
        if b is not None:
            self.put(n.inputs[1], b)
        if scale is not None:
            self.put(n.inputs["Scale"], scale)
        return n.outputs[out]

    def step(self, x, a, b, lo=0.0, hi=1.0):
        n = self.n("MapRange", interpolation_type="SMOOTHSTEP")
        for s, v in zip(n.inputs, (x, a, b, lo, hi)):
            self.put(s, v)
        return n.outputs[0]

    def mix(self, t, a, b, mode="MIX", clamp=False):
        n = self.n("MixRGB", blend_type=mode, use_clamp=clamp)
        for s, v in zip(n.inputs, (t, a, b)):
            self.put(s, (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v)
        return n.outputs[0]

    def noise(self, p, scale, detail=5, rough=0.55, warp=0.0):
        n = self.n("TexNoise")
        self.put(n.inputs["Vector"], p)
        for k, v in dict(Scale=scale, Detail=detail, Roughness=rough, Distortion=warp).items():
            n.inputs[k].default_value = v
        return n.outputs[0]
