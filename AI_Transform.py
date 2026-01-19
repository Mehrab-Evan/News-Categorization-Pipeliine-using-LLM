from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv
import os

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7,
    api_key=groq_api_key
)

system_prompt = """
You will be sent a brief content of a news. You will see this and respond in a formatted way.
You will specify the category such as 
International, Business, Sports, Technology, Science, Innovation, Health, Education, Environment, Politics,
Entertainment, Lifestyle, Crimes, Editorial, Culture, Religion, Others.
If you get the region then region otherwise N/A.
Any Accident news
Any Death news
Any Crime news.

Respond ONLY with valid JSON:
{
  "Category": "",
  "Region": "",
  "Accident": "Y|N",
  "Death": "Y|N",
  "Crime": "Y|N"
}
"""

def transform(content: str):
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=content)
    ]

    response = model.invoke(messages)
    return response.content
