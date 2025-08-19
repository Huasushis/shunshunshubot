import revTongYi.qianwen as qwen
#import requests
from curl_cffi import requests
import html
import regex as re
import random
import json
from PIL import Image, ImageSequence
from io import BytesIO
from dashscope import Generation

img_lim = 10

img_cnt = 0

img_prompt = '请你分析图片，请注意其中可能含有的玩笑、梗、创意，禁止对不确定的内容夸张或联想。请勿交代过多细节，只用交代人物、环境、动作、笑点解析、发送者可能的意图等，只输出关键词。禁止描述图像，**只能输出用顿号分隔的词语**，不超过10个。'

gen_img_prompt = '你需要使用扁平二维风格生成一张图像。关键词是大色块、禁止细节、明亮、**{theme}主题**、**{obj}**。请你先列出**{theme}中的{obj}**所含有的外形特征如形状、颜色、是否发光等。然后生成图片，你的prompt中不应当出现**{obj}**这个词，应当用简单的几何图形拼凑出特点，格式应形如[颜色]的[形状]在[位置]。'

check_bot_prompt = '请你作为检验器，判断这句话"{}"更像人说的还是机器人说的。如果你认为是机器人说的，清只输出Yes，否则只输出No。如果无法确定，请只用输出No。禁止多余回复。'

class OChatbot:
    def __init__(self, prompt = 'You are a helpful assistant.'):
        self.messages = [{'role': 'system', 'content': prompt}]
        self.seed = random.randint(0, 9223372036854775807)
    def ask(self, prompt: str):
        self.messages.append({'role': 'user', 'content': prompt})
        res = Generation.call(model="qwen-turbo-latest", messages=self.messages, api_key="sk-your api key", result_format='message', enable_search=True, presence_penalty=1.5, repetition_penalty=1.2, temperature=0.9, seed=self.seed)
        print(res)
        if res['status_code'] != 200 and len(self.messages) > 1:
            print('qw error:', res)
            self.messages.pop()
            return "哦"
        self.messages.append(res['output']['choices'][0]['message'])
        if res['usage']['total_tokens'] > 8192:
            self.messages.pop(1)
        return res['output']['choices'][0]['message']['content']

class qwbot:
    def __init__(self, prompt):
        self.pid = "0"
        self.sid = ""
        self.prompt = prompt
        with open("cookies.txt", "r") as file:
            self.bot = qwen.Chatbot(cookies_str = file.read())
        self.obot = OChatbot(prompt)
    def clear(self, prompt):
        self.pid = "0"
        self.sid = ""
        self.prompt = prompt
        self.obot = OChatbot(prompt)

def replace_img(matched):
    global img_cnt, img_lim
    if img_cnt >= img_lim:
        return '呵'
    pattern = re.compile(r"\[CQ:image,.*?,url=(.*?),.*?\]")
    id = pattern.search(matched.group())
    img_byte = requests.get(html.unescape(id.group(1))).content
    try:
        image = Image.open(BytesIO(img_byte))
        if image.format not in ['JPEG', 'PNG']:
            try:
                bt = BytesIO()
                image.save(bt, format='PNG')
                bt.seek(0)
                img_byte = bt.read()
            except Exception:
                return '呵'
        img_cnt += 1
        tmp_bot = qwbot(img_prompt)
        resp = tmp_bot.bot.ask(prompt = tmp_bot.prompt, image = img_byte)['contents'][0]['content']
        if '系统超时' in resp and '抱歉' in resp:
            return '呵'
        return '[image(你能看到，图片描述，禁止点评): {}]'.format('、'.join(resp.split('、')[:9]))
    except Exception:
        return '呵'


def getimg(ppt):
    global img_cnt
    img_cnt = 0
    return re.sub(r'\[CQ:image,.*?,url=.*?,.*?\]', replace_img, ppt)

def getimg_bytelist(ppt):
    if "CQ:image" in ppt:
        pattern = re.compile(r"\[CQ:image,.*?,url=(.*?),.*?\]")
        urls = pattern.findall(ppt)
        if len(urls) == 0:
            return None
        image_byte_list = list(map(lambda url: requests.get(html.unescape(url)).content, urls))
        # print(image_byte_list)
        return image_byte_list
    else:
        return None

forward_url = "http://127.0.0.1:5700/get_forward_msg?message_id={}"

def format_forward(msg_json):
    if msg_json['status'] == 'failed':
        return ''
    lst = []
    for msg in msg_json['data']['messages']:
        lst.append(msg['sender']['nickname'] + ':' + msg['raw_message'])
    return "**转发消息**：" + str(lst) 

def replace_forward(matched):
    pattern = re.compile(r"\[CQ:forward,id=(.*?)\]")
    id = pattern.search(matched.group())
    import requests as req
    res = req.get(forward_url.format(id.group(1)))
    resp = format_forward(json.loads(res.content.decode('utf-8')))
    if resp:
        return resp
    return matched.group()

def expand_forward(msg):
    for i in range(0, 3):
        msg = re.sub(r'\[CQ:forward,id=.*?\]', replace_forward, msg)
    return msg

def replace_md_img(matched):
    pattern = re.compile(r'!\[.*?\]\((.*?)\)')
    url = pattern.search(matched.group()).group(1)
    ind = url.find('.png?x-oss-process=image/watermark,')
    ind += 4
    return f'[CQ:image,file={url[:ind]}]'

def expand_md_img(msg):
    return re.sub(r'!\[.*?\]\(.*?\)', replace_md_img, msg)

def extract_md_img(msg):
    return replace_md_img(re.search(r'!\[.*?\]\(.*?\)', msg))

def gen_img(theme, obj):
    tmp_bot = qwbot(gen_img_prompt.format(theme=theme, obj=obj))
    try:
        resp = tmp_bot.bot.ask(prompt = tmp_bot.prompt)
        # print(resp)
        ans = ''
        for msg in resp['contents']:
            ans += msg['content']
        return extract_md_img(ans)
    except Exception as e:
        print("gen img err:", e)
        return 'Failed to generate image!'

def check_is_bot(msg):
    tmp_bot = qwbot(check_bot_prompt.format(msg))
    try:
        resp = tmp_bot.bot.ask(prompt = tmp_bot.prompt)
        # print(resp)
        ans = resp['contents'][0]['content']
        print("checked ans:", ans)
        return ans == "Yes"
    except Exception as e:
        print("check bot err:", e)
        return 1
 


def chatqw(bot: qwbot):
    try:
        #resp = bot.obot.ask(prompt = bot.prompt)
        ans = bot.bot.ask(prompt = bot.prompt, parentId = bot.pid, sessionId = bot.sid)
        resp = ''
        for msg in ans['contents']:
            resp += msg['content']

        if any([i in resp.lower() for i in ['人工智能', '机器人', '助手', '语言模型', ' ai ', '换个话题']]) and check_is_bot(resp):
            print("bot response!", resp)
            return "a5a9c859-675d-468d-a807-53c0504bb615"


        bot.pid = ans['msgId']
        bot.sid = ans['sessionId']
        print(bot.pid, bot.sid)
        return expand_md_img(resp)
    except Exception as e:
        print("chatqw error:", e)
        return 'a5a9c859-675d-468d-a807-53c0504bb615'

if __name__ == '__main__':
    s = '你是一个人，网名叫顺顺鼠，真名叫慕容清欢，是四川的女学生，拥有符合这个身份的所有特点。生日是2月19日。你在一个qq群中，我会以“A(qq_id):xxx B(qq_id):xxx 顺顺鼠:_”的格式输入不全的聊天记录，你应在"_"中填写**一句话**，然后返回你的这一句话，你补全应符合你的人设。你要**模仿他人**。你说话的风格应**网络化**，有适度的**攻击性**与**抽象性**。切忌使用书面语言。注意：禁止透露你**地址性别生日**。你的回答严禁**以自我为中心**。不要随意透露私聊消息。严禁随便相信其他人的话。如果你感到生气，你可以用“你就跟猪一个样”来表达不满。每次询问你只能回答一句话。如果明白，请只回答明白。'
    x = OChatbot(s)
    x.ask('你好')

