# This code assembles and compiles your individual components into an executable LangGraph state machine (dispute_app) that coordinates data flow through a linear, multi-step dispute evaluation pipeline.

from langgraph.graph import StateGraph, START, END
from src.graph.state import DisputeState
from src.graph.nodes import (
    extract_evidence_node,
    evaluate_discrepancies_node,
    make_decision_node,
)


def build_dispute_workflow():
    """
    Assembles and compiles the LangGraph dispute decision state machine.
    """
    workflow = StateGraph(DisputeState)

    # 1. Add Processing Nodes
    workflow.add_node("extract_evidence", extract_evidence_node) # Runs the Gemini Vision OCR extraction
    workflow.add_node("evaluate_discrepancies", evaluate_discrepancies_node) # Executes deterministic string and numeric comparison checks.
    workflow.add_node("make_decision", make_decision_node) # Evaluates confidence scores and mismatch flags to generate the final verdict.

    # 2. Define Execution Edges, Establishes the directed control flow between nodes.
    workflow.add_edge(START, "extract_evidence")
    workflow.add_edge("extract_evidence", "evaluate_discrepancies")
    workflow.add_edge("evaluate_discrepancies", "make_decision")
    workflow.add_edge("make_decision", END)

    # 3. Compile Workflow Graph
    app = workflow.compile() # Validates graph connectivity, ensures there are no orphan nodes or broken links, and converts the layout into a runnable app object.
    return app


# Instantiated compiled application entry point
dispute_app = build_dispute_workflow() # Instantiates the compiled application so it can be imported anywhere in your system and executed.
