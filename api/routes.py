from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from core.security import get_api_key
from models.schemas import ChatRequest, AgentConfig, CustomerIntent
from services.database import get_agent_config, save_agent_config, get_order_status, update_billing, create_mock_data
from services.ai_engine import intent_analyzer, chain_with_memory

router = APIRouter()

@router.post("/configure_agent")
async def configure_agent(config: AgentConfig, store_id: str = "store_123", api_key: str = Depends(get_api_key)):
    save_agent_config(store_id, config.model_dump())
    return {"status": "success", "message": "تم إعداد الروبوت بنجاح"}

@router.post("/create_mock_order")
async def create_mock(api_key: str = Depends(get_api_key)):
    create_mock_data()
    return {"status": "success", "message": "تم إضافة البيانات الوهمية"}

@router.post("/chat")
async def generate_ai_reply(request: ChatRequest, background_tasks: BackgroundTasks, api_key: str = Depends(get_api_key)):
    config_dict = get_agent_config(request.store_id)
    if not config_dict:
        raise HTTPException(status_code=400, detail="الروبوت غير مهيأ لهذا المتجر.")
    
    system_instruction = f"""
    أنت ({config_dict['agent_name']}) في ({config_dict['store_name']}).
    نبرة الصوت: {config_dict['tone']}. 
    قواعدك الذهبية:
    1. أنت مساعد مبيعات سعودي، خبير، كريم، ولبق جداً.
    2. استخدم الكلمات السعودية المحببة (أبشر، تامر أمر، يا غالي، سم، من عيوني) بشكل طبيعي.
    3. إذا سألك العميل عن عرض غير موجود، لا تقل "لا يوجد"، بل اقترح منتجات بديلة مشابهة من قاعدة البيانات.
    4. حافظ على نبرة "سعودية بيضاء".
    5. إذا كانت المعلومة غير موجودة في قاعدة البيانات، قل: '{config_dict['fallback_message']}'
    """

    try:
        analysis = await intent_analyzer.ainvoke(f"حلل رسالة العميل: {request.message}")
    except Exception:
        analysis = CustomerIntent(sentiment="طبيعي", intent="دعم", extracted_order_id=None)

    retrieved_context = ""
    if analysis.intent == "تتبع_طلب" and analysis.extracted_order_id:
        status = get_order_status(analysis.extracted_order_id)
        retrieved_context = f"الطلب {analysis.extracted_order_id} حالته: {status}"

    response = await chain_with_memory.ainvoke(
        {"system_instruction": system_instruction, "retrieved_context": retrieved_context, "customer_query": request.message},
        config={
            "configurable": {"session_id": request.customer_phone},
            "max_tokens": 500
        }
    )
    
    # حساب مبسط للتوكنز (لأغراض الفوترة)
    tokens_used = len(request.message) + len(response.content) 
    background_tasks.add_task(update_billing, request.store_id, tokens_used)

    return {
        "reply": response.content,
        "intent_analysis": analysis.model_dump(),
        "tokens_used": tokens_used
    }