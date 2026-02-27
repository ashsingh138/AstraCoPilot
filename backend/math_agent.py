from langchain_experimental.utilities import PythonREPL

def execute_math(code: str):
    repl = PythonREPL()
    try:
        
        result = repl.run(code)
        return result
    except Exception as e:
        return f"Error executing math: {str(e)}"