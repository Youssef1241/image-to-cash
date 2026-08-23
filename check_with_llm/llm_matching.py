from langchain.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from check_with_llm.models import Addresses

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.2,
    max_tokens=None,
    timeout=None,
    max_retries=2,
)

def match_with_llm(text):
    structured_model = model.with_structured_output(
        schema=Addresses.model_json_schema(), method="json_schema"
    )

    messages = [
        SystemMessage(
            content="You are an expert data extractor, your task is to extract the data from the given context using the structured output model provided to fill in the values. If a field is not found, then leave it as null"
    ),
        HumanMessage(content="Context: " + text),
    ]
    import pickle
    import os
    if os.path.exists("cached_table_response.pkl"):
        response = pickle.load(open("cached_table_response.pkl", "rb"))
        print("Loaded from cache")
    else:
        response = structured_model.invoke(messages)
        pickle.dump(response, open("cached_table_response.pkl", "wb"))
    return response