# issue-007 — AgentState Definition & LangGraph Graph Skeleton

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-002, issue-003

## Description

Define the `AgentState` TypedDict and wire the full LangGraph `StateGraph` with all 8 nodes as stubs (functions that return state unchanged). Wire all edges including conditional routing. Attach the PostgreSQL checkpointer. The slice is complete when the graph compiles, a thread can be invoked, state persists to PostgreSQL, and a second invocation on the same thread_id resumes correctly — all before any node does real work.

## Acceptance Criteria

- [ ] `agents/ecrf/state.py` — `AgentState` TypedDict with all 15 fields from PRD Section 6.1 (study_id, document_id, protocol_text, protocol_chunks, cdash_context, exemplar_context, extracted_fields, validated_fields, pending_review, approved_fields, correction_context, rave_ecrf_id, iteration_count, session_id, error)
- [ ] `agents/ecrf/nodes.py` — 8 stub node functions: `pdf_ingest`, `rag_retrieval`, `llm_extraction`, `validation`, `interrupt_for_review`, `rework`, `rave_push`, `feedback_embed` — each accepts `AgentState` and returns `AgentState` unchanged
- [ ] `agents/ecrf/graph.py` — `StateGraph` with all nodes added, all edges wired including conditional edge from `validation` to `interrupt_for_review` or `rave_push`, conditional edge from `interrupt_for_review` to `rework` or `rave_push`
- [ ] PostgreSQL checkpointer (`langgraph-checkpoint-postgres`) configured and passed to `graph.compile(checkpointer=checkpointer)`
- [ ] `pytest tests/test_graph_structure.py` passes — asserts all 8 node names present, graph compiles without error, `graph.get_graph().nodes` returns expected set
- [ ] `pytest tests/test_checkpointer.py` passes — invokes graph with `thread_id`, then asserts `graph.get_state({"configurable": {"thread_id": ...}})` returns non-None state; simulates process restart by re-creating graph object and asserting state still retrievable

## Test

```
tests/test_graph_structure.py
  - test_graph_compiles
  - test_all_8_nodes_present
  - test_conditional_edges_wired

tests/test_checkpointer.py
  - test_state_persists_after_invoke
  - test_state_retrievable_after_graph_reinitialisation
```

## Out of Scope

- Node implementations (issues 008–015)
- FastAPI route wiring (issues 016–020)
