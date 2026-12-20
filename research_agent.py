
from typing import TypedDict
from langchain_ollama import ChatOllama
from ddgs import DDGS
from langgraph.graph import StateGraph, START, END


# 1. Connect to Llama
llm = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)


# 2. Define Workflow State
class ResearchState(TypedDict):

    topic: str
    plan: str
    research: list
    analysis: str
    verification: str
    report: str


# 3. Research Planner
def create_research_plan(topic):

    prompt = f"""
    Break this topic into exactly 5 research questions.

    Topic: {topic}

    Give exactly 5 numbered questions.
    Do not answer them.
    """

    response = llm.invoke(prompt)

    return response.content


# 4. Web Search
def search_web(query):

    search_results = []

    try:

        with DDGS() as ddgs:

            results = ddgs.text(
                query,
                max_results=5   
            )

            for result in results:

                search_results.append({
                    "title": result["title"],
                    "link": result["href"],
                    "description": result["body"]
                })

    except Exception as error:

        print("Search unavailable:", error)

    return search_results


# 5. Planner Node
def planner_node(state):
    print("\nCREATING RESEARCH PLAN...\n")
    plan = create_research_plan(state["topic"])
    print(plan)
    return {
        "plan": plan
    }


# 6. Research Node
def research_node(state):
    print("\nCOLLECTING RESEARCH...\n")
    all_research = []
    questions = state["plan"].split("\n")
    for question in questions:
        question = question.strip()
        if question and question[0].isdigit():
            question = question.split(".", 1)[-1].strip()
            print("Searching:", question)
            results = search_web(question[:100])
            all_research.extend(results)

    return {
        "research": all_research
    }


# 7. Analysis Node
def analysis_node(state):
    print("\nANALYSING RESEARCH...\n")
    research_text = ""

    for item in state["research"]:

        research_text += f"""
        Title: {item['title']}
        Description: {item['description']}
        Source: {item['link']}
        """

    prompt = f"""
    Analyse this research topic:

    {state['topic']}

    Research:
    {research_text}

    Provide:
    1. Key Findings
    2. Common Patterns
    3. Benefits and Opportunities
    4. Limitations and Risks
    5. Conclusion

    Use only supplied information.
    Do not invent facts.
    """

    response = llm.invoke(prompt)

    print(response.content)

    return {
        "analysis": response.content
    }


# 8. Verification Node
def verification_node(state):

    print("\nVERIFYING FINDINGS...\n")

    research_text = ""

    for item in state["research"]:

        research_text += f"""
        Title: {item['title']}
        Description: {item['description']}
        Source: {item['link']}
        """

    prompt = f"""
    Verify the following analysis using the
    supplied research information.

    Research:
    {research_text}

    Analysis:
    {state['analysis']}

    Divide the results into:

    1. Supported Claims
    2. Unsupported Claims
    3. Conflicting Information
    4. Claims Requiring Further Verification

    Do not invent facts.
    """

    response = llm.invoke(prompt)

    print(response.content)

    return {
        "verification": response.content
    }


# 9. Report Generation Node
def report_node(state):

    print("\nGENERATING FINAL REPORT...\n")

    sources = ""

    for item in state["research"]:

        sources += f"""
        - {item['title']}
          {item['link']}
        """

    prompt = f"""
    Write a detailed research report.

    Topic:
    {state['topic']}

    Analysis:
    {state['analysis']}

    Verification:
    {state['verification']}

    Sources:
    {sources}

    Include:

    1. Executive Summary
    2. Introduction
    3. Research Findings
    4. Benefits and Opportunities
    5. Limitations and Risks
    6. Fact Verification Results
    7. Conclusion
    8. References

    Do not invent facts or statistics.
    """

    response = llm.invoke(prompt)

    print(response.content)

    return {
        "report": response.content
    }


# 10. Build LangGraph Workflow
workflow = StateGraph(ResearchState)


# Add Nodes
workflow.add_node("planner", planner_node)
workflow.add_node("researcher", research_node)
workflow.add_node("analyst", analysis_node)
workflow.add_node("verifier", verification_node)
workflow.add_node("reporter", report_node)


# Connect Nodes
workflow.add_edge(START, "planner")
workflow.add_edge("planner", "researcher")
workflow.add_edge("researcher", "analyst")
workflow.add_edge("analyst", "verifier")
workflow.add_edge("verifier", "reporter")
workflow.add_edge("reporter", END)


# Compile Workflow
app = workflow.compile()



# 11. Run the Workflow

def run_research(topic):

    initial_state = {
        "topic": topic,
        "plan": "",
        "research": [],
        "analysis": "",
        "verification": "",
        "report": ""
    }

    result = app.invoke(initial_state)

    # Save Report
    with open("research_report.md", "w", encoding="utf-8") as file:

        file.write(result["report"])

    return result



