"""
Main Compiler Pipeline - Simple & Honest

Orchestrates compilation and optimization.
Focuses on core functionality with transparent metrics.
"""

import sys
import os
from pathlib import Path

from parser import parse_code
from ir import IRGenerator, IRInterpreter, print_ir
from optimizer import Optimizer, OptimizationSequenceManager
from profiler import ExecutionProfiler, ProfileComparison
import copy


class CompilerPipeline:
    """Main compiler pipeline - simple and transparent."""
    
    def __init__(self, source_code):
        """Initialize the compiler."""
        self.source_code = source_code
        self.ast = None
        self.ir_original = None
        self.ir_optimized = None
        self.best_sequence = None
        self.optimization_result = None
    
    def compile(self):
        """Parse source code to AST."""
        try:
            self.ast = parse_code(self.source_code)
            return self.ast
        except Exception as e:
            print(f"Compilation error: {e}")
            return None
    
    def generate_ir(self):
        """Generate IR from AST."""
        if self.ast is None:
            raise RuntimeError("AST not generated. Call compile() first.")
        
        generator = IRGenerator()
        self.ir_original = generator.generate(self.ast)
        return self.ir_original
    
    def optimize(self):
        """
        Try all optimization sequences and pick the best one.
        Returns honest metrics about improvements.
        """
        if self.ir_original is None:
            raise RuntimeError("IR not generated. Call generate_ir() first.")
        
        sequences = OptimizationSequenceManager.get_all_sequences()
        
        # Profile original IR
        profiler_orig = ExecutionProfiler(self.ir_original)
        baseline_cost = profiler_orig.get_execution_cost()
        baseline_count = len(self.ir_original)
        
        best_cost = baseline_cost
        best_seq = "No_Opt"
        best_ir = self.ir_original
        all_results = {}
        
        # Try each sequence
        for seq_name, seq_list in sequences.items():
            try:
                optimizer = Optimizer(self.ir_original)
                optimized_ir = optimizer.apply_sequence(seq_list)
                
                # Profile result
                profiler_opt = ExecutionProfiler(optimized_ir)
                opt_cost = profiler_opt.get_execution_cost()
                opt_count = len(optimized_ir)
                
                all_results[seq_name] = {
                    'ir': optimized_ir,
                    'sequence': seq_list,
                    'instruction_count': opt_count,
                    'cost': opt_cost,
                }
                
                # Update best if better
                if opt_cost < best_cost:
                    best_cost = opt_cost
                    best_seq = seq_name
                    best_ir = optimized_ir
            except Exception as e:
                print(f"Error with sequence {seq_name}: {e}")
                continue
        
        # Calculate improvement
        cost_reduction_pct = ((baseline_cost - best_cost) / baseline_cost * 100) if baseline_cost > 0 else 0
        
        # Execute both IRs to get results
        interpreter_orig = IRInterpreter(self.ir_original)
        execution_result_orig = interpreter_orig.execute()
        
        interpreter_opt = IRInterpreter(best_ir)
        execution_result_opt = interpreter_opt.execute()
        
        self.ir_optimized = best_ir
        self.best_sequence = best_seq
        self.optimization_result = {
            'best_sequence': best_seq,
            'best_ir': best_ir,
            'baseline': {'cost': baseline_cost, 'instructions': baseline_count},
            'optimized': {'cost': best_cost, 'instructions': len(best_ir)},
            'improvement': {'cost_reduction_pct': cost_reduction_pct},
            'all_results': all_results,
            'execution_result_original': execution_result_orig,
            'execution_result_optimized': execution_result_opt,
        }
        
        return self.optimization_result
    
    def execute_ir(self):
        """Execute the original IR."""
        if self.ir_original is None:
            raise RuntimeError("IR not generated. Call generate_ir() first.")
        
        interpreter = IRInterpreter(self.ir_original)
        return interpreter.execute()


def compile_and_optimize(source_code, show_report=False):
    """Main entry point for compilation and optimization."""
    pipeline = CompilerPipeline(source_code)
    
    # Compile
    if pipeline.compile() is None:
        return None
    
    # Generate IR
    pipeline.generate_ir()
    
    # Optimize
    pipeline.optimize()
    
    if show_report:
        print(f"\nBest Optimization: {pipeline.best_sequence}")
        print(f"Instructions: {pipeline.optimization_result['baseline']['instructions']} → {pipeline.optimization_result['optimized']['instructions']}")
        print(f"Cost Reduction: {pipeline.optimization_result['improvement']['cost_reduction_pct']:.2f}%")
    
    return pipeline


if __name__ == "__main__":
    # Example usage
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        # Read file and compile
        with open(filepath, 'r') as f:
            source_code = f.read()
        result = compile_and_optimize(source_code, show_report=True)
    else:
        print("Usage: python main.py <cpp_file>")

