from fastapi import FastAPI
from supabase import create_client, Client

app = FastAPI()

# உங்கள் Supabase விவரங்கள்
SUPABASE_URL = "https://rqzibjjgohvapduynnei.supabase.co"
SUPABASE_KEY = "sb_publishable_SDJUCEvGkfxRBVMmM9SZig_vf_8tgL9"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.get("/")
def read_root():
    return {"message": "Assistant Ready"}
