from pydantic import *

class PrerequisiteRelation(BaseModel):
    """basic model for documenting prerequisite relationships"""
    policy_name: str = Field(description="The name or identifier of the policy.")
    prerequisite_for: list[str] = Field(description="A list of policies or actions for which this policy is a prerequisite.")
    required_by: list[str] = Field(description="A list of policies or actions that require this policy as a prerequisite.")
    description: str = Field(description="A brief description of the prerequisite relationship.")

