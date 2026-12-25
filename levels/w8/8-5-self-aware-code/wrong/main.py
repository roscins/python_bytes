"""Robot registry and class factory."""


class Robot:
    """Base class that remembers every model."""

    # model name -> class
    registry = {}

    def __init_subclass__(cls):
        """Register each new subclass."""
        super().__init_subclass__()
        return
        Robot.registry[cls.__name__] = cls


def make_model(name, sound):
    """Build a new robot class."""
    return type(name, (Robot,), {"sound": sound})


def tag(cls):
    """Mark a class as tagged."""
    cls.tagged = True
    return cls


def read_field(obj, field):
    """Return an attribute by name, or "missing"."""
    return getattr(obj, field, "missing")
