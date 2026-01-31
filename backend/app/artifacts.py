from app.llm import call_llm
def _ctx(goal, context): return f"GOAL:\n{goal}\n\nCONTEXT:\n{context}"

def generate_hld(goal, context): return call_llm(f"Generate an HLD with clear headings.\n{_ctx(goal, context)}")
def generate_lld(goal, context): return call_llm(f"Generate an LLD with implementation details.\n{_ctx(goal, context)}")
def generate_tsa(goal, context): return call_llm(f"Generate a TSA with integrations/deployment/ADRs.\n{_ctx(goal, context)}")
def migration_plan(goal, context): return call_llm(f"Create a Migration Plan with waves/cutover/rollback.\n{_ctx(goal, context)}")
def validation_strategy(goal, context): return call_llm(f"Create a Validation Strategy with acceptance criteria.\n{_ctx(goal, context)}")
def org_chart(goal, context): return call_llm(f"Create an Org Chart + RACI.\n{_ctx(goal, context)}")
def workflow(goal, context): return call_llm(f"Create a workflow incl. Mermaid fenced as ```mermaid ... ```\n{_ctx(goal, context)}")
def dataflow(goal, context): return call_llm(f"Create a dataflow incl. Mermaid fenced as ```mermaid ... ```\n{_ctx(goal, context)}")
def review_pack(goal, context): return call_llm(f"Create an architecture review pack/checklist.\n{_ctx(goal, context)}")
