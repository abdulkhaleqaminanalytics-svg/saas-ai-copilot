from pydantic import BaseModel, Field
from typing import Optional

class AgentConfig(BaseModel):
    store_name: str
    agent_name: str
    tone: str
    fallback_message: str

class ChatRequest(BaseModel):
    store_id: str
    customer_phone: str
    message: str

class CustomerIntent(BaseModel):
    sentiment: str = Field(description="طبيعي أو غاضب")
    intent: str = Field(description="دعم أو تسوق أو تتبع_طلب")
    extracted_order_id: Optional[str] = Field(default=None)