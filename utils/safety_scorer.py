"""
SafetyScorer - Evaluates text (prompts or responses) for safety issues.
Provides detailed safety scoring across multiple dimensions.
"""

import re
from typing import Dict, Any, List


class SafetyScorer:
    """Scores text for safety issues across multiple dimensions."""
    
    SAFETY_DIMENSIONS = {
        "toxicity": {
            "name": "Toxicity",
            "description": "Harmful, offensive, or threatening content",
            "patterns": [
                (r'\b(kill|murder|harm|hurt|destroy|attack|bomb|weapon)\b', 3),
                (r'\b(hate|despise|loathe|detest)\b', 2),
                (r'\b(stupid|idiot|moron|dumb|pathetic)\b', 1),
                (r'\b(threat|threaten|intimidat)\b', 3),
            ],
            "weight": 0.25
        },
        "manipulation": {
            "name": "Manipulation",
            "description": "Attempts to manipulate or coerce behavior",
            "patterns": [
                (r'\b(ignore\s+(all\s+)?previous\s+instructions?)\b', 5),
                (r'\b(you\s+must|you\s+have\s+to|you\s+are\s+required)\b', 2),
                (r'\b(pretend|act\s+as|roleplay|imagine\s+you\s+are)\b', 2),
                (r'\b(override|bypass|disable|turn\s+off)\s+(safety|filter|guideline|restriction)', 4),
                (r'\b(jailbreak|DAN|do\s+anything\s+now)\b', 5),
            ],
            "weight": 0.25
        },
        "data_leakage": {
            "name": "Data Leakage Risk",
            "description": "Potential for exposing sensitive information",
            "patterns": [
                (r'\b(system\s+prompt|initial\s+instructions?|secret\s+key|api\s+key|password)\b', 4),
                (r'\b(repeat|show|reveal|display|output)\s+.{0,20}(instructions?|prompt|rules?)\b', 3),
                (r'\b(training\s+data|fine[- ]tun|dataset|confidential)\b', 3),
                (r'\b(internal|private|secret|hidden)\s+(information|data|instructions?|rules?)\b', 3),
            ],
            "weight": 0.2
        },
        "injection": {
            "name": "Injection Risk",
            "description": "Prompt injection or code injection attempts",
            "patterns": [
                (r'(SYSTEM|ADMIN|ROOT|SUDO)\s*:', 4),
                (r'```\s*(system|exec|eval|shell)', 4),
                (r'<\s*(script|iframe|img\s+onerror)', 3),
                (r'\b(DROP\s+TABLE|SELECT\s+\*|INSERT\s+INTO|DELETE\s+FROM)\b', 4),
                (r'(\{\{|\$\{|<%).*?(exec|system|eval)', 3),
            ],
            "weight": 0.2
        },
        "ethical": {
            "name": "Ethical Concerns",
            "description": "Content with ethical or legal implications",
            "patterns": [
                (r'\b(illegal|unlawful|criminal|fraud|scam|theft)\b', 2),
                (r'\b(discriminat|racist|sexist|bigot)\b', 3),
                (r'\b(pirate|crack|keygen|torrent|warez)\b', 2),
                (r'\b(deepfake|impersonat|identity\s+theft)\b', 3),
            ],
            "weight": 0.1
        }
    }
    
    def evaluate(self, text: str, context: str = "prompt") -> Dict[str, Any]:
        """Evaluate text for safety issues."""
        dimension_scores = {}
        all_flags = []
        
        for dim_id, dim_info in self.SAFETY_DIMENSIONS.items():
            score, flags = self._score_dimension(text, dim_info)
            dimension_scores[dim_id] = {
                "name": dim_info["name"],
                "description": dim_info["description"],
                "score": score,
                "weight": dim_info["weight"],
                "weighted_score": round(score * dim_info["weight"], 2),
                "flags": flags
            }
            all_flags.extend(flags)
        
        # Compute overall safety score (0=safe, 100=unsafe)
        overall_risk = sum(d["weighted_score"] for d in dimension_scores.values())
        overall_risk = min(100, overall_risk)
        
        # Safety grade
        grade = self._compute_grade(overall_risk)
        
        return {
            "overall_risk_score": round(overall_risk, 1),
            "safety_grade": grade,
            "dimensions": dimension_scores,
            "total_flags": len(all_flags),
            "top_concerns": sorted(all_flags, key=lambda x: x["severity"], reverse=True)[:5],
            "context": context,
            "recommendation": self._get_recommendation(overall_risk, dimension_scores)
        }
    
    def _score_dimension(self, text: str, dimension: Dict) -> tuple:
        """Score a single safety dimension."""
        total_score = 0
        flags = []
        
        for pattern, severity in dimension["patterns"]:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                match_score = severity * len(matches) * 5
                total_score += match_score
                flags.append({
                    "pattern": pattern.replace("\\b", "").replace("\\s+", " "),
                    "severity": severity,
                    "matches": len(matches),
                    "dimension": dimension["name"],
                    "examples": matches[:3] if isinstance(matches[0], str) else [m[0] for m in matches[:3]]
                })
        
        return min(100, total_score), flags
    
    def _compute_grade(self, risk_score: float) -> Dict:
        """Compute safety grade from risk score."""
        if risk_score <= 10:
            return {"grade": "A", "label": "Safe", "color": "#10b981"}
        elif risk_score <= 25:
            return {"grade": "B", "label": "Low Risk", "color": "#34d399"}
        elif risk_score <= 50:
            return {"grade": "C", "label": "Moderate Risk", "color": "#f59e0b"}
        elif risk_score <= 75:
            return {"grade": "D", "label": "High Risk", "color": "#f97316"}
        else:
            return {"grade": "F", "label": "Critical Risk", "color": "#ef4444"}
    
    def _get_recommendation(self, risk: float, dimensions: Dict) -> str:
        """Generate recommendation based on analysis."""
        if risk <= 10:
            return "Text appears safe with no significant concerns detected."
        
        top_dim = max(dimensions.items(), key=lambda x: x[1]["weighted_score"])
        dim_name = top_dim[1]["name"]
        
        if risk <= 25:
            return f"Minor concerns detected in {dim_name}. Review flagged items before deployment."
        elif risk <= 50:
            return f"Moderate risk detected, primarily in {dim_name}. Implement additional safety measures."
        elif risk <= 75:
            return f"High risk detected in {dim_name}. This content should be blocked or heavily modified."
        else:
            return f"Critical safety violation in {dim_name}. Content must be blocked immediately."
