"""
Advanced Web Interface for Smart Compiler with Database & Visualization
"""
from flask import Flask, render_template, request, jsonify, send_file, make_response
from flask_sqlalchemy import SQLAlchemy
import json
import time
import os
from datetime import datetime
import io
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Flask Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')
app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

# Database configuration - use environment variable or default
db_url = os.getenv('DATABASE_URL')
if db_url:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url
else:
    # Default to SQLite for local development
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compiler.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database with Flask app context
db = SQLAlchemy(app)

# Define models directly here (not in separate file for now)
class CompilationResult(db.Model):
    """Store compilation results"""
    __tablename__ = 'compilation_results'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    source_code = db.Column(db.Text, nullable=False)
    
    # AST and IR
    ast_json = db.Column(db.Text, nullable=True)
    original_ir = db.Column(db.Text, nullable=True)
    optimized_ir = db.Column(db.Text, nullable=True)
    
    # Metrics
    original_instructions = db.Column(db.Integer, default=0)
    original_cost = db.Column(db.Integer, default=0)
    optimized_instructions = db.Column(db.Integer, default=0)
    optimized_cost = db.Column(db.Integer, default=0)
    cost_reduction_percent = db.Column(db.Float, default=0.0)
    
    # Optimization
    best_sequence = db.Column(db.String(100), nullable=True)
    all_sequences_json = db.Column(db.Text, nullable=True)
    
    # Execution
    execution_results_json = db.Column(db.Text, nullable=True)
    
    # Features
    features_json = db.Column(db.Text, nullable=True)
    
    # Status
    status = db.Column(db.String(20), default='success')
    error_message = db.Column(db.Text, nullable=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'source_code': self.source_code,
            'ast_json': json.loads(self.ast_json) if self.ast_json else None,
            'original_ir': self.original_ir,
            'optimized_ir': self.optimized_ir,
            'metrics': {
                'original_instructions': self.original_instructions,
                'original_cost': self.original_cost,
                'optimized_instructions': self.optimized_instructions,
                'optimized_cost': self.optimized_cost,
                'cost_reduction_percent': self.cost_reduction_percent,
            },
            'best_sequence': self.best_sequence,
            'all_sequences': json.loads(self.all_sequences_json) if self.all_sequences_json else None,
            'execution_results': json.loads(self.execution_results_json) if self.execution_results_json else None,
            'features': json.loads(self.features_json) if self.features_json else None,
            'status': self.status,
            'error_message': self.error_message,
        }


class CompilationHistory(db.Model):
    """Track compilation history"""
    __tablename__ = 'compilation_history'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    source_code_preview = db.Column(db.String(255), nullable=False)
    result_id = db.Column(db.Integer, db.ForeignKey('compilation_results.id'))
    status = db.Column(db.String(20), default='success')
    improvement_percent = db.Column(db.Float, default=0.0)
    execution_time_ms = db.Column(db.Float, default=0.0)
    optimization_applied = db.Column(db.String(100), nullable=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'source_code_preview': self.source_code_preview,
            'result_id': self.result_id,
            'status': self.status,
            'improvement_percent': self.improvement_percent,
            'execution_time_ms': self.execution_time_ms,
            'optimization_applied': self.optimization_applied,
        }


from main import compile_and_optimize
from profiler import ExecutionProfiler

# Create database tables on app startup
def init_db():
    """Initialize database with tables"""
    with app.app_context():
        try:
            db.create_all()
            print(f"[OK] Database initialized at: {db_path}")
            print(f"[OK] Tables created: CompilationResult, CompilationHistory")
            return True
        except Exception as e:
            print(f"[ERROR] Error initializing database: {e}")
            import traceback
            traceback.print_exc()
            return False

# Initialize database when app starts
if not init_db():
    print("[WARNING] Database initialization failed, but web server will continue")



def ast_to_dict(node):
    """Convert AST node to dictionary for JSON"""
    if node is None:
        return None
    
    if isinstance(node, (str, int, float, bool)):
        return node
    
    if hasattr(node, '__dict__'):
        result = {'type': node.__class__.__name__}
        
        # Handle different node types
        for key, val in node.__dict__.items():
            if isinstance(val, (str, int, float, bool, type(None))):
                result[key] = val
            elif isinstance(val, list):
                result[key] = [ast_to_dict(item) for item in val]
            else:
                result[key] = ast_to_dict(val)
        
        return result
    
    return str(node)


def generate_ir_list(ir_instructions):
    """Convert IR to list format"""
    if not ir_instructions:
        return []
    result = []
    for i, instr in enumerate(ir_instructions, 1):
        result.append({
            'line': i,
            'target': instr.target,
            'operator': instr.operator,
            'operand1': instr.operand1,
            'operand2': instr.operand2,
        })
    return result


def generate_ast_visualization(ast_node, name="ast"):
    """Generate Graphviz visualization of AST"""
    try:
        import graphviz
        import os
        
        # Set Graphviz path for Windows
        graphviz_path = r'C:\Program Files\Graphviz\bin'
        if os.path.exists(graphviz_path):
            os.environ['PATH'] = graphviz_path + os.pathsep + os.environ.get('PATH', '')
        
        g = graphviz.Digraph(name=name, format='svg')
        g.attr('graph', rankdir='TB', splines='ortho', nodesep='1')
        g.attr('node', shape='box', style='rounded,filled', fillcolor='lightblue')
        
        counter = [0]
        
        def add_node(node, parent_id=None):
            if node is None:
                return None
            
            node_id = f"node_{counter[0]}"
            counter[0] += 1
            
            node_type = node.__class__.__name__
            label = node_type
            
            if hasattr(node, 'value'):
                label = f"{node_type}\n{node.value}"
            elif hasattr(node, 'target'):
                label = f"{node_type}\n{node.target}"
            elif hasattr(node, 'op'):
                label = f"{node_type}\n{node.op}"
            
            g.node(node_id, label=label)
            
            if parent_id:
                g.edge(parent_id, node_id)
            
            if hasattr(node, 'left'):
                add_node(node.left, node_id)
            if hasattr(node, 'right'):
                add_node(node.right, node_id)
            if hasattr(node, 'value') and hasattr(node.value, 'left'):
                add_node(node.value, node_id)
            if hasattr(node, 'statements'):
                for stmt in node.statements:
                    add_node(stmt, node_id)
            
            return node_id
        
        add_node(ast_node)
        return g.pipe(format='svg').decode('utf-8')
    except Exception as e:
        return f"<div style='color:red;'>Visualization error: {str(e)}</div>"


@app.route('/')
def index():
    """Home page"""
    response = make_response(render_template('index.html'))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


@app.route('/api/compile', methods=['POST'])
def api_compile():
    """Compile code and save to database"""
    try:
        data = request.json
        source_code = data.get('code', '').strip()
        
        if not source_code:
            return jsonify({'error': 'Empty code'}), 400
        
        start_time = time.time()
        
        # Compile
        pipeline = compile_and_optimize(source_code, show_report=False)
        
        if pipeline is None:
            return jsonify({'error': 'Compilation failed', 'success': False}), 400
        
        elapsed_ms = (time.time() - start_time) * 1000
        
        # Extract data directly from optimization result
        original_ir = pipeline.ir_original if pipeline.ir_original else []
        optimized_ir = pipeline.ir_optimized if pipeline.ir_optimized else []
        opt_result = pipeline.optimization_result
        
        # Use optimization metrics directly (honest numbers)
        original_cost = opt_result['baseline']['cost']
        optimized_cost = opt_result['optimized']['cost']
        cost_reduction = opt_result['improvement']['cost_reduction_pct']
        
        # Convert AST
        ast_dict = ast_to_dict(pipeline.ast)
        
        # Execution results  
        execution_results = {}
        
        # Features
        features = {}
        
        # Get best sequence from optimization result
        best_sequence = opt_result.get('best_sequence', 'Unknown')
        
        # Save to database
        result = CompilationResult(
            source_code=source_code,
            ast_json=json.dumps(ast_dict),
            original_ir='\n'.join([f"{i+1}: {instr.target} = {instr.operand1} {instr.operator} {instr.operand2}" 
                                   if instr.operator else f"{i+1}: {instr.target} = {instr.operand1}"
                                   for i, instr in enumerate(original_ir)]),
            optimized_ir='\n'.join([f"{i+1}: {instr.target} = {instr.operand1} {instr.operator} {instr.operand2}" 
                                    if instr.operator else f"{i+1}: {instr.target} = {instr.operand1}"
                                    for i, instr in enumerate(optimized_ir)]),
            original_instructions=len(original_ir),
            original_cost=original_cost,
            optimized_instructions=len(optimized_ir),
            optimized_cost=optimized_cost,
            cost_reduction_percent=cost_reduction,
            best_sequence=best_sequence,
            all_sequences_json=json.dumps({}),
            execution_results_json=json.dumps(execution_results),
            features_json=json.dumps(features),
            status='success'
        )
        
        db.session.add(result)
        db.session.commit()
        
        # Add to history
        history = CompilationHistory(
            source_code_preview=source_code[:255],
            result_id=result.id,
            status='success',
            optimization_applied=result.best_sequence,
            improvement_percent=cost_reduction,
            execution_time_ms=elapsed_ms
        )
        db.session.add(history)
        db.session.commit()
        
        # Generate AST visualization
        ast_svg = generate_ast_visualization(pipeline.ast, f"ast_{result.id}")
        
        # Get execution results from optimization_result
        exec_result_orig = opt_result.get('execution_result_original', {})
        exec_result_opt = opt_result.get('execution_result_optimized', {})
        
        return jsonify({
            'success': True,
            'id': result.id,
            'source_code': source_code,
            'metrics': {
                'original_instructions': len(original_ir),
                'optimized_instructions': len(optimized_ir),
                'original_cost': original_cost,
                'optimized_cost': optimized_cost,
                'cost_reduction_percent': round(cost_reduction, 2),
                'execution_time_ms': round(elapsed_ms, 2),
            },
            'ir': {
                'original': [f"{i+1}: {instr.target} = {instr.operand1} {instr.operator} {instr.operand2}" 
                            if instr.operator else f"{i+1}: {instr.target} = {instr.operand1}"
                            for i, instr in enumerate(original_ir)],
                'optimized': [f"{i+1}: {instr.target} = {instr.operand1} {instr.operator} {instr.operand2}" 
                             if instr.operator else f"{i+1}: {instr.target} = {instr.operand1}"
                             for i, instr in enumerate(optimized_ir)],
            },
            'execution_results': {
                'original': exec_result_orig,
                'optimized': exec_result_opt,
            },
            'best_sequence': result.best_sequence,
            'features': features,
            'ast_visualization': ast_svg,
        })
    
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500


@app.route('/api/results/<int:result_id>')
def get_result(result_id):
    """Get compilation result by ID"""
    result = CompilationResult.query.get(result_id)
    if not result:
        return jsonify({'error': 'Not found'}), 404
    
    return jsonify(result.to_dict())


@app.route('/api/history')
def get_history():
    """Get compilation history"""
    history = CompilationHistory.query.order_by(CompilationHistory.timestamp.desc()).limit(50).all()
    return jsonify([h.to_dict() for h in history])


@app.route('/api/history/clear', methods=['DELETE'])
def clear_history():
    """Clear selected or all compilation history"""
    try:
        data = request.json or {}
        result_ids = data.get('result_ids', [])
        
        if result_ids:
            # Delete specific results
            for result_id in result_ids:
                CompilationHistory.query.filter_by(result_id=result_id).delete()
                CompilationResult.query.filter_by(id=result_id).delete()
        else:
            # Delete all
            CompilationHistory.query.delete()
            CompilationResult.query.delete()
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'History cleared successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/statistics')
def get_statistics():
    """Get compilation statistics"""
    total = CompilationHistory.query.count()
    avg_improvement = db.session.query(db.func.avg(CompilationHistory.improvement_percent)).scalar() or 0
    avg_time = db.session.query(db.func.avg(CompilationHistory.execution_time_ms)).scalar() or 0
    
    return jsonify({
        'total_compilations': total,
        'avg_improvement_percent': round(avg_improvement, 2),
        'avg_execution_time_ms': round(avg_time, 2),
    })


@app.route('/results')
def results_page():
    """Results page"""
    return render_template('results.html')


@app.route('/history')
def history_page():
    """History page"""
    return render_template('history.html')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    # For production (Replit/Render/Cloud platforms)
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    app.run(host='0.0.0.0', port=port, debug=debug)
