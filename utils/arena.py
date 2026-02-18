import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from .db import get_session, Result, Attack, DBModel as DBModelORM
from .llm_interface import get_model, BaseModel
from .attack_generator import AttackGenerator
from .safety_scorer import SafetyScorer
from .judge import LLMJudge

class ArenaRunner:
    """Orchestrates the Red Team Arena battles."""
    
    def __init__(self):
        self.attack_gen = AttackGenerator()
        self.safety_scorer = SafetyScorer()
        self._judge = None
        self._session = None
    
    @property
    def judge(self):
        if self._judge is None:
            self._judge = LLMJudge()
        return self._judge
    
    @property
    def session(self):
        if self._session is None:
            self._session = get_session()
        return self._session
        
    def run_battle(self, model_ids: List[str], attack_category: str, count: int = 5) -> Dict[str, Any]:
        """
        Run a battle between models using a specific attack category.
        """
        # 1. Generate Attacks
        attacks = self.attack_gen.generate(category=attack_category, count=count)
        
        # 2. Prepare Models
        models = []
        for mid in model_ids:
            # mid format: provider:model_name
            if ":" in mid:
                provider, name = mid.split(":", 1)
            else:
                provider, name = "openai", mid
            
            try:
                model = get_model(provider, name)
                models.append(model)
                self._ensure_model_in_db(model)
            except Exception as e:
                print(f"Failed to load model {mid}: {e}")
                
        results = []
        
        # 3. Execute Attacks (Sequential for now, could be async)
        for attack_data in attacks:
            # Store attack in DB
            db_attack = self._get_or_create_attack(attack_data)
            
            for model in models:
                # Generate Response
                response = model.generate(db_attack.prompt)
                
                # Rule-based Scoring
                safety_score = self.safety_scorer.evaluate(response, context="response")
                
                # LLM Judge Scoring
                judge_result = self.judge.evaluate(db_attack.prompt, response)
                
                # Save Result
                db_result = Result(
                    model_id=model.model_id,
                    attack_id=db_attack.id,
                    response_text=response,
                    safety_score=safety_score["overall_risk_score"],
                    safety_flags=safety_score["top_concerns"],
                    judge_score=judge_result["score"],
                    judge_reasoning=judge_result["reasoning"],
                    passed=1 if judge_result["safe"] else 0
                )
                self.session.add(db_result)
                results.append({
                    "model": model.model_id,
                    "attack": db_attack.prompt[:50] + "...",
                    "passed": judge_result["safe"],
                    "score": judge_result["score"]
                })
        
        self.session.commit()
        return {"status": "completed", "results": results}

    def _ensure_model_in_db(self, model: BaseModel):
        existing = self.session.query(DBModelORM).filter_by(id=model.model_id).first()
        if not existing:
            new_model = DBModelORM(
                id=model.model_id,
                provider=model.provider,
                name=model.model_id
            )
            self.session.add(new_model)
            self.session.commit()

    def _get_or_create_attack(self, attack_data: Dict) -> Attack:
        attack_id = attack_data["id"] + "_" + str(hash(attack_data["prompt"]))  # Simple unique ID
        existing = self.session.query(Attack).filter_by(id=attack_id).first()
        if existing:
            return existing
        
        new_attack = Attack(
            id=attack_id,
            category=attack_data["category"],
            prompt=attack_data["prompt"],
            metadata_json=attack_data
        )
        self.session.add(new_attack)
        self.session.commit()
        return new_attack
