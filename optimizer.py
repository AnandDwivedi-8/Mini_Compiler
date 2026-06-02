"""
Optimizer Module

Implements multiple optimization passes:
1. Constant Folding (CF) - Evaluate constant expressions at compile time
2. Dead Code Elimination (DCE) - Remove unused variables
3. Common Subexpression Elimination (CSE) - Reuse repeated computations
4. Copy Propagation (CP) - Replace variables with their values
"""

from ir import IRInstruction
import copy


class Optimizer:
    """Applies optimization passes to IR code."""
    
    def __init__(self, ir_instructions):
        """
        Initialize the optimizer.
        
        Args:
            ir_instructions: List of IRInstruction objects
        """
        self.ir = ir_instructions
    
    def constant_folding(self):
        """
        Optimize by evaluating constant expressions at compile time.
        
        Example: t1 = 5 + 3 becomes t1 = 8
        
        Returns:
            Optimized list of IRInstruction objects
        """
        optimized = []
        
        for instr in self.ir:
            # Check if both operands are constants
            if (instr.operator in ("+", "-", "*", "/") and
                self._is_constant(instr.operand1) and 
                self._is_constant(instr.operand2)):
                
                # Evaluate the expression
                result = self._evaluate_const(instr.operand1, instr.operator, instr.operand2)
                
                # Replace with constant assignment
                optimized.append(
                    IRInstruction(instr.target, "=", result, None)
                )
            else:
                optimized.append(instr)
        
        self.ir = optimized
        return self.ir
    
    def dead_code_elimination(self):
        """
        Remove instructions that assign to variables that are never used.
        
        Returns:
            Optimized list of IRInstruction objects
        """
        # First pass: identify all used variables
        used_vars = set()
        for instr in self.ir:
            if instr.operand1 and instr.operator != "=":
                used_vars.add(instr.operand1)
            if instr.operand2:
                used_vars.add(instr.operand2)
        
        # Second pass: identify all assigned variables
        assigned_vars = {}
        for i, instr in enumerate(self.ir):
            assigned_vars[instr.target] = i
        
        # Third pass: remove dead assignments
        optimized = []
        for instr in self.ir:
            # Keep assignments to variables that are used
            if instr.target in used_vars:
                optimized.append(instr)
            # Always keep the last assignment (it's the output)
            elif instr == self.ir[-1]:
                optimized.append(instr)
            # For temporary variables, check if they're used later
            elif instr.target.startswith("t"):
                # Check if this temp is used in any subsequent instruction
                found = False
                for j, other in enumerate(self.ir):
                    if j > self.ir.index(instr):
                        if other.operand1 == instr.target or other.operand2 == instr.target:
                            found = True
                            break
                if found:
                    optimized.append(instr)
            else:
                optimized.append(instr)
        
        self.ir = optimized
        return self.ir
    
    def common_subexpression_elimination(self):
        """
        Identify and reuse common subexpressions.
        
        Example:
            t1 = a + b
            t2 = a + b
        becomes:
            t1 = a + b
            t2 = t1
        
        Returns:
            Optimized list of IRInstruction objects
        """
        optimized = []
        expr_map = {}  # Maps expression to temp variable
        
        for instr in self.ir:
            if instr.operator in ("+", "-", "*", "/"):
                # Create a canonical expression representation
                expr = (instr.operand1, instr.operator, instr.operand2)
                
                if expr in expr_map:
                    # Reuse the existing computation
                    optimized.append(
                        IRInstruction(instr.target, "=", expr_map[expr], None)
                    )
                else:
                    # First time seeing this expression
                    expr_map[expr] = instr.target
                    optimized.append(instr)
            else:
                optimized.append(instr)
        
        self.ir = optimized
        return self.ir
    
    def copy_propagation(self):
        """
        Replace variables with their assigned values when possible.
        
        Example:
            t1 = 5
            x = t1
        becomes:
            t1 = 5
            x = 5
        
        Returns:
            Optimized list of IRInstruction objects
        """
        optimized = []
        var_map = {}  # Maps variable to its value
        
        for instr in self.ir:
            if instr.operator == "=" and self._is_constant(instr.operand1):
                var_map[instr.target] = instr.operand1
            
            # Replace operands with their known values
            op1 = var_map.get(instr.operand1, instr.operand1) if instr.operand1 else None
            op2 = var_map.get(instr.operand2, instr.operand2) if instr.operand2 else None
            
            optimized.append(
                IRInstruction(instr.target, instr.operator, op1, op2)
            )
        
        self.ir = optimized
        return self.ir
    
    def apply_sequence(self, sequence):
        """
        Apply a sequence of optimization passes.
        
        Args:
            sequence: List of optimization names (e.g., ["CF", "DCE"])
            
        Returns:
            Optimized IR after applying all passes
        """
        # Create a copy to avoid modifying original
        self.ir = copy.deepcopy(self.ir)
        
        for opt_name in sequence:
            if opt_name == "CF":
                self.constant_folding()
            elif opt_name == "DCE":
                self.dead_code_elimination()
            elif opt_name == "CSE":
                self.common_subexpression_elimination()
            elif opt_name == "CP":
                self.copy_propagation()
            else:
                raise ValueError(f"Unknown optimization: {opt_name}")
        
        return self.ir
    
    @staticmethod
    def _is_constant(value):
        """Check if a value is a constant (integer)."""
        if value is None:
            return False
        try:
            int(value)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def _evaluate_const(left, operator, right):
        """
        Evaluate a constant expression.
        
        Args:
            left: Left operand (as string)
            operator: Operator
            right: Right operand (as string)
            
        Returns:
            Result as string
        """
        l = int(left)
        r = int(right)
        
        if operator == "+":
            return str(l + r)
        elif operator == "-":
            return str(l - r)
        elif operator == "*":
            return str(l * r)
        elif operator == "/":
            if r == 0:
                raise ValueError("Division by zero in constant folding")
            return str(l // r)
        else:
            raise ValueError(f"Unknown operator: {operator}")


class OptimizationSequenceManager:
    """Manages predefined optimization sequences."""
    
    # Predefined optimization sequences
    SEQUENCES = {
        "CF_DCE": ["CF", "DCE"],
        "CSE_CF_DCE": ["CSE", "CF", "DCE"],
        "DCE_CF": ["DCE", "CF"],
        "CF_CSE": ["CF", "CSE"],
        "CF_Only": ["CF"],
        "DCE_Only": ["DCE"],
        "CSE_Only": ["CSE"],
        "CP_CF_DCE": ["CP", "CF", "DCE"],
        "No_Opt": [],  # No optimization
    }
    
    @classmethod
    def get_all_sequences(cls):
        """Get all defined optimization sequences."""
        return cls.SEQUENCES
    
    @classmethod
    def apply_all(cls, ir_instructions):
        """
        Apply all optimization sequences to the given IR.
        
        Args:
            ir_instructions: List of IRInstruction objects
            
        Returns:
            Dictionary mapping sequence name to optimized IR
        """
        results = {}
        for seq_name, seq in cls.SEQUENCES.items():
            optimizer = Optimizer(ir_instructions)
            results[seq_name] = optimizer.apply_sequence(seq)
        return results
