import dashscope
from dashscope import Generation
from http import HTTPStatus
import json
from pydantic import BaseModel
import urllib
from urllib import parse
import random

maxhistory = 20

class tyqwbot(BaseModel):
    prompt: str
    hist: list

def chat_with_bot(bot: tyqwbot):
    print("start chat")
    response=Generation.call(
        model='qwen-v1',
        prompt= bot.prompt,
        history = bot.hist,
        enable_search = True,
        seed = 11877079784657
    )
    if response.status_code==HTTPStatus.OK:
        print(response['output']['finish_reason'])
        bot.hist.append({"user" : bot.prompt, "bot" : response['output']['text']})
        if len(bot.hist) > maxhistory:
            bot.hist.pop(1)
        return urllib.parse.unquote(response['output']['text'])
    else:
        print(response['message'])
        return None
        
