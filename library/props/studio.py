"""key(object, frame, location=...) sets values and keeps them on that frame."""


def key(o, f, **values):
    for k, v in values.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)
