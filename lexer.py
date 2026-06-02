"""
Lexer for C++ Subset

Tokenizes a subset of C++ including:
- Variables (identifiers)
- Integers
- Operators: +, -, *, /, %, **, //
- Parentheses: (, )
- Assignment: =
- Semicolon: ;
"""


class Token:
    """Represents a single token."""
    
    def __init__(self, type_, value):
        """
        Initialize a Token.
        
        Args:
            type_: Token type (INTEGER, IDENTIFIER, OPERATOR, ASSIGN, SEMICOLON, EOF)
            value: Token value (the actual text)
        """
        self.type = type_
        self.value = value
    
    def __repr__(self):
        return f"Token({self.type}, {self.value!r})"
    
    def __str__(self):
        return f"{self.type}:{self.value}"


class Lexer:
    """Tokenizes C++ source code."""
    
    def __init__(self, source):
        """
        Initialize the Lexer.
        
        Args:
            source: Source code string
        """
        self.source = source
        self.pos = 0  # Current position in source
        self.current_char = self.source[0] if source else None
    
    def advance(self):
        """Move to the next character."""
        self.pos += 1
        if self.pos < len(self.source):
            self.current_char = self.source[self.pos]
        else:
            self.current_char = None
    
    def peek(self, offset=1):
        """
        Look ahead at the next character without advancing.
        
        Args:
            offset: How many characters ahead to look (default 1)
            
        Returns:
            The character at that position or None
        """
        peek_pos = self.pos + offset
        if peek_pos < len(self.source):
            return self.source[peek_pos]
        return None
    
    def skip_whitespace(self):
        """Skip whitespace characters."""
        while self.current_char is not None and self.current_char.isspace():
            self.advance()
    
    def read_number(self):
        """
        Read a multi-digit number.
        
        Returns:
            Token representing the number
        """
        num_str = ""
        while self.current_char is not None and self.current_char.isdigit():
            num_str += self.current_char
            self.advance()
        return Token("INTEGER", int(num_str))
    
    def read_identifier(self):
        """
        Read an identifier (variable name).
        
        Returns:
            Token representing the identifier
        """
        id_str = ""
        while (self.current_char is not None and 
               (self.current_char.isalnum() or self.current_char == "_")):
            id_str += self.current_char
            self.advance()
        return Token("IDENTIFIER", id_str)
    
    def get_next_token(self):
        """
        Tokenize and return the next token.
        
        Returns:
            Token object
            
        Raises:
            ValueError: If an unknown character is encountered
        """
        while self.current_char is not None:
            # Skip whitespace
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
            
            # Integers
            if self.current_char.isdigit():
                return self.read_number()
            
            # Identifiers (variables)
            if self.current_char.isalpha() or self.current_char == "_":
                return self.read_identifier()
            
            # Operators and special symbols
            if self.current_char == "+":
                self.advance()
                return Token("OPERATOR", "+")
            
            if self.current_char == "-":
                self.advance()
                return Token("OPERATOR", "-")
            
            if self.current_char == "*":
                # Check for ** (exponent)
                if self.peek() == "*":
                    self.advance()
                    self.advance()
                    return Token("OPERATOR", "**")
                else:
                    self.advance()
                    return Token("OPERATOR", "*")
            
            if self.current_char == "/":
                # Check for // (floor division)
                if self.peek() == "/":
                    self.advance()
                    self.advance()
                    return Token("OPERATOR", "//")
                else:
                    self.advance()
                    return Token("OPERATOR", "/")
            
            if self.current_char == "%":
                self.advance()
                return Token("OPERATOR", "%")
            
            if self.current_char == "=":
                self.advance()
                return Token("ASSIGN", "=")
            
            if self.current_char == ";":
                self.advance()
                return Token("SEMICOLON", ";")
            
            if self.current_char == "(":
                self.advance()
                return Token("LPAREN", "(")
            
            if self.current_char == ")":
                self.advance()
                return Token("RPAREN", ")")
            
            # Unknown character
            raise ValueError(f"Unknown character: {self.current_char}")
        
        return Token("EOF", None)
    
    def tokenize(self):
        """
        Tokenize the entire source code.
        
        Returns:
            List of tokens
        """
        tokens = []
        while True:
            token = self.get_next_token()
            tokens.append(token)
            if token.type == "EOF":
                break
        return tokens
