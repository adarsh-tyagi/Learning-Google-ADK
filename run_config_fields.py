from google.adk.agents.run_config import RunConfig

for name, field in RunConfig.model_fields.items():

    print(
        name,
        field.annotation
    )