"""
app.py — AI Career Guidance Flask Application
IBM watsonx.ai Granite 4-H-Small powered career advisor
"""
import logging
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session
from flask_cors import CORS
from config import config
from watsonx_client import granite

# ------------------------------------------------------------------ #
#  App setup                                                           #
# ------------------------------------------------------------------ #
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
CORS(app)

# ------------------------------------------------------------------ #
#  Helpers                                                             #
# ------------------------------------------------------------------ #
EDUCATION_LEVELS = [
    "High School", "Diploma / Associate Degree", "Bachelor's Degree",
    "Master's Degree", "PhD / Doctorate", "Professional Certification", "Self-taught",
]

def _parse_skills(raw: str) -> list:
    """Split comma/newline-separated skills into a clean list."""
    if not raw:
        return []
    items = [s.strip() for s in raw.replace("\n", ",").split(",")]
    return [s for s in items if s]

def _build_profile(data: dict) -> dict:
    """Normalize incoming form JSON into a clean profile dict."""
    return {
        "name":           data.get("name", "").strip() or "User",
        "age":            data.get("age", "").strip(),
        "education":      data.get("education", "Bachelor's Degree"),
        "field_of_study": data.get("field_of_study", "").strip(),
        "experience_years": data.get("experience_years", "0").strip(),
        "current_role":   data.get("current_role", "").strip() or "Student",
        "tech_skills":    _parse_skills(data.get("tech_skills", "")),
        "soft_skills":    _parse_skills(data.get("soft_skills", "")),
        "interests":      data.get("interests", "").strip(),
        "career_goals":   data.get("career_goals", "").strip(),
        "work_style":     data.get("work_style", "Hybrid"),
        "location_pref":  data.get("location_pref", "Flexible"),
        "weekly_hours":   data.get("weekly_hours", "10"),
        "learning_style": data.get("learning_style", "Mixed"),
    }

def _require_field(value: str, name: str) -> str:
    val = str(value or "").strip()
    if not val:
        raise ValueError(f"'{name}' is required.")
    return val


# ------------------------------------------------------------------ #
#  Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def index():
    return render_template("index.html", education_levels=EDUCATION_LEVELS)


@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "model":  config.IBM_MODEL_ID,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    })


@app.route("/api/career-paths", methods=["POST"])
def career_paths():
    """Generate top 3 career path recommendations from user profile."""
    try:
        data    = request.get_json(force=True) or {}
        profile = _build_profile(data)
        _require_field(profile["field_of_study"], "Field of Study")

        logger.info("Career paths request — name=%s edu=%s skills=%s",
                    profile["name"], profile["education"], profile["tech_skills"][:3])

        result = granite.generate_career_paths(profile)

        # Save to session
        session["last_profile"] = profile
        if "history" not in session:
            session["history"] = []
        session["history"].append({
            "type": "Career Paths",
            "name": profile["name"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        })
        session.modified = True

        return jsonify({"success": True, "result": result, "profile": profile})

    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except RuntimeError as exc:
        logger.error("Career paths error: %s", exc)
        return jsonify({"success": False, "error": str(exc)}), 502
    except Exception:
        logger.exception("Unexpected error in career_paths")
        return jsonify({"success": False, "error": "Unexpected server error."}), 500


@app.route("/api/skill-gap", methods=["POST"])
def skill_gap():
    """Perform skill gap analysis for a target role."""
    try:
        data        = request.get_json(force=True) or {}
        profile     = _build_profile(data)
        target_role = _require_field(data.get("target_role", ""), "Target Role")

        logger.info("Skill gap request — target=%s skills=%s", target_role, profile["tech_skills"][:3])
        result = granite.generate_skill_gap_analysis(profile, target_role)
        return jsonify({"success": True, "result": result})

    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except RuntimeError as exc:
        logger.error("Skill gap error: %s", exc)
        return jsonify({"success": False, "error": str(exc)}), 502
    except Exception:
        logger.exception("Unexpected error in skill_gap")
        return jsonify({"success": False, "error": "Unexpected server error."}), 500


@app.route("/api/learning-roadmap", methods=["POST"])
def learning_roadmap():
    """Generate a phased learning roadmap for a target role."""
    try:
        data        = request.get_json(force=True) or {}
        profile     = _build_profile(data)
        target_role = _require_field(data.get("target_role", ""), "Target Role")

        logger.info("Roadmap request — target=%s hours/wk=%s", target_role, profile["weekly_hours"])
        result = granite.generate_learning_roadmap(profile, target_role)
        return jsonify({"success": True, "result": result})

    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except RuntimeError as exc:
        logger.error("Roadmap error: %s", exc)
        return jsonify({"success": False, "error": str(exc)}), 502
    except Exception:
        logger.exception("Unexpected error in learning_roadmap")
        return jsonify({"success": False, "error": "Unexpected server error."}), 500


@app.route("/api/full-report", methods=["POST"])
def full_report():
    """Generate a complete multi-section career guidance report."""
    try:
        data    = request.get_json(force=True) or {}
        profile = _build_profile(data)
        _require_field(profile["field_of_study"], "Field of Study")
        _require_field(profile["interests"],       "Interests")
        _require_field(profile["career_goals"],    "Career Goals")

        logger.info("Full report request — name=%s field=%s", profile["name"], profile["field_of_study"])
        result = granite.generate_full_report(profile)

        session["last_profile"] = profile
        if "history" not in session:
            session["history"] = []
        session["history"].append({
            "type": "Full Report",
            "name": profile["name"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        })
        session.modified = True

        return jsonify({"success": True, "result": result, "profile": profile})

    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except RuntimeError as exc:
        logger.error("Full report error: %s", exc)
        return jsonify({"success": False, "error": str(exc)}), 502
    except Exception:
        logger.exception("Unexpected error in full_report")
        return jsonify({"success": False, "error": "Unexpected server error."}), 500


@app.route("/api/interview-prep", methods=["POST"])
def interview_prep():
    """Generate interview preparation guide for a target role."""
    try:
        data        = request.get_json(force=True) or {}
        profile     = _build_profile(data)
        target_role = _require_field(data.get("target_role", ""), "Target Role")

        logger.info("Interview prep — target=%s", target_role)
        result = granite.generate_interview_prep(profile, target_role)
        return jsonify({"success": True, "result": result})

    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except RuntimeError as exc:
        logger.error("Interview prep error: %s", exc)
        return jsonify({"success": False, "error": str(exc)}), 502
    except Exception:
        logger.exception("Unexpected error in interview_prep")
        return jsonify({"success": False, "error": "Unexpected server error."}), 500


@app.route("/api/history")
def get_history():
    return jsonify({"success": True, "history": session.get("history", [])})


# ------------------------------------------------------------------ #
#  Entry point                                                         #
# ------------------------------------------------------------------ #
if __name__ == "__main__":
    logger.info("Starting AI Career Guidance on http://localhost:%s", config.PORT)
    app.run(host="0.0.0.0", port=config.PORT, debug=config.DEBUG)
