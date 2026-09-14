from collections import defaultdict

from Models.Algorithm import Algorithm
from Models.ObjectType import ObjectType


class AlgorithmCatalog:
    """In-memory Algorithm catalog indexed by input and output ObjectType."""

    def __init__(self):
        self._algorithms = []
        self._algorithm_set = set()
        self._input_index = defaultdict(list)
        self._output_index = defaultdict(list)

    @property
    def algorithms(self):
        return self._algorithms

    def add_algorithm(self, algorithm: Algorithm):
        if not isinstance(algorithm, Algorithm):
            raise ValueError("algorithm must be an Algorithm")
        if algorithm in self._algorithm_set:
            return
        self._algorithms.append(algorithm)
        self._algorithm_set.add(algorithm)
        self._input_index[algorithm.input_type].append(algorithm)
        self._output_index[algorithm.output_type].append(algorithm)

    def get_by_input(self, object_type: ObjectType):
        if not isinstance(object_type, ObjectType):
            raise ValueError("object_type must be ObjectType")
        return self._input_index.get(object_type, [])

    def get_by_output(self, object_type: ObjectType):
        if not isinstance(object_type, ObjectType):
            raise ValueError("object_type must be ObjectType")
        return self._output_index.get(object_type, [])

    def get_all(self):
        return list(self._algorithms)

    def __repr__(self):
        if not self._algorithms:
            return "Empty AlgorithmCatalog"
        return "\n".join(str(algorithm) for algorithm in self._algorithms)

    def load_from_db(self, db_algorithms, valid_object_types=None):
        """Load DB Algorithm records, optionally filtering by visible ObjectTypes."""
        valid_names = None
        if valid_object_types:
            valid_names = {obj.name for obj in valid_object_types}

        for alg_db in db_algorithms:
            if valid_names and (
                alg_db.input_type not in valid_names or alg_db.output_type not in valid_names
            ):
                continue

            algorithm = Algorithm(
                name=alg_db.name,
                input_type=ObjectType(name=alg_db.input_type),
                output_type=ObjectType(name=alg_db.output_type),
                cost=alg_db.cost,
                id=getattr(alg_db, "id", None),
            )
            self.add_algorithm(algorithm)


# Backward-compatible alias for code written against the pre-v1.0 class name.
AlgCatalog = AlgorithmCatalog
