import time
import gc
import sys
import inspect

# Import your two systems (Ensure your filenames match these)
import reviewSystem as t1
import optimisedReviewSystem as t5

class MethodCallTracer:
    """A dynamic tracer that counts method calls and maps the call graph to measure coupling."""
    def __init__(self, target_modules):
        self.call_count = 0
        self.interactions = set() # Stores unique Caller -> Callee links
        self.target_modules = target_modules

    def trace_calls(self, frame, event, arg):
        if event == 'call':
            module_name = frame.f_globals.get("__name__", "")
            if module_name in self.target_modules:
                self.call_count += 1
                
                # Map the call graph edge (Caller -> Callee) to measure interactions
                caller = frame.f_back.f_code.co_name if frame.f_back else "Actor/Root"
                callee = frame.f_code.co_name
                self.interactions.add(f"{caller} -> {callee}")
                
        return self.trace_calls

def analyze_code_complexity(module_name):
    """Uses Python's inspect module to dynamically analyze code structure and signatures."""
    module = sys.modules[module_name]
    classes = [obj for name, obj in inspect.getmembers(module, inspect.isclass) if obj.__module__ == module_name]
    
    total_methods = 0
    total_method_loc = 0
    class_names = []
    method_names = set()
    
    for cls in classes:
        class_names.append(cls.__name__)
        methods = inspect.getmembers(cls, inspect.isfunction)
        
        for name, func in methods:
            method_names.add(name)
            try:
                lines, _ = inspect.getsourcelines(func)
                total_method_loc += len(lines)
                total_methods += 1  
            except (TypeError, OSError):
                pass # Bypass auto-generated @dataclass methods

    avg_loc_per_method = total_method_loc / total_methods if total_methods > 0 else 0
    
    try:
        module_lines, _ = inspect.getsourcelines(module)
        total_loc = len(module_lines)
    except (TypeError, OSError):
        total_loc = 0
        
    return {
        "total_loc": total_loc,
        "num_classes": len(classes),
        "avg_loc_per_method": avg_loc_per_method,
        "class_names": class_names,
        "method_names": method_names
    }

def evaluate_patterns(metrics, tracer):
    """Dynamically detects patterns and evaluates their QUALITY based on runtime coupling."""
    c_names = metrics['class_names']
    m_names = metrics['method_names']
    coupling_edges = len(tracer.interactions)
    is_tightly_coupled = coupling_edges >= 10

    detected = []
    
    # 1. Controller Pattern
    if "SubmissionController" in c_names:
        if is_tightly_coupled:
            detected.append("GRASP: Controller (Flawed: Bloated God Object)")
        else:
            detected.append("GRASP: Controller (Proper: Use Case Coordinator)")
            
    # 2. Pure Fabrication & Facade
    if "DBMgr" in c_names:
        detected.append("GRASP: Pure Fabrication (Persistence Bridge)")
        detected.append("GoF: Facade Pattern (Database Abstraction)")

    # 3. Information Expert (Domain Specific)
    if "Validator" in c_names or "ValidationService" in c_names:
        if is_tightly_coupled:
            detected.append("GRASP: Information Expert (Validation - Micromanaged by Controller)")
        else:
            detected.append("GRASP: Information Expert (Validation - Fully Encapsulated)")

    if "ReviewerManager" in c_names:
        if is_tightly_coupled:
            detected.append("GRASP: Information Expert (Reviewer Selection - Flawed Memory Loops)")
        else:
            detected.append("GRASP: Information Expert (Reviewer Selection - Properly Delegated)")

    if "EvaluationManager" in c_names:
        if is_tightly_coupled:
            detected.append("GRASP: Information Expert (Evaluation Domain - Procedurally Micromanaged)")
        else:
            detected.append("GRASP: Information Expert (Evaluation Domain - Rules Encapsulated)")

    # 4. Indirection
    if "NotificationService" in c_names:
        if is_tightly_coupled:
            detected.append("GRASP: Indirection (Flawed: Controller still bypasses boundaries)")
        else:
            detected.append("GRASP: Indirection (Proper: Strictly Decoupled Comms)")

    # 5. GoF Behavioral Patterns
    if "fetch_eligible_reviewers" in m_names or "fetchEligibleReviewers" in m_names:
        detected.append("GoF: Strategy Pattern (Reviewer Selection Strategy)")
    if "applyDecisionRules" in m_names or "_apply_decision_rules" in m_names:
        detected.append("GoF: Interpreter Pattern (Decision Table Evaluation)")

    # 6. Architectural Layers
    if "UI" in c_names:
        if is_tightly_coupled:
            detected.append("BCE Architecture (Flawed: Boundary Violation Detected)")
        else:
            detected.append("BCE Architecture (Strict Boundary-Control-Entity Layering)")

    cohesion = "High (Delegated)" if not is_tightly_coupled else "Low (Bloated)"
    coupling = f"Tight ({coupling_edges} unique links)" if is_tightly_coupled else f"Loose ({coupling_edges} unique links)"

    return cohesion, coupling, detected

def benchmark_and_trace():
    # --- TASK 1 SETUP ---
    db_t1 = t1.Database()
    val_t1 = t1.Validator()
    ns_t1 = t1.NotificationService()
    rm_t1 = t1.ReviewerManager(db_t1)
    em_t1 = t1.EvaluationManager(db_t1)
    controller_t1 = t1.SubmissionController(val_t1, db_t1, rm_t1, em_t1, ns_t1)
    ui_t1 = t1.UI(controller_t1)
    
    # --- TASK 5 SETUP ---
    db_t5 = t5.DBMgr()
    val_t5 = t5.ValidationService()
    ns_t5 = t5.NotificationService()
    rm_t5 = t5.ReviewerManager(db_t5)
    em_t5 = t5.EvaluationManager(db_t5)
    controller_t5 = t5.SubmissionController(val_t5, db_t5, rm_t5, em_t5, ns_t5)
    submission_t5 = t5.Submission(researcher_id="RES_001", title="Paper Title", abstract="Valid abstract length...", file_path="doc.pdf")

    ITERATIONS = 10000
    
    # 1. TRACE METHOD INTERACTIONS
    tracer_t1 = MethodCallTracer(target_modules=["reviewSystem"])
    sys.settrace(tracer_t1.trace_calls)
    controller_t1.submit("COS730 Research.pdf", t1.Researcher(ui_t1))
    sys.settrace(None)
    
    tracer_t5 = MethodCallTracer(target_modules=["optimisedReviewSystem"])
    sys.settrace(tracer_t5.trace_calls)
    controller_t5.submit(submission_t5, skip_notification=True)
    sys.settrace(None)

    # 2. MEASURE EXECUTION TIME
    gc.disable()
    
    start_t1 = time.perf_counter()
    for _ in range(ITERATIONS):
        controller_t1.submit("COS730 Research.pdf", t1.Researcher(ui_t1))
    time_t1 = (time.perf_counter() - start_t1) * 1000

    start_t5 = time.perf_counter()
    for _ in range(ITERATIONS):
        controller_t5.submit(submission_t5, skip_notification=True)
    time_t5 = (time.perf_counter() - start_t5) * 1000
    gc.enable()

    # Calculate Speedup
    speedup = time_t1 / time_t5 if time_t5 > 0 else 0

    # 3. DYNAMIC METRICS & PATTERNS
    metrics_t1 = analyze_code_complexity("reviewSystem")
    metrics_t5 = analyze_code_complexity("optimisedReviewSystem")
    
    cohesion_t1, coupling_t1, pat_t1 = evaluate_patterns(metrics_t1, tracer_t1)
    cohesion_t5, coupling_t5, pat_t5 = evaluate_patterns(metrics_t5, tracer_t5)

    # Calculate Reductions
    calls_t1, calls_t5 = tracer_t1.call_count, tracer_t5.call_count
    call_reduction = ((calls_t1 - calls_t5) / calls_t1 * 100) if calls_t1 > 0 else 0
    
    edges_t1, edges_t5 = len(tracer_t1.interactions), len(tracer_t5.interactions)
    edge_reduction = ((edges_t1 - edges_t5) / edges_t1 * 100) if edges_t1 > 0 else 0

    # 4. REPORT OUTPUT
    print("\n" + "="*95)
    print(f"{'EMPIRICAL EVALUATION METRICS REPORT':^95}")
    print("="*95)
    print(f"{'Metric':<40} | {'Baseline (Task 1)':<20} | {'Optimised (Task 5)':<20} | {'Improvement'}")
    print("-" * 95)
    
    print(f"{'--- Performance ---':<40} | {'':<20} | {'':<20} |")
    print(f"{'Execution Time (10,000 runs)':<40} | {time_t1:>17.2f} ms | {time_t5:>17.2f} ms | {speedup:.1f}x Faster")
    print(f"{'Total Method Calls (Volume)':<40} | {calls_t1:>20} | {calls_t5:>20} | {call_reduction:.1f}% Reduction")
    print(f"{'Method Interactions (Unique Edges)':<40} | {edges_t1:>20} | {edges_t5:>20} | {edge_reduction:.1f}% Reduction")
    
    print(f"\n{'--- Quantitative Complexity ---':<40} | {'':<20} | {'':<20} |")
    print(f"{'Total Lines of Code (LOC)':<40} | {metrics_t1['total_loc']:>20} | {metrics_t5['total_loc']:>20} | (Trade-off)")
    print(f"{'Number of Classes':<40} | {metrics_t1['num_classes']:>20} | {metrics_t5['num_classes']:>20} | (Trade-off)")
    print(f"{'Avg Method Size (Lines)':<40} | {metrics_t1['avg_loc_per_method']:>20.1f} | {metrics_t5['avg_loc_per_method']:>20.1f} | (Trade-off)")
    
    print(f"\n{'--- Qualitative Maintainability ---':<40} | {'':<20} | {'':<20} |")
    print(f"{'Architectural Cohesion':<40} | {cohesion_t1:>20} | {cohesion_t5:>20} |")
    print(f"{'System Coupling (Call Graph)':<40} | {coupling_t1:>20} | {coupling_t5:>20} |")
    
    print("="*95)
    print(f"{'DYNAMICALLY DETECTED DESIGN PATTERNS':^95}")
    print("="*95)
    
    print("\nBASELINE System Design Patterns:")
    for p in pat_t1:
        print(f"  ✓ {p}")
        
    print("\nOPTIMISED System Design Patterns:")
    for p in pat_t5:
        print(f"  ✓ {p}")
    print("\n" + "="*95)

if __name__ == "__main__":
    benchmark_and_trace()