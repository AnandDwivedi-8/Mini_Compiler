"""
Profiler Module

Simulates execution cost of IR code.

Cost weights:
- Addition (+): 1 cycle
- Subtraction (-): 1 cycle
- Multiplication (*): 2 cycles
- Division (/): 3 cycles
- Floor division (//): 3 cycles
- Modulus (%): 2 cycles
- Exponent (**): 4 cycles
- Assignment (=): 0 cycles
"""

from ir import IRInstruction


class ExecutionProfiler:
    """Profiles the execution cost of IR code."""
    
    # Cost weights for each operation
    OPERATION_COSTS = {
        "+": 1,
        "-": 1,
        "*": 2,
        "/": 3,
        "//": 3,
        "%": 2,
        "**": 4,
        "=": 0,  # Assignment is free
    }
    
    def __init__(self, ir_instructions):
        """
        Initialize the profiler.
        
        Args:
            ir_instructions: List of IRInstruction objects
        """
        self.ir = ir_instructions
    
    def get_instruction_count(self):
        """
        Get the total number of instructions.
        
        Returns:
            Number of IR instructions
        """
        return len(self.ir)
    
    def get_execution_cost(self):
        """
        Calculate the total execution cost of the IR.
        
        Returns:
            Total execution cost in cycles
        """
        total_cost = 0
        for instr in self.ir:
            cost = self.OPERATION_COSTS.get(instr.operator, 0)
            total_cost += cost
        return total_cost
    
    def get_cost_per_instruction(self):
        """
        Get the average cost per instruction.
        
        Returns:
            Average cost (execution_cost / instruction_count)
        """
        count = self.get_instruction_count()
        if count == 0:
            return 0
        return self.get_execution_cost() / count
    
    def get_operation_breakdown(self):
        """
        Get a breakdown of operations and their total costs.
        
        Returns:
            Dictionary mapping operator to (count, total_cost)
        """
        breakdown = {}
        
        for op in self.OPERATION_COSTS.keys():
            count = 0
            total_cost = 0
            
            for instr in self.ir:
                if instr.operator == op:
                    count += 1
                    total_cost += self.OPERATION_COSTS[op]
            
            if count > 0:
                breakdown[op] = {
                    "count": count,
                    "cost_per_op": self.OPERATION_COSTS[op],
                    "total_cost": total_cost
                }
        
        return breakdown
    
    def get_variable_usage(self):
        """
        Get information about variable usage (read/write counts).
        
        Returns:
            Dictionary mapping variable to (reads, writes)
        """
        usage = {}
        
        for instr in self.ir:
            # Count writes (assignments)
            if instr.target not in usage:
                usage[instr.target] = {"reads": 0, "writes": 0}
            usage[instr.target]["writes"] += 1
            
            # Count reads
            for operand in [instr.operand1, instr.operand2]:
                if operand is not None and not self._is_constant(operand):
                    if operand not in usage:
                        usage[operand] = {"reads": 0, "writes": 0}
                    usage[operand]["reads"] += 1
        
        return usage
    
    def get_temporary_count(self):
        """
        Get the number of temporary variables used.
        
        Returns:
            Count of temporary variables (t1, t2, ...)
        """
        temps = set()
        for instr in self.ir:
            if instr.target.startswith("t"):
                temps.add(instr.target)
            if isinstance(instr.operand1, str) and instr.operand1.startswith("t"):
                temps.add(instr.operand1)
            if isinstance(instr.operand2, str) and instr.operand2.startswith("t"):
                temps.add(instr.operand2)
        
        return len(temps)
    
    def print_profile(self):
        """Print a detailed execution profile."""
        print("\n" + "=" * 60)
        print("EXECUTION PROFILE")
        print("=" * 60)
        
        # Basic metrics
        print(f"\nBasic Metrics:")
        print(f"  Instruction Count: {self.get_instruction_count()}")
        print(f"  Total Execution Cost: {self.get_execution_cost()} cycles")
        print(f"  Cost per Instruction: {self.get_cost_per_instruction():.2f} cycles")
        print(f"  Temporary Variables: {self.get_temporary_count()}")
        
        # Operation breakdown
        print(f"\nOperation Breakdown:")
        breakdown = self.get_operation_breakdown()
        for op, stats in sorted(breakdown.items()):
            print(f"  {op:>3} : Count={stats['count']:>3}, Cost/Op={stats['cost_per_op']}, Total Cost={stats['total_cost']:>3}")
        
        # Variable usage
        print(f"\nVariable Usage:")
        usage = self.get_variable_usage()
        for var in sorted(usage.keys()):
            reads = usage[var]["reads"]
            writes = usage[var]["writes"]
            print(f"  {var:>4} : Reads={reads:>2}, Writes={writes:>2}")
        
        print("\n" + "=" * 60)
    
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


class ProfileComparison:
    """Compares execution profiles of different IR versions."""
    
    def __init__(self):
        """Initialize profile comparator."""
        self.profiles = {}
    
    def add_profile(self, name, ir_instructions):
        """
        Add a profile for comparison.
        
        Args:
            name: Name of this IR version
            ir_instructions: IR code to profile
        """
        profiler = ExecutionProfiler(ir_instructions)
        self.profiles[name] = {
            "ir": ir_instructions,
            "profiler": profiler,
            "instruction_count": profiler.get_instruction_count(),
            "execution_cost": profiler.get_execution_cost(),
            "cost_per_instr": profiler.get_cost_per_instruction(),
        }
    
    def get_improvement(self, baseline_name, optimized_name):
        """
        Calculate improvement from baseline to optimized version.
        
        Args:
            baseline_name: Name of baseline profile
            optimized_name: Name of optimized profile
            
        Returns:
            Dictionary with improvement metrics
        """
        baseline = self.profiles[baseline_name]
        optimized = self.profiles[optimized_name]
        
        instr_reduction = baseline["instruction_count"] - optimized["instruction_count"]
        instr_reduction_pct = (instr_reduction / baseline["instruction_count"] * 100) if baseline["instruction_count"] > 0 else 0
        
        cost_reduction = baseline["execution_cost"] - optimized["execution_cost"]
        cost_reduction_pct = (cost_reduction / baseline["execution_cost"] * 100) if baseline["execution_cost"] > 0 else 0
        
        return {
            "instruction_reduction": instr_reduction,
            "instruction_reduction_pct": instr_reduction_pct,
            "cost_reduction": cost_reduction,
            "cost_reduction_pct": cost_reduction_pct,
        }
    
    def print_comparison(self, baseline_name="Original"):
        """
        Print a comparison table of all profiles.
        
        Args:
            baseline_name: Name of baseline profile for comparison
        """
        print("\n" + "=" * 100)
        print("PROFILE COMPARISON TABLE")
        print("=" * 100)
        
        header = f"{'Version':<25} {'Instructions':<15} {'Cost':<10} {'Cost/Instr':<15} {'Improvement':<25}"
        print(header)
        print("-" * 100)
        
        baseline = self.profiles.get(baseline_name)
        baseline_instr = baseline["instruction_count"] if baseline else None
        baseline_cost = baseline["execution_cost"] if baseline else None
        
        for name in sorted(self.profiles.keys()):
            profile = self.profiles[name]
            instr = profile["instruction_count"]
            cost = profile["execution_cost"]
            cost_per_instr = profile["cost_per_instr"]
            
            if baseline and name != baseline_name:
                improvement = self.get_improvement(baseline_name, name)
                instr_improvement = f"-{improvement['instruction_reduction']} ({improvement['instruction_reduction_pct']:.1f}%)" if improvement["instruction_reduction"] > 0 else f"+{abs(improvement['instruction_reduction'])}"
                cost_improvement = f"-{improvement['cost_reduction']} ({improvement['cost_reduction_pct']:.1f}%)" if improvement["cost_reduction"] > 0 else f"+{abs(improvement['cost_reduction'])}"
                improvement_str = f"I:{instr_improvement}, C:{cost_improvement}"
            else:
                improvement_str = "Baseline"
            
            print(f"{name:<25} {instr:<15} {cost:<10} {cost_per_instr:<15.2f} {improvement_str:<25}")
        
        print("=" * 100)
