# Smart Compiler - AI-Powered C++ Optimization

A sophisticated compiler system with intelligent optimization capabilities that compiles a subset of C++ code, optimizes it using various techniques, and provides detailed analysis through a web interface.
## Project's Demo Video
Link - https://drive.google.com/file/d/1-VUISW5wC7POVb_2HOV0ouixDwOvXtLz/view?usp=sharing
## 🌟 Features

### Core Compilation
- **Lexical Analysis**: Tokenization of source code
- **Parsing**: Builds Abstract Syntax Tree (AST) from tokens
- **IR Generation**: Converts AST to 3-address Intermediate Representation
- **Execution**: Interprets IR code with variable tracking
- **Optimization**: Multiple optimization passes with sequence selection

### Supported Operators
- **Arithmetic**: `+`, `-`, `*`, `/`
- **Advanced**: `**` (exponentiation), `%` (modulus), `//` (floor division)
- **Grouping**: Parentheses `()` for expression grouping
- **Assignment**: `=`
- **Termination**: `;` (semicolon)

### Optimization Techniques
- **Constant Folding (CF)**: Pre-compute constant expressions
- **Dead Code Elimination (DCE)**: Remove unused assignments
- **Common Subexpression Elimination (CSE)**: Eliminate redundant calculations
- **Constant Propagation (CP)**: Replace variables with known constants

### Web Interface
- **Real-time Compilation**: Instant code compilation and optimization
- **Visualization**: 
  - AST visualization with Graphviz
  - IR code display (original vs optimized)
  - Execution results with calculated values
  - Cost/time metrics and graphs
  - Performance improvement statistics
- **History Tracking**: Full compilation history with database persistence
- **Statistics Dashboard**: Overall compilation analytics
- **12 Quick Examples**: Pre-loaded examples demonstrating various features

### Metrics & Analysis
- **Instruction Count**: Original vs optimized instruction count
- **Execution Cost**: CPU cycle estimation based on operation complexity
- **Cost Reduction**: Percentage improvement from optimization
- **Execution Time**: Real compilation time measurement
- **Variable Tracking**: Complete variable value execution trace

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Graphviz (for AST visualization)
- Flask & dependencies

### Installation

1. **Clone/Navigate to project**
   ```bash
   cd "d:\PROGRAMMING\MY_PROGRAMS\minor project\Smart Compiler\ai-compiler"
   ```

2. **Install dependencies**
   ```bash
   pip install flask flask-sqlalchemy
   ```

3. **Initialize database**
   ```bash
   python init_database.py
   ```

4. **Run the application**
   ```bash
   python app_advanced.py
   ```

5. **Open browser**
   ```
   http://localhost:5000
   ```

## 📝 Usage

### Web Interface

1. **Write Code**: Enter C++ code in the editor
   ```cpp
   x = 5;
   y = 10;
   z = (x + y) * 2;
   ```

2. **Compile**: Click "Compile & Optimize" button

3. **View Results**:
   - **AST Tab**: Visual representation of code structure
   - **IR Tab**: Intermediate representation with execution results
   - **Analysis Tab**: Metrics, graphs, and optimization details
   - **History Tab**: Previous compilations

### Quick Examples
Click any of the 12 quick example buttons to load pre-written code:
1. Simple Math - Basic arithmetic
2. Optimization - Repeated operations
3. Precedence - Operator precedence
4. Exponent - Power operator
5. Modulus - Remainder operator
6. Floor Division - Floor division operator
7. Complex - Complex expressions
8. Parentheses - Expression grouping
9. Power Precedence - Power operator precedence
10. Multiple Ops - Multiple operator types
11. Advanced - Advanced parentheses usage
12. Real-world - Real-world calculation

## 🏗️ Project Structure

```
ai-compiler/
├── lexer.py              # Tokenization
├── parser.py             # AST generation
├── ast_nodes.py          # AST node definitions
├── ir.py                 # IR generation & interpretation
├── optimizer.py          # Optimization passes
├── profiler.py           # Execution cost profiling
├── main.py               # Compilation pipeline
├── app_advanced.py       # Flask web server & API
├── init_database.py      # Database initialization
├── templates/
│   ├── index.html        # Main compiler interface
│   ├── history.html      # Compilation history
│   └── results.html      # Results display
└── compiler.db           # SQLite database

```

## 🔍 How It Works

### Compilation Pipeline

```
Source Code
    ↓
[LEXER] → Tokenization
    ↓
[PARSER] → AST Generation
    ↓
[IR GENERATOR] → 3-Address Code
    ↓
[OPTIMIZER] → Try all optimization sequences
    ↓
[PROFILER] → Calculate execution cost
    ↓
[BEST SELECTION] → Choose best optimized version
    ↓
[INTERPRETER] → Execute both versions for verification
    ↓
Results with metrics
```

### Operator Precedence (Highest to Lowest)

1. `()` - Parentheses
2. `**` - Exponentiation
3. `*, /, %, //` - Multiplication, Division, Modulus, Floor Division
4. `+, -` - Addition, Subtraction

### Execution Cost Model

Each operation has an associated CPU cycle cost:
- Addition/Subtraction: 1 cycle
- Multiplication/Modulus: 2 cycles
- Division/Floor Division: 3 cycles
- Exponentiation: 4 cycles
- Assignment: 0 cycles (free)

## 💾 Database

### CompilationResult Table
Stores all compilation results:
- Source code
- Original & optimized IR
- Instruction counts
- Execution costs
- Cost reduction percentage
- Best optimization sequence
- Execution results (variable values)
- AST JSON representation
- Timestamp

### CompilationHistory Table
Tracks compilation history:
- Result reference
- Status (success/error)
- Compilation timestamp
- Optimization applied
- Improvement percentage
- Execution time

## 📊 Example Output

**Input Code:**
```cpp
a = 2;
b = 3;
c = 4;
result = (a + b) * c - 1;
```

**Execution Results:**
```
Original IR:
  t1 = 2 = None
  a = t1
  t2 = 3 = None
  b = t2
  t3 = 4 = None
  c = t3
  t4 = 2 + 3
  t5 = t4 * 4
  t6 = t5 - 1
  result = t6

Optimized IR (with constant folding):
  a = 2
  b = 3
  c = 4
  t4 = 5          (2 + 3 pre-computed)
  t5 = 20         (5 * 4 pre-computed)
  result = 19     (20 - 1 pre-computed)

Improvement: Cost reduction of X%, Y instructions reduced
```

## 🎯 API Endpoints

### POST `/api/compile`
Compile and optimize code
- **Request**: `{ "code": "x = 5; y = 10; z = x + y;" }`
- **Response**: Compilation results with metrics

### GET `/api/results/<id>`
Get specific compilation result
- **Response**: Detailed result data

### GET `/api/history`
Get compilation history
- **Response**: List of historical compilations

### GET `/api/statistics`
Get compilation statistics
- **Response**: Overall analytics

## 🔧 Advanced Features

### Optimization Sequences Tried
- No optimization
- CF, DCE, CSE, CP (all combinations)
- Selects sequence with minimum execution cost

### Execution Verification
Both original and optimized IR are executed to ensure correctness and provide variable value tracing.

### Variable Tracking
All variables (user-defined and temporary) are tracked through execution with their final values displayed.

## 📈 Metrics Provided

- **Original Instructions**: Instruction count before optimization
- **Optimized Instructions**: Instruction count after optimization
- **Original Cost**: CPU cycles for original code
- **Optimized Cost**: CPU cycles for optimized code
- **Cost Reduction**: Percentage improvement
- **Execution Time**: Compilation + optimization time
- **Best Sequence**: Which optimization sequence was applied

## 🐛 Error Handling

The compiler handles:
- Invalid syntax
- Unknown operators
- Division by zero
- Modulus by zero
- Undefined variables (treated as 0)
- Type mismatches

## 🚀 Future Enhancements

- Support for more data types (float, double, int8, int16)
- Control flow (if/else, loops)
- Function definitions and calls
- Array support
- Advanced optimizations (loop unrolling, vectorization)
- Machine learning-based optimization selection
- Multi-threading support
- Export to multiple target languages

## 📝 Example Code

### Simple Calculation
```cpp
x = 5;
y = 10;
z = x + y;
result = z * 2;
```

### With Exponent
```cpp
base = 2;
power = 8;
result = base ** power;
```

### With Parentheses
```cpp
x = 10;
y = 3;
z = (x + 5) * (y - 1);
```

### Complex with All Operators
```cpp
a = 100;
b = 20;
c = 3;
div = a // b;
mod = a % c;
exp = 2 ** 3;
final = (div + mod) * exp;
```

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- More optimization passes
- Better UI/UX
- Performance improvements
- Additional language features
- Documentation

## 📄 License

This project is created for educational purposes.

## 👨‍💻 Technical Stack

- **Frontend**: HTML5, Bootstrap 5, Chart.js, Graphviz
- **Backend**: Flask, SQLAlchemy
- **Database**: SQLite
- **Language**: Python 3.7+
- **Architecture**: MVC pattern with REST API

## 📞 Support

For issues or questions:
1. Check compilation history for previous errors
2. Review quick examples for syntax guidance
3. Verify code follows supported syntax
4. Check browser console for JavaScript errors

---

**Project Version**: 1.0  
**Last Updated**: March 30, 2026  
**Status**: Production Ready ✅
