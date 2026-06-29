import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

class Config:
    SECRET_KEY = os.urandom(24)
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(basedir, "instance", "app.db")}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER = os.path.join(basedir, "uploads")
    ALLOWED_EXTENSIONS = {"txt", "pdf", "docx"}

    @staticmethod
    def init_app(app):
        os.makedirs(os.path.join(basedir, "instance"), exist_ok=True)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
