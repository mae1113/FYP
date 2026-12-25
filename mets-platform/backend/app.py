from flask import Flask
from flask_cors import CORS
from routes.sessions import sessions_bp
from routes.stage3_4 import stage3_4_bp

app = Flask(__name__)
CORS(app)  # Allows requests from your Vue/Nuxt dev server
app.register_blueprint(sessions_bp)
app.register_blueprint(stage3_4_bp)


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(debug=True, port=5000)