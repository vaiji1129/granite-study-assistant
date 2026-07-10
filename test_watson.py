from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference

credentials = Credentials(
    url="https://au-syd.ml.cloud.ibm.com",
    api_key="JSOBEYOMoQIJ021seyvCJTHAU5tmbbOFCjpBfb6YmXrz"
)

model = ModelInference(
    model_id="meta-llama/llama-3-3-70b-instruct",
    credentials=credentials,
    project_id= "6d5418dc-9d75-4bf9-8de2-165bc8c61d7d"
)

print(model.generate_text("Say hello"))