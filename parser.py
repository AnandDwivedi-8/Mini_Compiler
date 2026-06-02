"""
Parser for C++ Subset

Uses recursive descent parsing to build an Abstract Syntax Tree (AST).
Supports:
- Multiple statements
- Arithmetic expressions with correct precedence
- Variable assignments
- Operators: +, -, *, /, %, **, //
- Operator precedence (highest to lowest): **, *, /, %, +, -
"""

from lexer import Lexer
from ast_nodes import Number, Variable, BinOp, Assign, Program


class Parser:
    """Recursive descent parser for C++ subset."""
    
    def __init__(self, lexer):
        """
        Initialize the Parser.
        
        Args:
            lexer: Lexer instance
        """
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()
    
    def advance(self):
        """Move to the next token."""
        self.current_token = self.lexer.get_next_token()
    
    def eat(self, token_type):
        """
        Consume a token of a specific type.
        
        Args:
            token_type: Expected token type
            
        Raises:
            SyntaxError: If the current token doesn't match the expected type
        """
        if self.current_token.type == token_type:
            self.advance()
        else:
            raise SyntaxError(f"Invalid syntax: Expected {token_type}, got {self.current_token.type}")
    
    def parse(self):
        """
        Parse the entire program.
        
        Returns:
            Program AST node containing all statements
        """
        statements = []
        while self.current_token.type != "EOF":
            stmt = self.statement()
            if stmt:
                statements.append(stmt)
        return Program(statements)
    
    def statement(self):
        """
        Parse a single statement.
        
        Handles:
        - Assignment: x = expression;
        
        Returns:
            An assignment AST node or None
        """
        if self.current_token.type == "IDENTIFIER":
            return self.assignment()
        elif self.current_token.type == "EOF":
            return None
        else:
            raise SyntaxError(f"Unexpected token: {self.current_token}")
    
    def assignment(self):
        """
        Parse an assignment statement.
        
        Format: IDENTIFIER = expression;
        
        Returns:
            Assign AST node
        """
        # Get the target variable
        target = Variable(self.current_token.value)
        self.eat("IDENTIFIER")
        
        # Expect assignment operator
        self.eat("ASSIGN")
        
        # Parse the right-hand side expression
        value = self.expression()
        
        # Expect semicolon
        self.eat("SEMICOLON")
        
        return Assign(target, value)
    
    def expression(self):
        """
        Parse an expression.
        
        Handles addition and subtraction (lowest precedence).
        
        Returns:
            AST node representing the expression
        """
        node = self.term()
        
        while self.current_token.type == "OPERATOR" and self.current_token.value in ("+", "-"):
            op = self.current_token.value
            self.eat("OPERATOR")
            node = BinOp(node, op, self.term())
        
        return node
    
    def term(self):
        """
        Parse a term.
        
        Handles multiplication, division, and modulus (higher precedence than +/-).
        
        Returns:
            AST node representing the term
        """
        node = self.power()
        
        while self.current_token.type == "OPERATOR" and self.current_token.value in ("*", "/", "%", "//"):
            op = self.current_token.value
            self.eat("OPERATOR")
            node = BinOp(node, op, self.power())
        
        return node
    
    def power(self):
        """
        Parse a power/exponent expression.
        
        Handles exponentiation (highest precedence arithmetic operator).
        
        Returns:
            AST node representing the power expression
        """
        node = self.factor()
        
        while self.current_token.type == "OPERATOR" and self.current_token.value == "**":
            op = self.current_token.value
            self.eat("OPERATOR")
            node = BinOp(node, op, self.factor())
        
        return node
    
    def factor(self):
        """
        Parse a factor (highest precedence).
        
        Handles:
        - Integer literals
        - Variables
        - Parenthesized expressions
        
        Returns:
            AST node representing the factor
        """
        token = self.current_token
        
        if token.type == "INTEGER":
            self.eat("INTEGER")
            return Number(token.value)
        
        elif token.type == "IDENTIFIER":
            self.eat("IDENTIFIER")
            return Variable(token.value)
        
        elif token.type == "LPAREN":
            self.eat("LPAREN")
            node = self.expression()
            self.eat("RPAREN")
            return node
        
        else:
            raise SyntaxError(f"Invalid factor: {token}")


def parse_code(source_code):
    """
    Convenience function to parse source code.
    
    Args:
        source_code: C++ code as string
        
    Returns:
        Program AST node
    """
    lexer = Lexer(source_code)
    parser = Parser(lexer)
    return parser.parse()
