import os 
from typing import TypedDict

# Lets create the state first 

class pipelinestate(TypedDict):
     raw_input : str
     edited_text : str
     script_text : str
     final_output : str


from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
     model="openai/gpt-oss-20b",
     temperature=0.7
)

# Editor node
def editor_node(state: pipelinestate) -> dict:
     """Stage 1: Cleans up grammar , removes typos, and refines the tone."""

     prompt=(
          "You are an expert copyeditor. Clean up the following raw text. "
          "Fix any grammatical errors, spelling mistakes, and smooth out the transitions."
          "while keeping the core message intact. Return only the edited text. \n\n"
          f"Text:\n{state['raw_input']}"
     )
     response=llm.invoke(prompt)

     return {"edited_text": response.content.strip()}

# Scriptwriter node
def scriptwriter_node(state: pipelinestate) -> dict:
     """Stage 2: Converts the edited text into a script format suitable for video production."""

     prompt=(
          "You are a professional scriptwriter. Convert the following edited text into a script format suitable for video production. "
          "Ensure that the script is engaging, clear, and follows a logical flow. "
          "Return only the script text.\n\n"
          f"Edited Text:\n{state['edited_text']}"
     )
     response=llm.invoke(prompt)

     return {"script_text": response.content.strip()}

# translator node
def translator_node(state: pipelinestate) -> dict:
     """Stage 3: Translates the script into Spanish while maintaining the original meaning and tone."""

     prompt=(
          "You are an expert localier for the Indian market. Take the following script and translate it into natural flowing Hinglish while maintaining the original meaning and tone. "
          "Do not simply translate word-for-word; instead, adapt the content to resonate with the target audience. "
          "Return only the translated script text.\n\n"
          f"Script Text:\n{state['script_text']}"
     )
     response=llm.invoke(prompt)

     return {"final_output": response.content.strip()}


#Now your states and nodes are ready and now it is time to create the graph
# and for creating the graph you will have to connect these nodes for that you have to use the edges
# edges are very important to create the workflows

from langgraph.graph import StateGraph, START, END

# create the graph
graph = StateGraph(pipelinestate)

# add the nodes to the graph

graph.add_node("editor", editor_node)
graph.add_node("scriptwriter", scriptwriter_node) 
graph.add_node("translator", translator_node) 

# Add edges (sequential flow -> one after another)

graph.add_edge(START, "editor")
graph.add_edge("editor", "scriptwriter")
graph.add_edge("scriptwriter", "translator")
graph.add_edge("translator", END)



# compile the graph

app=graph.compile()
result=app.invoke({
     "raw_input": "Osho says... Sunglasess remain on my forehead and forehead is against the city."})

#output
print("Your results are: - \n\n")
print(result['final_output'])