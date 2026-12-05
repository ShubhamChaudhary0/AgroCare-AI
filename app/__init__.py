"""AgroCare AI application factory."""
from __future__ import annotations

import logging
import uuid
from datetime import datetime
from pathlib import Path

from flask import Flask, current_app, jsonify, render_template, request, session
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge

from app import db
from app.config import Config
from app.i18n import get_lang, translate
from app.ml.predictor import Predictor
from app.security import csrf_token, install_security, validate_csrf
from app.services.knowledge import KnowledgeBase

SEVERITY_KEYS = {
    "none": "severity_none",
    "low": "severity_low",
    "moderate": "severity_moderate",
    "high": "severity_high",
    "very_high": "severity_very_high",
}


def create_app(config_object=None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    if config_object is None:
        app.config.from_object(Config)
    elif isinstance(config_object, dict):
        app.config.from_object(Config)
        app.config.update(config_object)
    else:
        app.config.from_object(config_object)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)

    app.extensions["predictor"] = Predictor(
        model_path=app.config["MODEL_PATH"],
        class_names_path=app.config["CLASS_NAMES_PATH"],
        classes_path=app.config["CLASSES_PATH"],
        metadata_path=app.config["METADATA_PATH"],
        confidence_threshold=app.config["CONFIDENCE_THRESHOLD"],
        margin_threshold=app.config["MARGIN_THRESHOLD"],
    )
    app.extensions["kb"] = KnowledgeBase(
        app.config["KNOWLEDGE_PATH"], app.config["CLASSES_PATH"]
    )
    if not app.testing:
        app.extensions["predictor"].load()

    install_security(app)

    from app.routes.api import bp as api_bp
    from app.routes.main import bp as main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    @app.before_request
    def _before_request():
        if "visitor_id" not in session:
            session["visitor_id"] = uuid.uuid4().hex
        if "lang" not in session:
            session["lang"] = "en"
        validate_csrf()

    @app.context_processor
    def _inject():
        kb: KnowledgeBase = current_app.extensions["kb"]
        predictor: Predictor = current_app.extensions["predictor"]
        lang = get_lang()

        def loc(item, field):
            return KnowledgeBase.localized(item, field, lang)

        def datefmt(value: str) -> str:
            try:
                parsed = datetime.fromisoformat(value)
                if lang == "hi":
                    return parsed.strftime("%d/%m/%Y · %H:%M")
                return parsed.strftime("%d %b %Y · %H:%M")
            except (ValueError, TypeError):
                return value

        return {
            "t": translate,
            "lang": lang,
            "csrf_token": csrf_token,
            "supported_classes": kb.supported_classes(),
            "crops": kb.crops(),
            "kb_stats": kb.stats(),
            "model_ready": predictor.model is not None,
            "current_year": datetime.now().year,
            "loc": loc,
            "datefmt": datefmt,
            "severity_label": lambda value: translate(
                SEVERITY_KEYS.get(value or "none", "severity_none")
            ),
            "pct": lambda value: f"{float(value) * 100:.1f}%",
        }

    @app.errorhandler(RequestEntityTooLarge)
    def _too_large(_error):
        return (
            render_template(
                "error.html",
                code=413,
                title=translate("error_413_title"),
                message=translate("error_413_text"),
            ),
            413,
        )

    @app.errorhandler(429)
    def _rate_limited(_error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "rate_limited", "message": translate("rate_limited")}), 429
        return (
            render_template(
                "error.html",
                code=429,
                title=translate("rate_limited"),
                message=translate("rate_limited"),
            ),
            429,
        )

    @app.errorhandler(404)
    def _not_found(_error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "not_found"}), 404
        return (
            render_template(
                "error.html",
                code=404,
                title=translate("error_404_title"),
                message=translate("error_404_text"),
            ),
            404,
        )

    @app.errorhandler(400)
    def _bad_request(error):
        description = getattr(error, "description", "")
        if description == "csrf_failed":
            message = translate("csrf_error")
        else:
            message = translate("error_500_text")
        if request.path.startswith("/api/"):
            return jsonify({"error": "bad_request", "message": message}), 400
        return (
            render_template(
                "error.html", code=400, title=translate("error_500_title"), message=message
            ),
            400,
        )

    @app.errorhandler(500)
    def _server_error(error):
        app.logger.exception("Unhandled error: %s", error)
        if request.path.startswith("/api/"):
            return jsonify({"error": "internal_error"}), 500
        return (
            render_template(
                "error.html",
                code=500,
                title=translate("error_500_title"),
                message=translate("error_500_text"),
            ),
            500,
        )

    @app.errorhandler(Exception)
    def _unhandled(error):
        if isinstance(error, HTTPException):
            return error
        app.logger.exception("Unhandled exception")
        if request.path.startswith("/api/"):
            return jsonify({"error": "internal_error"}), 500
        return (
            render_template(
                "error.html",
                code=500,
                title=translate("error_500_title"),
                message=translate("error_500_text"),
            ),
            500,
        )

    if not app.testing:
        logging.getLogger("tensorflow").setLevel(logging.ERROR)

    return app
