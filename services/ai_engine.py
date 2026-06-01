from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.chat_history import InMemoryChatMessageHistory
from core.config import OPENROUTER_API_KEY
from models.schemas import CustomerIntent

chat_model = ChatOpenAI(
    model="qwen/qwen-2.5-72b-instruct", 
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    temperature=0.1,
    max_tokens=500,
    model_kwargs={"max_completion_tokens": 500}
)

intent_analyzer = chat_model.with_structured_output(CustomerIntent)
store_histories = {}

def get_session_history(session_id: str):
    if session_id not in store_histories:
        store_histories[session_id] = InMemoryChatMessageHistory()
    return store_histories[session_id]

prompt = ChatPromptTemplate.from_messages([
    ("system", "{system_instruction}\n\nسياق إضافي:\n{retrieved_context}"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{customer_query}")
])

chain = prompt | chat_model

chain_with_memory = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="customer_query",
    history_messages_key="history",
)