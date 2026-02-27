import os
from dotenv import load_dotenv


load_dotenv()

from langchain_groq import ChatGroq
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.tools import Tool 
from langchain_core.prompts import PromptTemplate
from math_agent import execute_math


embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")


llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

vectorstore = None
agent_executor = None

def create_vectorstore(chunks):
    global vectorstore, agent_executor
    vectorstore = FAISS.from_documents(chunks, embeddings)
    
    # Tool 1: The RAG Searcher
    def search_literature(query):
        docs = vectorstore.similarity_search(query, k=3)
        return "\n\n".join([f"Source: {d.metadata.get('source', 'Unknown')} | Text: {d.page_content}" for d in docs])

    literature_tool = Tool(
        name="LiteratureSearch",
        func=search_literature,
        description="Use this to search the uploaded paper for formulas, methodologies, or text."
    )

    # Tool 2: The Math Engine
    math_tool = Tool(
        name="MathExecutor",
        func=execute_math,
        description="Use this to execute Python code to solve math equations. Input must be raw, valid Python code. Print the final result."
    )

    tools = [literature_tool, math_tool]
    
    template = '''Answer the following questions as best you can. You are an expert Research Copilot.
    1. If the user asks for a concept or formula, use LiteratureSearch.
    2. If the user asks for a calculation, FIRST use LiteratureSearch to find the formula, THEN write Python code to calculate it using MathExecutor.
    
    You have access to the following tools:

    {tools}

    Use the following format:

    Question: the input question you must answer
    Thought: you should always think about what to do
    Action: the action to take, should be one of [{tool_names}]
    Action Input: the input to the action
    Observation: the result of the action
    ... (this Thought/Action/Action Input/Observation can repeat N times)
    Thought: I now know the final answer
    Final Answer: the final answer to the original input question

    Begin!

    Question: {input}
    Thought:{agent_scratchpad}'''

    prompt = PromptTemplate.from_template(template)

    # Initialize the Agent 
    agent = create_react_agent(llm, tools, prompt)
    
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

def get_answer(query):
    global agent_executor
    if not agent_executor:
        return {"answer": "Please upload a document first.", "sources": []}

    try:
        response = agent_executor.invoke({"input": query})
        return {
            "answer": response["output"],
            "sources": ["Citations are embedded directly in the answer above."]
        }
    except Exception as e:
         return {
            "answer": f"Agent encountered an error: {str(e)}",
            "sources": []
        }