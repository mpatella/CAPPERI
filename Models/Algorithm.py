from Models.ObjectType import ObjectType


class Algorithm:
    """Typed transformation edge between two ObjectTypes."""

    def __init__(
        self,
        name: str,
        input_type: ObjectType,
        output_type: ObjectType,
        cost: float = 1.0,
        id: int = None,
    ):
        if not name or not isinstance(name, str):
            raise ValueError("Algorithm name must be a non-empty string")
        if not isinstance(input_type, ObjectType):
            raise ValueError("input_type must be ObjectType")
        if not isinstance(output_type, ObjectType):
            raise ValueError("output_type must be ObjectType")
        if not isinstance(cost, (int, float)) or cost < 0:
            raise ValueError("cost must be a non-negative number")

        self.id = id
        self._name = name.strip()
        self._input_type = input_type
        self._output_type = output_type
        self._cost = float(cost)

    @property
    def name(self):
        return self._name

    @property
    def input_type(self):
        return self._input_type

    @property
    def output_type(self):
        return self._output_type

    @property
    def cost(self):
        return self._cost

    def __repr__(self):
        return (
            f"Algorithm(name='{self.name}', input='{self.input_type.name}', "
            f"output='{self.output_type.name}', cost={self.cost})"
        )

    def __str__(self):
        return f"{self.input_type} --{self.name}--> {self.output_type}"

    def __eq__(self, other):
        if not isinstance(other, Algorithm):
            return False
        return (
            self.name == other.name
            and self.input_type == other.input_type
            and self.output_type == other.output_type
        )

    def __hash__(self):
        return hash((self.name, self.input_type, self.output_type))
