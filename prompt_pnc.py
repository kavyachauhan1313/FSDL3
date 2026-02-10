import openai
import os

from dotenv import load_dotenv, find_dotenv
_ = load_dotenv(find_dotenv())

openai.api_key  = os.getenv('OPENAI_API_KEY')

def get_completion(prompt, model="gpt-3.5-turbo"):
    messages = [{"role": "user", "content": prompt}]
    response = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=0, # this is the degree of randomness of the model's output
    )
    return response.choices[0].message["content"]

text_1 = f"""a at nvidia dot com \
"""

prompt = f"""
You will be provided with text delimited by triple quotes. \
your task is to perform following actions: \
1 - If sentence contains spelling mistakes and punctuation errors, \ 
then fix spelling errors and punctuation errors  \ 
while fixing spelling errors, do not remove or add new words \
and do not change the order of text in the sentence. \
2 - if there are stop words like hmm, uhh, uh then remove them. \
3 - convert words from spoken form to written form  for example  hundred dollars to 100 $\

\"\"\"{text_1}\"\"\"
"""
response = get_completion(prompt)
print("Completion for Text 1:")
print(response)