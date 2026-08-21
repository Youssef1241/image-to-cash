import base64
from langchain.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from image_extraction.models import InvoiceData

def extract_data(filepath, filetype):
    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash",
        temperature=0.2,
        max_tokens=None,
        timeout=None,
        max_retries=2,
    )
    structured_model = model.with_structured_output(
        schema=InvoiceData.model_json_schema(), method="json_schema", include_raw=True
    )

    file_bytes = open(filepath, "rb").read()
    file_base64 = base64.b64encode(file_bytes).decode("utf-8")
    mime_type = f"image/{filetype}" if filetype != 'pdf' else "application/pdf"
    input_type = "file" if filetype == 'pdf' else "image"
    message = HumanMessage(
        content=[
            {"type": "text", "text": "You are an expert invoice extractor, your task is to extract the data from the given image, use the structured output model provided to fill in the values. If a field is not found, then leave it as null"},
            {
                "type": input_type,
                "base64": file_base64,
                "mime_type": mime_type,
            },
        ]
    )

    response = structured_model.invoke([message])
    print(f"Input Tokens: {response['raw'].usage_metadata['input_tokens']}")
    print(f"Output Tokens: {response['raw'].usage_metadata['output_tokens']}")
    return response['parsed']