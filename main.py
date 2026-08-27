from fastapi.openapi.utils import status_code_ranges
from fastapi import status
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from supabase import create_client, Client


# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Create Supabase client
supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


app = FastAPI()


# Request model
class RegisterRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
  email:str
  password:str



# Register endpoint
@app.post("/register")
def register_user(data: RegisterRequest):

    try:
        response = supabase.auth.sign_up({
            "email": data.email,
            "password": data.password
        })

        return {
            "message": "User registered successfully",
            "user_id": response.user.id if response.user else None
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@app.post("/login")
def login_user(data:LoginRequest):
  try:
    response = supabase.auth.sign_in_with_password({
      "email":data.email,
      "password":data.password
      })

    return{
        "message": "Login successful",
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token
      }

  except Exception as e:
    raise HTTPException(
      status_code=401,
      detail= str(e)
    )


@app.get("/")
def home():
    return {"message": "FastAPI + Supabase Auth"}