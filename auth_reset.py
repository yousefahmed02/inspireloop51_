import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import APIRouter, HTTPException, BackgroundTasks
from starlette.exceptions import HTTPException as StarletteHTTPException
from pydantic import BaseModel, EmailStr
# 1. Import your database connection session
from database import SessionLocal  # Adjust 'database' if your file is named differently
from auth_utils import hash_password
# 2. Import your User model so you can query the table
from models import User            # Adjust 'models' if your file is named differently

# 3. Ensure these are also imported or defined in this file

# (Make sure otp_store = {} and your EmailRequest class are defined here too)

# Use APIRouter instead of FastAPI()
router = APIRouter(prefix="", tags=["password-reset"])

# --- MOCK DB & STORAGE ---
# Replace 'users_db' with your actual database calls later
users_db = {"user@example.com": {"password": "oldpassword123"}}
otp_store = {} 

# --- MODELS ---
class EmailRequest(BaseModel):
    email: EmailStr

class VerifyOTPRequest(BaseModel):
    email: EmailStr
    code: str

class ResetPasswordRequest(BaseModel):
    email: EmailStr
    code: str
    new_password: str

# --- EMAIL LOGIC ---
def send_reset_email(email_to: str, code: str):
    SENDER_EMAIL = "yoyoahmed2002@gmail.com"
    SENDER_PASSWORD = "rnuo unge qwje jdza" 
    
    msg = MIMEMultipart("alternative")
    msg['Subject'] = "✦ Your Inspire Loop Verification Code"
    msg['From'] = f"Inspire Loop <{SENDER_EMAIL}>"
    msg['To'] = email_to

    # This is the modern HTML template
    html = f"""
<html>
  <body style="
    margin:0;
    padding:0;
    font-family: 'Inter', sans-serif;
    background:
      radial-gradient(circle at 20% 20%, rgba(192,132,252,0.15), transparent 40%),
      radial-gradient(circle at 80% 0%, rgba(59,130,246,0.12), transparent 40%),
      radial-gradient(circle at 50% 100%, rgba(236,72,153,0.10), transparent 50%),
      #0b0b10;
    color:#ffffff;
  ">
    <div style="padding:40px 20px;">
      
      <div style="
        max-width:420px;
        margin:auto;
        padding:35px 30px;
        border-radius:24px;
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 10px 40px rgba(0,0,0,0.6);
        text-align:center;
      ">

        <h2 style="
          margin:0 0 15px;
          font-size:12px;
          letter-spacing:3px;
          text-transform:uppercase;
          color:#c084fc;
        ">
          Inspire Loop
        </h2>

        <h1 style="
          font-size:26px;
          margin:0 0 10px;
          font-weight:600;
        ">
          Reset your password
        </h1>

        <p style="
          font-size:14px;
          color:rgba(255,255,255,0.6);
          line-height:1.6;
          margin-bottom:25px;
        ">
          Use the verification code below to continue. This code expires in 10 minutes.
        </p>

        <div style="
          margin:25px 0;
          padding:18px;
          border-radius:16px;
          background: rgba(192,132,252,0.08);
          border: 1px solid rgba(192,132,252,0.25);
          box-shadow: inset 0 0 20px rgba(192,132,252,0.15);
        ">
          <span style="
            font-size:34px;
            font-weight:800;
            letter-spacing:12px;
            color:#c084fc;
          ">
            {code}
          </span>
        </div>

        <div style="
          height:1px;
          width:100%;
          background: linear-gradient(to right, transparent, rgba(255,255,255,0.15), transparent);
          margin:25px 0;
        "></div>

        <p style="
          font-size:12px;
          color:rgba(255,255,255,0.5);
          margin-bottom:10px;
        ">
          If you didn’t request this, you can safely ignore this email.
        </p>

        <p style="
          font-size:11px;
          color:rgba(255,255,255,0.35);
        ">
          ✦ Built for creators — stay in the loop
        </p>

      </div>
    </div>
  </body>
</html>
    """
    
    msg.attach(MIMEText(html, "html"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
            print(f"✅ Reset email sent to {email_to}")
    except Exception as e:
        
        print(f"❌ Error sending email: {e}")
@router.post("/request-reset")
async def request_reset(req: EmailRequest, background_tasks: BackgroundTasks):
    print(f"DEBUG: Processing request for: {req.email}")
    
    # 1. Standardize the email
    clean_email = req.email.strip().lower()

    # 2. Database Session
    db = SessionLocal()
    try:
        # 3. Check if user exists in your real DB
        user = db.query(User).filter(User.email == clean_email).first()
        
        if not user:
            # Important: Close DB before raising error to prevent leaks
            db.close()
            print(f"DEBUG: User {clean_email} not found in database.")
            raise HTTPException(status_code=404, detail="Email not found.")

        # 4. Generate a 6-digit code
        code = str(random.randint(100000, 999999))
        
        # 5. Store the code in the temporary otp_store
        otp_store[clean_email] = code
        
        # 6. Send the email in the background
        # Note: Make sure send_reset_email is defined in this file!
        background_tasks.add_task(send_reset_email, clean_email, code)
        
        return {"message": "Verification code sent successfully."}

    except Exception as e:
        print(f"CRASH ERROR: {e}")
        # If any unexpected error happens, we tell the frontend
        raise HTTPException(status_code=500, detail="Internal server error while sending email.")
    
    finally:
        # 7. Always close the DB connection no matter what
        db.close()

@router.post("/verify-code")
async def verify_code(req: VerifyOTPRequest):
    if otp_store.get(req.email) != req.code:
        raise HTTPException(status_code=400, detail="Invalid code.")
    return {"message": "Verified."}
# 1. Add this import at the very top of auth_reset.py
from auth_utils import hash_password 


@router.post("/reset-password")
async def reset_password(req: ResetPasswordRequest):
    # ✅ Normalize email FIRST, before the otp_store lookup
    clean_email = req.email.strip().lower()

    if otp_store.get(clean_email) != req.code:
        raise HTTPException(status_code=400, detail="Invalid session.")

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == clean_email).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found.")

        user.hashed_password = hash_password(req.new_password)
        db.commit()
        db.refresh(user)

        del otp_store[clean_email]
        return {"message": "Success."}

    except HTTPException:
        raise  # ✅ Let HTTP errors bubble up naturally
    except Exception as e:
        print(f"DATABASE ERROR: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to update password.")
    finally:
        db.close()

# Compatibility aliases for auth.py
generate_reset_token = request_reset
validate_reset_token = verify_code
consume_reset_token = reset_password