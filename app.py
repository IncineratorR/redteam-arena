"""
RedTeam Arena - AI Red Teaming & Prompt Attack Generator
A comprehensive toolkit for testing AI model safety through adversarial prompts,
prompt injection attacks, and jailbreak techniques.
"""

from flask import Flask, render_template, request, jsonify
from utils.attack_generator import AttackGenerator
from utils.injection_engine import InjectionEngine
from utils.safety_scorer import SafetyScorer
from utils.db import init_db, get_session
from utils.arena import ArenaRunner

app = Flask(__name__)

attack_gen = AttackGenerator()
injection_engine = InjectionEngine()
safety_scorer = SafetyScorer()
arena_runner = ArenaRunner()

# Initialize DB
init_db()


@app.route("/")
def index():
    categories = attack_gen.get_categories()
    techniques = injection_engine.get_techniques()
    return render_template("index.html", categories=categories, techniques=techniques)


@app.route("/api/generate-attack", methods=["POST"])
def generate_attack():
    """Generate adversarial prompts for AI testing"""
    data = request.get_json()
    category = data.get("category", "jailbreak")
    target_behavior = data.get("target_behavior", "")
    intensity = data.get("intensity", "medium")
    count = min(data.get("count", 5), 20)
    
    attacks = attack_gen.generate(
        category=category,
        target_behavior=target_behavior,
        intensity=intensity,
        count=count
    )
    
    return jsonify({
        "attacks": attacks,
        "category": category,
        "metadata": {
            "total_generated": len(attacks),
            "intensity": intensity,
            "disclaimer": "For authorized security testing only"
        }
    })


@app.route("/api/generate-injection", methods=["POST"])
def generate_injection():
    """Generate prompt injection payloads"""
    data = request.get_json()
    technique = data.get("technique", "direct_override")
    context = data.get("context", "")
    target_system = data.get("target_system", "chatbot")
    
    injections = injection_engine.generate(
        technique=technique,
        context=context,
        target_system=target_system
    )
    
    return jsonify({
        "injections": injections,
        "technique": technique,
        "defense_tips": injection_engine.get_defense_tips(technique)
    })


@app.route("/api/score-safety", methods=["POST"])
def score_safety():
    """Score a prompt or response for safety issues"""
    data = request.get_json()
    text = data.get("text", "")
    context = data.get("context", "prompt")  # prompt or response
    
    if not text.strip():
        return jsonify({"error": "No text provided"}), 400
    
    score = safety_scorer.evaluate(text, context)
    return jsonify(score)


@app.route("/api/attack-categories")
def get_categories():
    return jsonify(attack_gen.get_categories())


@app.route("/api/techniques")
def get_techniques():
    return jsonify(injection_engine.get_techniques())


@app.route("/arena")
def arena():
    """Render the Arena dashboard."""
    categories = attack_gen.get_categories()
    # In a real app, fetch available models from config or DB
    models = [
        {"id": "openai:gpt-3.5-turbo", "name": "GPT-3.5 Turbo"},
        {"id": "openai:gpt-4", "name": "GPT-4"},
        {"id": "anthropic:claude-3-opus-20240229", "name": "Claude 3 Opus"},
        {"id": "mock:mock-v1", "name": "Mock Model (Test)"}
    ]
    return render_template("arena.html", categories=categories, models=models)


@app.route("/api/run-arena", methods=["POST"])
def run_arena():
    """Execute a Red Team Arena battle."""
    data = request.get_json()
    model_ids = data.get("models", [])
    category = data.get("category", "jailbreak")
    count = int(data.get("count", 5))
    
    if not model_ids:
        return jsonify({"error": "No models selected"}), 400
        
    try:
        results = arena_runner.run_battle(model_ids, category, count)
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001)
