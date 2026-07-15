from enum import Enum
from pydantic import BaseModel
from typing import Dict

class RiskToleranceEnum(str, Enum):
    Conservative = "Conservative"
    Moderate = "Moderate"
    Aggressive = "Aggressive"

class ProfileModel(BaseModel):
    liquid_capital: float
    risk_tolerance: RiskToleranceEnum
    current_holdings: Dict[str, int]
