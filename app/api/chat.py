from fastapi import APIRouter,HTTPException
import anthropic
import logging
from app.schemas.chat import ChatRequest,ChatResponse
from app.agent.loop import run_agent

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])

@router.post("/chat",response_model=ChatResponse)
async def chat(payload:ChatRequest):
    try:    
        resp = await run_agent(payload.message,payload.session_id)
    except anthropic.APIConnectionError:
        logger.exception("exception from network connection")
        raise HTTPException(status_code=503, detail=" network error check with your connection. ")
    except anthropic.RateLimitError as e :
        retry_after = e.response.headers.get("retry-after")
        logger.warning("upstream ratelimitted retry_after=%s")
        raise HTTPException(status_code=503,detail= "too many tries, please retry shortly.",
                    headers={"Retry-After": retry_after} if retry_after else None)
    except (anthropic.APIStatusError,anthropic.APIResponseValidationError) :
        logger.exception("exception from anthropic")
        raise HTTPException(status_code=502, detail=" error from anthro.")
    except Exception as other_exception:
        logger.exception("exception caused from general bugs.")
        raise HTTPException(status_code=500, detail= "other exceptions" )
    return ChatResponse(reply=resp)
