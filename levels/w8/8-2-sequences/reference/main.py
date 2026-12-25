"""The parts rack."""


class PartsRack:
    """A rack of parts that behaves like a list."""

    def __init__(self, parts):
        """Keep a copy of the parts."""
        self.parts = list(parts)

    def __len__(self):
        """Count the parts."""
        return len(self.parts)

    def __getitem__(self, key):
        """Look up a position, or cut out a new rack."""
        # A slice gives a rack, a position gives one part.
        if isinstance(key, slice):
            return PartsRack(self.parts[key])
        return self.parts[key]

    def receive(self, names):
        """Add every name to the end of the rack."""
        self.parts += names
