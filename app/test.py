import textwrap
import google.generativeai as genai
from IPython.display import Markdown

def to_markdown(text):
    text = text.replace('•', '  *')
    return Markdown(textwrap.indent(text, '> ', predicate=lambda _: True))

genai.configure(api_key='AIzaSyCB7RUXm38wqFA5t-FKyJsmmBTpul99XEI')

for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)

model = genai.GenerativeModel('gemini-pro')
response = model.generate_content("What is the meaning of life?")

candidates = response.candidates

# Check if candidates list is not empty
if candidates:
    # Extracting text content from the parts attribute of the first candidate
    text_content = candidates[0].content.parts[0].text
    
    # Print or use the text content as needed
    print(text_content)
else:
    print("No valid response received.")

