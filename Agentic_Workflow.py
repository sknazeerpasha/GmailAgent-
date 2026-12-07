from langgraph.graph import StateGraph,START,END
from state import State
from Agents.gmail_agent import gmail_agent
from Agents.general_agent import no_gmail_agent
from Agents.task_router_agent import task_router_agent,task_decider_agent
from Agents.memory_manager_agent import memory_manager_agent
# Send mail 
from Helperfunctions.email_info_extractor_fromquery import email_info_extractor
from Helperfunctions.email_writer import draft_generator
from Agents.HITL import human_approval
from Tools.send_emails import SEND_EMAIL
from Helperfunctions.approval_router import approval_router
from Agents.memory_response_agent import memory_response
from Agents.memory_manager_router import memory_manager_router
from Agents.gmail_agent_router import gamail_agent_router
from Tools.read_emails import READ_EMAILS
from Tools.summarize_emails import SUMMARIZER
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
import grandalf



graph=StateGraph(State)

graph.add_node('gmail_agent_node',gmail_agent)
graph.add_node('no_gmail_agent_node',no_gmail_agent)
graph.add_node('task_decider_agent_node',task_decider_agent)
graph.add_node('memory_manager_agent_node',memory_manager_agent)
graph.add_node('memory_response_node',memory_response)
# Read_email
graph.add_node('read_email_node',READ_EMAILS)
#summarize email
graph.add_node('summarize_email_node',SUMMARIZER)
# send email nodes
graph.add_node('email_info_extractor_node',email_info_extractor)
graph.add_node('draft_generator_node',draft_generator)
graph.add_node('human_approval_node',human_approval)
graph.add_node('send_email_node',SEND_EMAIL)


graph.set_entry_point('task_decider_agent_node')
# Decision point 1
graph.add_conditional_edges(
    'task_decider_agent_node',

    task_router_agent,
    {
        'gmail_agent':'memory_manager_agent_node',
        'no_gmail_agent':'no_gmail_agent_node'
    }
)
# Decision point 2
graph.add_conditional_edges(
    'memory_manager_agent_node',
    memory_manager_router,
    {
       'hit_memory':'memory_response_node',
       'call gmail':'gmail_agent_node'
    }
    
)
# Decision point 3
graph.add_conditional_edges(
    'gmail_agent_node',
    gamail_agent_router,
    {
        'read_email':'read_email_node',
        'send_email':'email_info_extractor_node',
        'summarize_email':'summarize_email_node'
    }
)
# Decision point 4
graph.add_conditional_edges(
    'human_approval_node',
    approval_router,
    {
        'send_email':'send_email_node',
        'edit':'draft_generator_node',
        'cancel':END
    }
    
)

graph.add_edge('no_gmail_agent_node',END)
graph.add_edge('memory_response_node',END)
graph.add_edge('read_email_node',END)
graph.add_edge('summarize_email_node',END)

# send email tool
graph.add_edge('email_info_extractor_node','draft_generator_node')
graph.add_edge('draft_generator_node','human_approval_node')
graph.add_edge('send_email_node',END)

conn=sqlite3.connect(
    'checkpoint.db',
    check_same_thread=False
)
#creating the checkpointer
checkpointer=SqliteSaver(conn)
workflow=graph.compile(checkpointer=checkpointer)
print("=" * 80)
print("GRAPH STRUCTURE")
print("=" * 80)
print(workflow.get_graph().draw_ascii())
print("=" * 80)
