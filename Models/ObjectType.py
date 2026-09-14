class ObjectType:
    """Logical data representation/state used as a node in the transformation graph."""

    def __init__(self, name: str, description: str = "", id: int = None):
        if not name or not isinstance(name, str):
            raise ValueError("ObjectType name must be a non-empty string")

        self.id = id
        self._name = name.strip()
        self._description = description.strip() if description else ""

    @property
    def name(self):
        return self._name

    @property
    def description(self):
        return self._description

    def __repr__(self):
        return f"ObjectType(name='{self.name}', description='{self.description}')"

    def __eq__(self, other):
        if not isinstance(other, ObjectType):
            return False
        return self.name == other.name

    def __hash__(self):
        return hash(self.name)

    def __str__(self):
        return self.name
