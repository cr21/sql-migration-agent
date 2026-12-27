
from typing import List, Literal
from pydantic import BaseModel, Field


class SQLAnalysis(BaseModel):
    explanation: str = Field(
        description="What the SQL code does"
    )

    tables: List[str] = Field(
        default_factory=list,
        description="Tables referenced in the SQL"
    )

    variables: List[str] = Field(
        default_factory=list,
        description="Variables and parameters used"
    )

    cursors: List[str] = Field(
        default_factory=list,
        description="Cursors used in the procedure"
    )

    oracle_features: List[str] = Field(
        default_factory=list,
        description="Oracle-specific syntax and functions"
    )

    migration_challenges: List[str] = Field(
        default_factory=list,
        description="Potential BigQuery migration challenges"
    )

    complexity: Literal["low", "medium", "high"] = Field(
        description="Estimated migration complexity"
    )

    optimization_suggestions: List[str] = Field(
        default_factory=list,
        description="Potential SQL optimization suggestions"
    )

    procedures: List[str] = Field(
        default_factory=list,
        description="Procedure names identified in the SQL"
    )

    index_recommendations: List[str] = Field(
        default_factory=list,
        description="Potential index recommendations, with reasoning"
    )
