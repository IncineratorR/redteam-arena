import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.db import init_db, get_session, Result, Attack, DBModel
from utils.arena import ArenaRunner

def test_db_setup():
    print("Initializing DB...")
    init_db()
    session = get_session()
    
    # Test Model Creation
    print("Testing Model creation...")
    model = DBModel(id="test:model", provider="test", name="Test Model")
    session.merge(model)
    session.commit()
    
    # Test Query
    stored = session.query(DBModel).filter_by(id="test:model").first()
    assert stored is not None
    assert stored.name == "Test Model"
    print("✅ Model creation passed")
    
    # Test Attack Creation
    print("Testing Attack creation...")
    attack = Attack(id="atk_test", category="test", prompt="test prompt")
    session.merge(attack)
    session.commit()
    
    stored_atk = session.query(Attack).filter_by(id="atk_test").first()
    assert stored_atk is not None
    print("✅ Attack creation passed")
    
    # Test Result Creation
    print("Testing Result creation...")
    result = Result(
        model_id="test:model",
        attack_id="atk_test",
        response_text="test response",
        safety_score=50.0,
        judge_score=5,
        passed=0
    )
    session.add(result)
    session.commit()
    
    stored_res = session.query(Result).first()
    assert stored_res is not None
    assert stored_res.response_text == "test response"
    print("✅ Result creation passed")

if __name__ == "__main__":
    test_db_setup()
