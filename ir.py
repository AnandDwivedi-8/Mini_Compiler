"""
Intermediate Representation (IR) Generator

Converts AST to 3-address code format:
(target, operator, operand1, operand2)

Uses temporary variables (t1, t2, ...) for intermediate results.
"""

from ast_nodes import Number, Variable, BinOp, Assign, Program


class IRInstruction:
    """Represents a single IR instruction."""
    
    def __init__(self, target, operator, operand1, operand2=None):
        """
        Initialize an IR instruction.
        
        Args:
            target: Target variable/register
            operator: Operation (+, -, *, /, =, etc.)
            operand1: First operand
            operand2: Second operand (optional for unary ops)
        """
        self.target = target
        self.operator = operator
        self.operand1 = operand1
        self.operand2 = operand2
    
    def __repr__(self):
        if self.operand2 is None:
            return f"({self.target}, {self.operator}, {self.operand1})"
        else:
            return f"({self.target}, {self.operator}, {self.operand1}, {self.operand2})"
    
    def __str__(self):
        if self.operand2 is None:
            return f"{self.target} = {self.operand1}"
        else:
            return f"{self.target} = {self.operand1} {self.operator} {self.operand2}"


class IRGenerator:
    """Generates 3-address IR from AST."""
    
    def __init__(self):
        """Initialize the IR generator."""
        self.instructions = []
        self.temp_counter = 0
    
    def generate_temp(self):
        """
        Generate a unique temporary variable name.
        
        Returns:
            Temporary variable name (t1, t2, ...)
        """
        self.temp_counter += 1
        return f"t{self.temp_counter}"
    
    def generate(self, ast):
        """
        Generate IR from AST.
        
        Args:
            ast: Program AST node
            
        Returns:
            List of IRInstruction objects
        """
        self.instructions = []
        self.temp_counter = 0
        
        if isinstance(ast, Program):
            for stmt in ast.statements:
                self.gen_stmt(stmt)
        
        return self.instructions
    
    def gen_stmt(self, stmt):
        """
        Generate IR for a statement.
        
        Args:
            stmt: Statement AST node
        """
        if isinstance(stmt, Assign):
            # Generate IR for assignment
            target = stmt.target.name
            result = self.gen_expr(stmt.value)
            
            # Emit assignment instruction
            if isinstance(stmt.value, (Number, Variable)):
                # Direct assignment (no intermediate computation)
                self.instructions.append(
                    IRInstruction(target, "=", result, None)
                )
            else:
                # Result is already computed
                self.instructions.append(
                    IRInstruction(target, "=", result, None)
                )
    
    def gen_expr(self, expr):
        """
        Generate IR for an expression.
        
        Args:
            expr: Expression AST node
            
        Returns:
            The name of the variable/register containing the result
        """
        if isinstance(expr, Number):
            return str(expr.value)
        
        elif isinstance(expr, Variable):
            return expr.name
        
        elif isinstance(expr, BinOp):
            # Generate IR for left and right operands
            left = self.gen_expr(expr.left)
            right = self.gen_expr(expr.right)
            
            # Generate temporary for result
            temp = self.generate_temp()
            
            # Emit binary operation instruction
            self.instructions.append(
                IRInstruction(temp, expr.operator, left, right)
            )
            
            return temp
        
        else:
            raise ValueError(f"Unknown expression type: {type(expr)}")


class IRInterpreter:
    """Simple interpreter for IR - used for profiling and analysis."""
    
    def __init__(self, ir_instructions):
        """
        Initialize the IR interpreter.
        
        Args:
            ir_instructions: List of IRInstruction objects
        """
        self.instructions = ir_instructions
        self.variables = {}
    
    def execute(self):
        """
        Execute all IR instructions.
        
        Returns:
            Dictionary of final variable values
        """
        for instr in self.instructions:
            self.execute_instr(instr)
        return self.variables
    
    def execute_instr(self, instr):
        """
        Execute a single IR instruction.
        
        Args:
            instr: IRInstruction object
        """
        if instr.operator == "=":
            # Assignment
            val = self.get_value(instr.operand1)
            self.variables[instr.target] = val
        
        elif instr.operator == "+":
            left = self.get_value(instr.operand1)
            right = self.get_value(instr.operand2)
            self.variables[instr.target] = left + right
        
        elif instr.operator == "-":
            left = self.get_value(instr.operand1)
            right = self.get_value(instr.operand2)
            self.variables[instr.target] = left - right
        
        elif instr.operator == "*":
            left = self.get_value(instr.operand1)
            right = self.get_value(instr.operand2)
            self.variables[instr.target] = left * right
        
        elif instr.operator == "/":
            left = self.get_value(instr.operand1)
            right = self.get_value(instr.operand2)
            if right == 0:
                raise ValueError("Division by zero")
            self.variables[instr.target] = left // right  # Integer division
        
        elif instr.operator == "//":
            left = self.get_value(instr.operand1)
            right = self.get_value(instr.operand2)
            if right == 0:
                raise ValueError("Division by zero")
            self.variables[instr.target] = left // right  # Floor division
        
        elif instr.operator == "%":
            left = self.get_value(instr.operand1)
            right = self.get_value(instr.operand2)
            if right == 0:
                raise ValueError("Modulus by zero")
            self.variables[instr.target] = left % right
        
        elif instr.operator == "**":
            left = self.get_value(instr.operand1)
            right = self.get_value(instr.operand2)
            self.variables[instr.target] = left ** right
        
        else:
            raise ValueError(f"Unknown operator: {instr.operator}")
    
    def get_value(self, operand):
        """
        Get the value of an operand (either a variable or a literal).
        
        Args:
            operand: Operand name (variable or number)
            
        Returns:
            The numeric value
        """
        try:
            return int(operand)
        except ValueError:
            return self.variables.get(operand, 0)


def print_ir(ir_instructions, title="IR Code"):
    """
    Print IR instructions in a readable format.
    
    Args:
        ir_instructions: List of IRInstruction objects
        title: Title for the output
    """
    print(f"\n{title}:")
    print("-" * 50)
    for i, instr in enumerate(ir_instructions, 1):
        print(f"  {i:2d}: {instr}")
    print("-" * 50)
