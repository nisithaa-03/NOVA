import operator


class Calculator:
    OPERATIONS = {
        "add": operator.add,
        "subtract": operator.sub,
        "multiply": operator.mul,
        "divide": operator.truediv,
        "percentage": lambda value, percent: value * percent / 100,
    }

    def calculate(self, operation: str, a: float, b: float = 0) -> dict:
        if operation not in self.OPERATIONS:
            raise ValueError("Unsupported operation.")
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            raise TypeError("Calculator inputs must be numeric.")
        if operation == "divide" and b == 0:
            raise ZeroDivisionError("Division by zero is not allowed.")
        result = self.OPERATIONS[operation](float(a), float(b))
        return {"operation": operation, "a": a, "b": b, "result": result}
