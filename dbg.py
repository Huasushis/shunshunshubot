#import revTongYi.qianwen as qwen
#from revqw import *
#import time
#import urllib
#from urllib import parse
#import requests
#from sentence_split import *

# s = '从前有个故事：“老王说，今天天气真好呀！老李说，好个头，你没见着起风了吗。这时响起了起风了的背景音乐……”大家都哭了。小明表示很惊讶：从来都没有人跟我说过这件事啊！？'
#s = '。。。无语了'
#print(normal_cut_sentence(s))
# st = time.time()
# resp = gen_img('mc', '羊驼')
# ed = time.time()
# print(resp)
# print(f"used time: {ed - st}s")
# requests.get(f'http://127.0.0.1:5700/send_private_msg?user_id=3227435534&message={parse.quote(resp)}')
# bot = qwen.Chatbot(cookies_str = cookies)
# st = time.time()
# resp = bot.ask(prompt = '请先描述吹风机的特征然后生成一张吹风机的图画')
# ed = time.time()
# print(resp)
# print(ed - st)
# s = '这是一张根据您的描述生成的风景画，希望您喜欢！\n\n![日落风景画](https://wanx.alicdn.com/wanx/1111111111/text_to_image/ba61eac5e7964363b2abef9fa49a02d8_0.png?x-oss-process=image/watermark,image_d2FueC93YXRlcm1hcmsvcWlhbndlbl93YXRlcm1hcmsucG5n,t_80,g_se,x_30,y_30/format,webp)'
# print(extract_md_img(s))

# import socket
# import urllib
# from threading import Thread
# import json
# from urllib import parse
# # from receive import *
# # from run import *
# # from harvesttext import HarvestText
# # ht = HarvestText()
# # socket.setdefaulttimeout(5)
# # ListenSocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# # ListenSocket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
# # ListenSocket.bind(('127.0.0.1',  5701)) #set your port here
# # ListenSocket.listen(100)
# # from configparser import ConfigParser
# # conf = ConfigParser()


# # allowed_group = [123879534, 705261638] #干码， 民间OI
# # xxque = {123879534 : [], 705261638 : []}
# # bname = {123879534 : '顺顺鼠', 705261638 : '顺顺鼠'}
# # mah = {123879534: 5, 705261638: 5}
# # admins = [3227435534]

# # from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# # analyzer = SentimentIntensityAnalyzer()

# # from googletrans import Translator

# # tl = Translator()


# import time
# import requests
# import regex as re

# s = "hello"
# forward_url = "http://127.0.0.1:5700/get_forward_msg?message_id={}"

# def foo(x, y):
#     return s

# def format_forward(msg_json):
#     if msg_json['status'] == 'failed':
#         return ''
#     lst = []
#     for msg in msg_json['data']['messages']:
#         lst.append(msg['sender']['nickname'] + ':' + msg['raw_message'])
#     return "转发消息：" + str(lst)

# def replace_forward(matched):
#     pattern = re.compile(r"\[CQ:forward,id=(.*?)\]")
#     id = pattern.search(matched.group())
#     res = requests.get(forward_url.format(id.group(1)))
#     resp = format_forward(json.loads(res.content.decode('utf-8')))
#     if resp:
#         return resp
#     return matched.group()


# def expand(msg):
#     for i in range(0, 3):
#         msg = re.sub(r'\[CQ:forward,id=.*?\]', replace_forward, msg)
#     return msg

# from similarities import BertSimilarity

# sentences = ['如何更换花呗绑定银行卡',
#              '花呗更改绑定银行卡']
# corpus = [
#     '花呗更改绑定银行卡',
#     '我什么时候开通了花呗',
#     '俄罗斯警告乌克兰反对欧盟协议',
#     '暴风雨掩埋了东北部；新泽西16英寸的降雪',
#     '中央情报局局长访问以色列叙利亚会谈',
#     '人在巴基斯坦基地的炸弹袭击中丧生',
# ]

# corpus2 = [
#     'aaaa',
#     'bbbb'
# ]

# if __name__ == "__main__":
#     print("inited!")
#     model = BertSimilarity(model_name_or_path="shibing624/text2vec-base-chinese")
#     print(model)
#     similarity_score = model.similarity(sentences[0], sentences[1])
#     print(f"{sentences[0]} vs {sentences[1]}, score: {float(similarity_score):.4f}")

#     print('-' * 50 + '\n')
#     # 2.Compute similarity between two list
#     similarity_scores = model.similarity(sentences, corpus)
#     print(similarity_scores.numpy())
#     for i in range(len(sentences)):
#         for j in range(len(corpus)):
#             print(f"{sentences[i]} vs {corpus[j]}, score: {similarity_scores.numpy()[i][j]:.4f}")

#     print('-' * 50 + '\n')
#     # 3.Semantic Search
#     model.add_corpus(corpus)
#     res = model.most_similar(queries=sentences, topn=3)
#     print(res)
#     for q_id, id_score_dict in res.items():
#         print('query:', sentences[q_id])
#         print("search top 3:")
#         for corpus_id, s in id_score_dict.items():
#             print(corpus_id)
#             print(f'\t{model.corpus[corpus_id]}: {s:.4f}')

#     print('-' * 50 + '\n')
#     print(model.search(sentences[0], topn=10))
    # socket_thread = Thread(target=run_socket_thread, args=(prxx,))
    # socket_thread.start()
    # print(prxx(3227435534, ['/query']))
    # while True:
    #     rev_msg()
    # print("inited!")
    # text = "啧，穷鬼，故事啊..."
    # text = tl.translate(text, dest = 'en').text

    # print(text)


    # sentiment_scores = analyzer.polarity_scores(text)

    # print(f"情感得分: {sentiment_scores['compound']}")
    # for group in allowed_group:
    #     tt = Thread(target=foo, args = (group, ))
    #     tt.start()
    # with open('setting.p', 'wb') as f:
    #     import pickle
    #     pickle.dump((allowed_group, xxque, bname, mah, admins), f)

    # while True:
    #     rev = rectest()
    #     if not rev:
    #         continue
    #     if rev["post_type"] == "message":
    #         if rev["message_type"] == "group" and rev['group_id'] in allowed_group: #群聊
    #             xxque[rev['group_id']].append(rev)

    # response = "万恶的资本家！"
    # sent_dict = ht.build_sent_dict(mimg.sentlist, min_times = 1, scale = "+-1")
    # print(mimg.sentlist)
    # print((ht.analyse_sent(response)))
    # if abs(ht.analyse_sent(response)) > 0.3:
    #     pic = mimg.find(response)
    #     if pic:
    #         resp_dict = {'msg_type':'group', 'number':group, 'msg':'[CQ:image,file={}]'.format(pic)}
    #         print(resp_dict)

from receive import *
import time

def message_handler(user_id, message, nickname):
    print(f"已收到:{message}")
    return "[CQ:face,id=5]"

if __name__ == '__main__':
    # 启动Flask服务线程
    import threading
    t = threading.Thread(target=run_flask_thread, args=(message_handler,))
    t.daemon = True
    t.start()
    while True:
        msg = rev_msg()
        if msg:
            print("收到新消息:", msg)
            time.sleep(1)

