from Models.ObjectType import ObjectType
from Models.Algorithm import Algorithm


class PipelineStep:
    """One locally type-compatible transformation in a Pipeline."""

    def __init__(self, input_type: ObjectType, algorithm: Algorithm):
        if not isinstance(input_type, ObjectType):
            raise ValueError("input_type must be ObjectType")
        if not isinstance(algorithm, Algorithm):
            raise ValueError("algorithm must be Algorithm")
        if algorithm.input_type != input_type:
            raise ValueError("Algorithm is not compatible with input")

        self._input_type = input_type
        self._algorithm = algorithm
        self._output_type = algorithm.output_type

    @property
    def input_type(self):
        return self._input_type

    @property
    def algorithm(self):
        return self._algorithm

    @property
    def output_type(self):
        return self._output_type

    def __repr__(self):
        return f"\t{self.input_type.name} --[{self.algorithm.name}]--> {self.output_type.name}"


class Pipeline:
    """Ordered sequence of locally type-compatible PipelineSteps."""

    def __init__(self, start_type: ObjectType, id: int = None, name: str = None):
        if not isinstance(start_type, ObjectType):
            raise ValueError("start_type must be ObjectType")

        self.name = name
        self.id = id
        self._start_type = start_type
        self._steps = []

    @property
    def start_type(self):
        return self._start_type

    @property
    def steps(self):
        return self._steps

    def add_step(self, algorithm: Algorithm):
        """Append an Algorithm if its input matches the current ObjectType exactly."""
        if not isinstance(algorithm, Algorithm):
            raise ValueError("algorithm must be Algorithm")

        current_type = self.get_last_output()
        if algorithm.input_type != current_type:
            raise ValueError(
                f"Incompatible algorithm: expected {current_type.name}, "
                f"found {algorithm.input_type.name}"
            )

        self._steps.append(PipelineStep(current_type, algorithm))

    def get_total_cost(self):
        return sum(step.algorithm.cost for step in self._steps)

    def get_last_output(self):
        if not self._steps:
            return self.start_type
        return self._steps[-1].output_type

    def get_current_type(self):
        return self.get_last_output()

    def get_algorithms(self):
        return [step.algorithm for step in self._steps]

    def is_empty(self):
        return len(self._steps) == 0

    def __repr__(self):
        if not self._steps:
            return f"Empty pipeline from {self.start_type.name}"

        lines = [f"Start: {self.start_type.name}"]
        lines.extend(str(step) for step in self._steps)
        lines.append(f"End: {self.get_last_output().name}")
        lines.append(f"Total cost: {self.get_total_cost()}")
        return "\n".join(lines)
