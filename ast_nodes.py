"""
Abstract Syntax Tree (AST) Node Definitions

This module defines the AST node classes for representing C++ code structure.
"""


class ASTNode:
    """Base class for all AST nodes."""
    pass


class Number(ASTNode):
    """Represents a numeric literal (integer)."""
    
    def __init__(self, value):
        """
        Initialize a Number node.
        
        Args:
            value: The integer value
        """
        self.value = value
    
    def __repr__(self):
        return f"Number({self.value})"
    
    def __str__(self):
        return str(self.value)


class Variable(ASTNode):
    """Represents a variable reference."""
    
    def __init__(self, name):
        """
        Initialize a Variable node.
        
        Args:
            name: The variable name (string)
        """
        self.name = name
    
    def __repr__(self):
        return f"Variable({self.name})"
    
    def __str__(self):
        return self.name


class BinOp(ASTNode):
    """Represents a binary operation."""
    
    def __init__(self, left, operator, right):
        """
        Initialize a BinOp node.
        
        Args:
            left: Left operand (ASTNode)
            operator: Operator string (+, -, *, /)
            right: Right operand (ASTNode)
        """
        self.left = left
        self.operator = operator
        self.right = right
    
    def __repr__(self):
        return f"BinOp({self.left!r}, '{self.operator}', {self.right!r})"
    
    def __str__(self):
        return f"({self.left} {self.operator} {self.right})"


class Assign(ASTNode):
    """Represents a variable assignment."""
    
    def __init__(self, target, value):
        """
        Initialize an Assign node.
        
        Args:
            target: Target variable (Variable node)
            value: Value expression (ASTNode)
        """
        self.target = target
        self.value = value
    
    def __repr__(self):
        return f"Assign({self.target!r}, {self.value!r})"
    
    def __str__(self):
        return f"{self.target} = {self.value}"


class Program(ASTNode):
    """Represents a complete program (list of statements)."""
    
    def __init__(self, statements):
        """
        Initialize a Program node.
        
        Args:
            statements: List of statement nodes (Assign, etc.)
        """
        self.statements = statements
    
    def __repr__(self):
        return f"Program({self.statements!r})"
    
    def __str__(self):
        """Return a formatted string representation of the program."""
        lines = []
        for stmt in self.statements:
            lines.append(str(stmt) + ";")
        return "\n".join(lines)
    
    def print_tree(self, indent=0):
        """
        Print the AST tree in a formatted manner.
        
        Args:
            indent: Current indentation level
        """
        print("  " * indent + "Program")
        for stmt in self.statements:
            self._print_node(stmt, indent + 1)
    
    @staticmethod
    def _print_node(node, indent):
        """Recursively print an AST node."""
        prefix = "  " * indent
        
        if isinstance(node, Number):
            print(f"{prefix}Number: {node.value}")
        elif isinstance(node, Variable):
            print(f"{prefix}Variable: {node.name}")
        elif isinstance(node, BinOp):
            print(f"{prefix}BinOp: {node.operator}")
            print(f"{prefix}  left:")
            Program._print_node(node.left, indent + 2)
            print(f"{prefix}  right:")
            Program._print_node(node.right, indent + 2)
        elif isinstance(node, Assign):
            print(f"{prefix}Assign")
            print(f"{prefix}  target: {node.target.name}")
            print(f"{prefix}  value:")
            Program._print_node(node.value, indent + 2)
