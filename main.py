import asyncio
import contextlib
import json
import uuid
import time
import base64
import os
import tempfile
import io
import bcrypt
from langchain_community.document_loaders import PyMuPDFLoader
from pathlib import Path
from typing import AsyncIterator
from uuid import uuid4
from loguru import logger

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel
from Database.mongo import MongoDBConnector
from fastapi.middleware.cors import CORSMiddleware
from langchain.agents import create_agent
from langchain.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableGenerator
from langgraph.checkpoint.memory import InMemorySaver
from schema import (
    FeedbackPayload,
    Interview, 
    Users,
    AuthRequest,
    ResumeAnalysis,
    EvaluateRequest,
    SetupInterviewRequest,
    SetupInterviewResponse,
    JDAnalysis,
)
from evaluator import Evaluator
from datetime import datetime, timezone
from agent import agent
from utils import merge_async_iters, get_today_str, to_mongo
from settings import settings


from deepgram import DeepgramSTT, DeepgramTTS
from elevenlabs_tts import ElevenLabsTTS

from events import (
    AgentTriggerEvent,
    AgentChunkEvent,
    AgentEndEvent,
    ToolCallEvent,
    ToolReturnEvent,
    VoiceAgentEvent,
    InterruptEvent,
    TTSChunkEvent,
    event_to_dict,
    )
    
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/interview")
async def stream_and_save(payload: Interview):
    mongo_payload = await to_mongo(payload)
    logger.info(f"Incoming interview save request for: {mongo_payload['id']}")
    
    try:
        collection = await MongoDBConnector.get_collection("interviews")
        
        # Extract messages so we can $push them separately
        messages = mongo_payload.pop("messages", [])
        
        # Build the atomic update query
        update_query = {"$setOnInsert": mongo_payload}
        if messages:
            update_query["$push"] = {"messages": {"$each": messages}}
            
        # Perform the upsert (Create if doesn't exist, otherwise just update)
        await collection.update_one(
            {"id": mongo_payload["id"]}, 
            update_query, 
            upsert=True
        )
    except Exception as e:
        logger.error(f"Failed to save interview: {e}")
        raise HTTPException(status_code=500, detail="Failed to save interview.")


@app.post("/feedback")
async def submit_feedback(payload: FeedbackPayload):
    """Append name + feedback to a backend-only text file."""

    entry = f"[{get_today_str()}] {payload.name}:\n{payload.feedback}\n{'─'*50}\n"
    try:
        await MongoDBConnector.save("feedback", payload)

        return {"status": "success"}
    except Exception as e:
        logger.error(f"Failed to log feedback: {e}")
        raise HTTPException(status_code=500, detail="Failed to save feedback.")

@app.post("/auth")
async def authenticate(payload: AuthRequest):
    logger.info(f"Sending auth request for email: {payload.email}")
    collection = await MongoDBConnector.get_collection("users")
    
    user = await collection.find_one({"email": payload.email})
    
    if user:
        stored_password = user.get("password")
        if not stored_password:
            raise HTTPException(status_code=401, detail="Invalid credentials")
            
        # Verify the password
        is_valid = False
        try:
            # Check bcrypt hash
            is_valid = bcrypt.checkpw(payload.password.encode('utf-8'), stored_password.encode('utf-8'))
        except ValueError:
            # Fallback for old plaintext passwords in the database during transition
            if stored_password == payload.password:
                is_valid = True
                
        if is_valid:
            return {"status": "success", "message": "Authenticated"}
        else:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    else:
        # Hash password for new user
        hashed_pw = bcrypt.hashpw(payload.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        new_user = Users(
            email=payload.email,
            password=hashed_pw,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        mongo_user = await to_mongo(new_user)
        await collection.insert_one(mongo_user)
        return {"status": "success", "message": "User created and authenticated"}

@app.post("/setup_interview", response_model=SetupInterviewResponse)
async def setup_interview(payload: SetupInterviewRequest):
    logger.info("Setting up interview...")
    
    # 1. Extract Resume Text
    resume_text = "N/A"
    if payload.resume_base64:
        try:
            pdf_bytes = base64.b64decode(payload.resume_base64)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(pdf_bytes)
                tmp_file_path = tmp_file.name
            try:
                loader = PyMuPDFLoader(tmp_file_path)
                docs = loader.load()
                resume_text = "\n".join(docs[i].page_content for i in range(len(docs)))
            finally:
                os.unlink(tmp_file_path)
        except Exception as e:
            logger.error(f"Failed to read resume PDF: {e}")
            
    # 2. Analyze Job Description
    job_requirements = None
    try:
        evaluator = Evaluator(interview_id="temp")
        jd_analysis = await evaluator.analyze_jd(payload.job_description)
        job_requirements = jd_analysis.model_dump()
    except Exception as e:
        logger.error(f"Failed to analyze JD: {e}")

    # 3. Create Interview Document
    interview_data = {
        "job_description": payload.job_description,
        "duration": payload.duration,
        "created_at": datetime.now(timezone.utc),
        "resume_text": resume_text,
        "job_requirements": job_requirements
    }
    
    # If the frontend provided an ID, use it. Otherwise generate a new one.
    interview_id = payload.interview_id if payload.interview_id else str(uuid.uuid4())
    interview_data["id"] = interview_id

    collection = await MongoDBConnector.get_collection("interviews")
    await collection.update_one(
        {"id": interview_id},
        {"$set": interview_data},
        upsert=True
    )
    
    return SetupInterviewResponse(interview_id=interview_id, status="success")

@app.post("/evaluate")
async def evaluate(payload: EvaluateRequest):
    try:
        collection = await MongoDBConnector.get_collection("interviews")
        interview = await collection.find_one({"id": payload.interview_id})
        
        if not interview:
            raise HTTPException(status_code=404, detail="Interview not found")
            
        resume_text = interview.get("resume_text", "N/A")
        job_req_dict = interview.get("job_requirements")
        
        if not job_req_dict:
            raise HTTPException(status_code=400, detail="Interview missing job requirements analysis")
            
        job_requirements = JDAnalysis(**job_req_dict)
        
        evaluator = Evaluator(interview_id=payload.interview_id)
        final_score, result = await evaluator.evaluate_resume(resume_text, job_requirements)
        
        # Save evaluation result to the DB
        await collection.update_one(
            {"id": payload.interview_id},
            {"$set": {
                "status": "completed", 
                "completed_at": datetime.now(timezone.utc),
                "evaluation_score": final_score,
                "evaluation_details": result.model_dump()
            }}
        )
        
        return {
            "status": "success",
            "score": final_score,
            "evaluation": result.model_dump()
        }
    except Exception as e:
        logger.error(f"Failed to evaluate interview: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class VoicePipeline:
    def __init__(self, job_description: str, resume: str, duration: int, time_left: int, job_requirements: dict = None):
        # Keeps track of whether this specific session has triggered the agent yet.
        # This prevents global state mutations that affect concurrent users.
        self.has_triggered = False
        self.trigger_completed = False if settings.AGENT_TRIGGER else True
        self.job_description = job_description
        self.resume = resume
        self.duration = duration
        self.time_left = time_left
        self.job_requirements = job_requirements

        self.stt_end_time = None
        self.first_agent_chunk_time = None

    async def _stt_stream(
            self,
            audio_stream: AsyncIterator[bytes],
        ) -> AsyncIterator[VoiceAgentEvent]:

        stt = DeepgramSTT()
        print("STT stream started")

        async def send_audio():
            """
            Background task that pumps audio chunks to Deepgram 
            """
            chunk_count = 0

            try:
                # Stream each audio chunk to deepgram as it arrives
                async for audio_chunk in audio_stream:
                    if not self.trigger_completed:
                        continue

                    if isinstance(audio_chunk, bytes):
                        await stt.send_audio(audio_chunk)
                    elif isinstance(audio_chunk, str):
                        # Handle the text signal
                        pass
            finally:
                await asyncio.sleep(0.2)  # wait for any final events
                await stt.close()

        # launch the audio task in the background

        send_task = asyncio.create_task(send_audio())
        #print(f"🚀 Background audio task created: {send_task}")

        try:
            if settings.AGENT_TRIGGER and not self.has_triggered:
                yield AgentTriggerEvent(text="START")
                self.has_triggered = True

            async for event in stt.receive_events():
                yield event
        
        finally:

            with contextlib.suppress(asyncio.CancelledError):
                send_task.cancel()
                await send_task

            await stt.close()



    async def _agent_stream(
            self,
            event_stream: AsyncIterator[VoiceAgentEvent]
    ) -> AsyncIterator[VoiceAgentEvent]:
        '''
        Processes STT events through the agent and yields VoiceAgentEvents
        '''

        thread_id = str(uuid4())  # unique ID for this conversation thread
        async for event in event_stream:
            yield event

            
            if event.type == "stt_output" or event.type == "agent_trigger":
                self.stt_end_time = time.perf_counter()
                self.first_agent_chunk_time = None
                buffer = []
                stream = agent.astream(
                    {"messages": [HumanMessage(content=event.text)],
                     "job_description": self.job_description,
                     "resume": self.resume,
                     "duration": self.duration,
                     "time_left": self.time_left,
                     "job_requirements": self.job_requirements},
                    {"configurable": {"thread_id": thread_id}},
                    stream_mode="messages"
                )


                async for message, metadata in stream:
                    # logger.info(f"Agent Message: {message}")
                    try:
                        if isinstance(message, AIMessage):
                            text_content = ""
                            
                            if isinstance(message.content, str):
                                text_content = message.content
                            elif isinstance(message.content, list) and len(message.content) > 0:
                                text_content = message.content[0].get('text', '')

                            if text_content:
                                if self.first_agent_chunk_time is None:
                                    self.first_agent_chunk_time = time.perf_counter()
                                    latency = self.first_agent_chunk_time - self.stt_end_time
                                    logger.info(f"⏱️ AGENT LATENCY (STT -> First LLM Token): {latency:.3f}s")
                                
                                logger.info(f"Agent Chunk: {text_content}")
                                yield AgentChunkEvent(text=text_content)
                                buffer.append(text_content)

                            if hasattr(message, "tool_calls") and message.tool_calls:
                                for tool_call in message.tool_calls:
                                    yield ToolCallEvent(
                                        id=tool_call["id"],
                                        tool_name=tool_call["name"],
                                        arguments=tool_call["args"]
                                    )

                        if isinstance(message, ToolMessage):
                            yield ToolReturnEvent(
                                id=message.tool_call_id,
                                tool_name=message.name,
                                return_value=str(message.content) if message.content else ""
                            )

                    except IndexError:
                        logger.error(f"IndexError: {message.content}")

                if buffer:
                    logger.info(f"Agent End: {''.join(buffer)}")
                    yield AgentEndEvent(text="".join(buffer))


    async def _tts_stream(
            self,
            event_stream: AsyncIterator[VoiceAgentEvent]
    ) -> AsyncIterator[VoiceAgentEvent]:
        
        tts = DeepgramTTS()

        async def process_upstream():

            try:
                async for event in event_stream:
                    yield event

                    if event.type == "agent_chunk":
                        # Send text chunks to TTS as they arrive! (True streaming)
                        await tts.send_text(event.text)
                        
                    elif event.type == "agent_end":
                        await tts.flush()
                        if not self.trigger_completed:
                            # Delay unlocking trigger_completed to allow TTS audio chunks to finish playing out
                            async def _mark_trigger_done():
                                await asyncio.sleep(2.0)
                                self.trigger_completed = True
                                logger.info("✅ Initial agent trigger greeting audio playback completed.")
                            asyncio.create_task(_mark_trigger_done())

                    elif event.type == "interrupt":
                        # BARGE-IN: User is speaking, so we shut up.
                        await tts.clear()

                    else:
                        pass

            except Exception as e:
                logger.error(f"Error while processing text: {e}")
                raise
            finally:
                await asyncio.sleep(0.2)
                await tts.close()

        

        try:
            first_audio_chunk = True
            async for events in merge_async_iters(process_upstream(), tts.receive_events()):
                if isinstance(events, TTSChunkEvent) and first_audio_chunk:
                    if self.first_agent_chunk_time:
                        tts_latency = time.perf_counter() - self.first_agent_chunk_time
                        logger.info(f"⏱️ TTS LATENCY (First LLM Token -> First Audio Byte): {tts_latency:.3f}s")
                    if self.stt_end_time:
                        total_latency = time.perf_counter() - self.stt_end_time
                        logger.info(f"⏱️ TOTAL PIPELINE LATENCY: {total_latency:.3f}s")
                    first_audio_chunk = False
                    
                yield events

        finally:
            await tts.close()

    def get_runnable(self):
        return (RunnableGenerator(self._stt_stream) | RunnableGenerator(self._agent_stream) | RunnableGenerator(self._tts_stream))

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    logger.info("✅ WebSocket client connected")
    await websocket.accept()
    logger.info("🤝 WebSocket accepted")

    async def websocket_audio_stream() -> AsyncIterator[bytes]:
        while True:
            try:
                message = await websocket.receive()
                if message.get("type") == "websocket.disconnect":
                    logger.info("Client disconnected gracefully")
                    break
                if "bytes" in message and message.get("bytes"):
                    yield message["bytes"]
                elif "text" in message and message.get("text"):
                    data = json.loads(message["text"])
                    if data.get("type") == "time_update":
                        voice_pipeline.duration = data.get("duration", voice_pipeline.duration)
                        voice_pipeline.time_left = data.get("time_left", voice_pipeline.time_left)
            except WebSocketDisconnect:
                # This is expected! It means the user clicked "End Session"
                logger.info("Client disconnected gracefully")
                break  # Break the loop to stop processing
            except RuntimeError as e:
                # Catch specific RuntimeErrors, although we've avoided it now
                logger.error(f"RuntimeError receiving audio: {e}")
                break
            except Exception as e:
                logger.error(f"Unexpected error receiving audio: {e}")
                break

    data = await websocket.receive_json()
    logger.info(f"Received data keys: {list(data.keys())}")
    
    interview_id = data.get("interview_id")
    
    if interview_id:
        logger.info("Interview ID gotten")
        collection = await MongoDBConnector.get_collection("interviews")
        interview = await collection.find_one({"id": interview_id})
        if interview:
            logger.info("interview found")
            resume_text = interview.get("resume_text", "N/A")
            job_description = interview.get("job_description", "")
            duration = interview.get("duration", 0)
            time_left = data.get("time_left", duration)
            job_requirements = interview.get("job_requirements", None)
        else:
            logger.warning("Interview ID provided but not found in DB.")
            resume_text = "N/A"
            job_description = ""
            duration = 0
            time_left = 0
            job_requirements = None
    else:
        # Fallback for old clients
        resume_text = "N/A"
        try:
            if "resume_base64" in data and data["resume_base64"]:
                pdf_bytes = base64.b64decode(data["resume_base64"])
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                    tmp_file.write(pdf_bytes)
                    tmp_file_path = tmp_file.name
                try:
                    loader = PyMuPDFLoader(tmp_file_path)
                    docs = loader.load()
                    resume_text = "\n".join(docs[i].page_content for i in range(len(docs)))
                    logger.info("Successfully extracted resume text securely.")
                finally:
                    os.unlink(tmp_file_path)
        except Exception as e:
            logger.error(f"Failed to read resume PDF: {e}")
            resume_text = "N/A"

        job_description = data.get("job_description", "")
        duration = data.get("duration", 0)
        time_left = data.get("time_left", 0)
        job_requirements = data.get("job_requirements", None)

    voice_pipeline = VoicePipeline(
        job_description=job_description, 
        resume=resume_text,
        duration=duration, 
        time_left=time_left,
        job_requirements=job_requirements
    )
    
    output_stream = voice_pipeline.get_runnable().atransform(websocket_audio_stream())

    try:
        async for event in output_stream:
            await websocket.send_json(event_to_dict(event))
    finally:
        pass

if __name__ == "__main__":
    uvicorn.run("main:app",
                host="0.0.0.0",
                port=8000,
                reload=settings.is_development)