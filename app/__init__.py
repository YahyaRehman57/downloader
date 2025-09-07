from flask import Flask

def create_app():
    app = Flask(__name__)

    # Load config
    app.config.from_object("app.config.Config")

    # Import and register routes
    from app.routes import instagram_bp, youtube_bp
    app.register_blueprint(instagram_bp, url_prefix="/api/instagram")
    app.register_blueprint(youtube_bp,  url_prefix="/api/youtube")

    return app
