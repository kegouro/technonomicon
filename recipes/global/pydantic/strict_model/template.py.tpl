class {{ class_name }}(BaseModel):
    """Strict immutable base for machine-facing contracts."""

    model_config = ConfigDict(extra="forbid", frozen=True)
