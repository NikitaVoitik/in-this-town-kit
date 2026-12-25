"""Small reusable EEVEE effects. Keyed geometry, shader masks and linked low-poly particles."""

from library.props.studio import key


def dissolve(m):
    """Wrap an actor's material output in a rising, broken gold edge."""
    nt = m.node_tree
    n = nt.nodes
    link = nt.links.new
    out = n["Material Output"]
    old = out.inputs[0].links[0].from_socket
    co = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    link(co.outputs["Generated"], sep.inputs[0])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 10
    noise.inputs["Detail"].default_value = 2
    link(co.outputs["Generated"], noise.inputs[0])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY_ADD"
    link(noise.outputs[0], mul.inputs[0])
    mul.inputs[1].default_value = 0.31
    link(sep.outputs[2], mul.inputs[2])
    light = n.new("ShaderNodeEmission")
    light.inputs[0].default_value = (1, 0.36, 0.025, 1)
    light.inputs[1].default_value = 7
    for i, shader in enumerate([light, n.new("ShaderNodeBsdfTransparent")]):
        cut = n.new("ShaderNodeMath")
        cut.operation = "LESS_THAN"
        link(mul.outputs[0], cut.inputs[0])
        for frame, value in [(4, -0.14), (31, 1.5)]:
            key(cut.inputs[1], frame, default_value=value - 0.1 * i)
        mix = n.new("ShaderNodeMixShader")
        link(cut.outputs[0], mix.inputs[0])
        link(old, mix.inputs[1])
        link(shader.outputs[0], mix.inputs[2])
        old = mix.outputs[0]
    link(old, out.inputs[0])
