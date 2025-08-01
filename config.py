import os

class Config:
    TG_BOT_TOKEN = os.environ.get("TG_BOT_TOKEN", "7824884602:AAEpUqdolKN9sPJeaH2QJJp4mRO2sdlkWS4")
    APP_ID = int(os.environ.get("APP_ID", 23873818))
    API_HASH = os.environ.get("API_HASH", "0fb82e50665a5406979304c7fce10a6f")
    OWNER_ID = int(os.environ.get("OWNER_ID", 7876741744))
    