from fastapi.openapi.utils import status_code_ranges
from fastapi import status
import os

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from dotenv import load_dotenv
from supabase import create_client, Client
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials



load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


app = FastAPI()
security = HTTPBearer()



class RegisterRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
  email:str
  password:str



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


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        response = supabase.auth.get_claims(jwt=token)

        return response["claims"]

    except Exception as e:
        print("AUTH ERROR:", repr(e))

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

@app.get("/profile")
def profile(current_user=Depends(get_current_user)):

    return {
        "message": "You are authenticated",
        "claims": current_user
    }



@app.get("/")
def home():
    return {"message": "FastAPI + Supabase Auth"}

@app.get("/profile")
def profile(current_user=Depends(get_current_user)):

    return {
        "message": "You are authenticated",
        "user_id": current_user["sub"],
        "email": current_user["email"]
    }