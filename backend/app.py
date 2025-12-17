import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

from models import init_db
from routes_auth import auth_bp
from routes_markets import markets_bp
from routes_trades import trades_bp
from routes_kyc import kyc_bp
from routes_company import company_bp


def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__)
    CORS(app, origins=os.getenv("ALLOWED_ORIGINS", "*").split(","), supports_credentials=True)

    init_db()

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(markets_bp, url_prefix="/api/markets")
    app.register_blueprint(trades_bp, url_prefix="/api")
    app.register_blueprint(kyc_bp, url_prefix="/api/kyc")
    app.register_blueprint(company_bp, url_prefix="/api/company")
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)

