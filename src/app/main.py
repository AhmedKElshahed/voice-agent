import os
import io # Make sure this is imported
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from elevenlabs.client import ElevenLabs

# Import our EthanAgent
from src.app.core.agent import EthanAgent

# Load environment variables
load_dotenv()

app = FastAPI(title="Project Ethan Agent", version="1.0.0")

# --- Initialize Clients and Agent ---
print("Initializing agent and clients...")
agent = EthanAgent()
elevenlabs_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
print("Initialization complete.")


# --- Pydantic Model for the request body ---
class TTSRequest(BaseModel):
    text: str

# --- Web Page Endpoint ---
@app.get("/")
async def get_test_page():
    return FileResponse("src/app/index.html")

# --- UPDATED Text-to-Speech Test Endpoint ---
import os
import io
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from elevenlabs.client import ElevenLabs

# Import our EthanAgent
from src.app.core.agent import EthanAgent

# Load environment variables
load_dotenv()

app = FastAPI(title="Project Ethan Agent", version="1.0.0")

# --- Initialize Clients and Agent ---
print("Initializing agent and clients...")
agent = EthanAgent()
elevenlabs_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
print("Initialization complete.")


# --- Pydantic Model for the request body ---
class TTSRequest(BaseModel):
    text: str

# --- Web Page Endpoint ---
@app.get("/")
async def get_test_page():
    return FileResponse("src/app/index.html")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)

# @app.post("/api/tts-test")
# async def text_to_speech_endpoint(request: TTSRequest):
#     """
#     Receives text, gets a response from the agent, converts it to speech
#     using ElevenLabs' .convert() method, and returns the full audio file.
#     """
#     try:
#         print(f"Received query: {request.text}")
        
#         agent_response_stream = agent.invoke(request.text)
#         agent_response_text = "".join(list(agent_response_stream))
#         print(f"Agent response (full text): {agent_response_text}")

#         # We are using the specific voice_id for "Rachel" instead of her name.
#         audio_data = elevenlabs_client.text_to_speech.convert(
#             text=agent_response_text,
#             voice_id="21m00Tcm4TlvDq8ikWAM" # This is the ID for the voice "Rachel"
#         )
        
#         audio_stream_generator = audio_data
#         full_audio_data = b"".join([chunk for chunk in audio_stream_generator])
        
#         audio_buffer = io.BytesIO(full_audio_data)
#         return StreamingResponse(audio_buffer, media_type="audio/mpeg")

#     except Exception as e:
#         print(f"An error occurred: {e}")
#         return {"error": str(e)}, 500


@app.post("/api/tts-test")
async def text_to_speech_endpoint(request: TTSRequest):
    """
    Receives text, gets a streaming response from the agent, assembles the full
    text, and then streams the synthesized audio back.
    """
    try:
        print(f"Received query: {request.text}")
        
        # 1. Get the streaming generator from the agent
        agent_response_stream = agent.invoke(request.text)

        # --- THIS IS THE FIX ---
        # 2. Assemble the complete sentence from the text stream.
        agent_response_text = "".join([chunk for chunk in agent_response_stream])
        print(f"Agent response (full text): {agent_response_text}")

        # 3. Send the complete text to the ElevenLabs streaming endpoint.
        audio_stream = elevenlabs_client.text_to_speech.stream(
            text=agent_response_text,
            voice_id="21m00Tcm4TlvDq8ikWAM" # Rachel
        )

        # 4. Stream the resulting audio chunks back to the client.
        return StreamingResponse(audio_stream, media_type="audio/mpeg")

    except Exception as e:
        print(f"An error occurred: {e}")
        return {"error": str(e)}, 500