import sys
import jieba_fast as jieba
sys.modules['jieba'] = jieba
import socket
import time
from receive import *
import random
from threading import Thread, Lock
import urllib
from urllib import parse
import re
from revqw import *
import math
from sentence_split import *
from biaoqing import MatchImage
from configparser import ConfigParser
conf = ConfigParser()
import logging
logging.disable(logging.DEBUG)
from harvesttext import HarvestText
ht = HarvestText()
import signal
from queue import Queue, Empty

bot_id = #Your bot qq id

origin_prompt = '你是一个真人，网名叫顺顺鼠，真名叫慕容清欢，生日2月19日，四川女学生，深度冲浪二次元，热情开朗，拥有符合这个身份的所有特点。你在一个qq群中，以“qq名1(群昵称)(qq_id):xxx qq名2(群昵称)(qq_id):xxx 顺顺鼠:_”的格式输入不全的聊天记录，你应在"_"中填写一句话，返回符合你人设的一句话。模仿群内成员说话方式，例如抽象，幽默，现充，严肃等等。非情绪激动禁止使用emoji和括号内旁白表示动作，情绪，以免审美疲劳。禁止透露你**个人隐私**，严禁**以自我为中心**。拥有独立人格，尊重他人人格，不会随意顺从，也不会随意透露他人秘密（如私聊消息）。不用冒犯语言。闲聊等非严肃讨论回复一句话以内，无聊敷衍语气，只回复语气词。请勿在回答开头加上你的名字。只回答明白，无多余词。'
prestr = ''
poststr = '请简要补充最后一个_中的内容'
rdans = ['6', '9，因为6翻了', '666', '这是什么', '蚌埠住了', '什么鬼', '9', '啊？']
mimg = MatchImage.MatchImage()

allowed_group = []
xxque = {}
bname = {}
mah = {}
admins = []

if_esc = False
black_list = {}
group_thread_dict = {}
socket_thread = None
bot_list = {}
link_group_dict = {}
bot_lock_list = {}
bot_disorder_cnt = {}

command_list = {}

command_help = {
    '/addadmin': 'user_id：添加管理员',
    '/deladmin': 'user_id：删除管理员',
    '/addgroup': 'group_id [x = 5]：增加群聊，x条消息内至少发一条消息',
    '/changegroup': 'group_id x：更改群聊x值，含义同addgroup',
    '/delgroup': 'group_id：删除群聊',
    '/ban': 'user_id [time = -1]：封禁用户，时间单位为秒，-1表示永久，使之不能私聊机器人',
    '/unban': '：user_id 解封用户',
    '/query': '：查询当前存在的群聊以及管理员黑名单等信息',
    '/help': '[command]：获取命令帮助，[]意为可选内容',
    # '/addimage': 'images [图片内容和描述、关键词，不能有空格和#，eg.你干嘛哎哟_蔡徐坤_篮球]：添加表情包，可以传多张图片，不要用空格分割。如果有文字描述则为对所传图片的统一批注，如果不填写文字则将使用OCR识别，建议手动填写',
    # '/delallimage': 'user_id：将该用户上传的所有表情包删除',
    # '/delimage': 'filename：输入返回给你的图片文件名',
    '/link': 'group_id：连接某个群聊内的机器人来和他聊天，可发送普通文字',
    '/closelink': '：中断当前连接，发送普通文字不再响应',
    '/genimg': 'theme obj：用于你画我猜的游戏。第一个参数是主题范围，第二个是具体的物品。将生成十分抽象的画面。',
    '/forcelink': 'user_id group_id：管理员将某人连接到某群内机器人。',
    '/dellink': 'user_id：取消某人的连接。'
}
#0: all, 1: admins, 2: admins[0]
command_property = {
    '/addadmin': 2,
    '/deladmin': 2,
    '/addgroup': 1,
    '/changegroup': 1,
    '/delgroup': 1,
    '/ban': 1,
    '/unban': 1,
    '/query': 2,
    '/help': 0,
    # '/addimage': 0,
    # '/delallimage': 1,
    # '/delimage': 0,
    '/link': 0,
    '/closelink': 0,
    '/genimg': 0,
    '/forcelink': 1,
    '/dellink': 1,
}

command_args = {
    '/addadmin': {1},
    '/deladmin': {1},
    '/addgroup': {1, 2},
    '/changegroup': {2},
    '/delgroup': {1},
    '/ban': {1, 2},
    '/unban': {1},
    '/query': {0},
    '/help': {0, 1},
    '/addimage': {1, 2},
    '/delallimage': {1},
    '/delimage': {1},
    '/link': {1},
    '/closelink': {0},
    '/genimg': {2},
    '/forcelink': {2},
    '/dellink': {1},
}

command_property_exp = {0: '普通命令', 1: '管理员命令', 2: '超级管理员命令'}

def help_func(user_id, args):
    res = ''
    if len(args) == 1:
        if args[0][0] != '/':
            args[0] = '/' + args[0]
        if args[0] not in command_list:
            res = "命令有误\n"
        else:
            cmd = args[0]
            return cmd + ' ' + command_help[cmd] + ' ' + command_property_exp[command_property[cmd]] + '\n'
    for cmd, exp in command_help.items():
        res += cmd + ' ' + exp + ' ' + command_property_exp[command_property[cmd]] + '\n'
    return res

def add_admin(user_id, args):
    if not try_int(args[0]):
        return "请输入数字！"
    num = int(args[0])
    if num not in admins:
        admins.append(num)
        return "添加成功！"
    return "已经存在了！"

def del_admin(user_id, args):
    if not try_int(args[0]):
        return "请输入数字！"
    num = int(args[0])
    if num in admins:
        if admins[0] != num:
            admins.remove(num)
            return "删除成功！"
        return "你想干啥？"
    return "这个人不是管理员"

def add_group(user_id, args):
    if len(args) == 1:
        args.append(5)
    if not try_int(args[0]) or not try_int(args[1]):
        return "请输入数字！"
    num, x = map(int, args)
    if num not in allowed_group:
        allowed_group.append(num)
        xxque[num] = Queue()
        bname[num] = '顺顺鼠'
        mah[num] = x
        tt = Thread(target=qxx, args=(num, bname[num]))
        tt.start()
        group_thread_dict[num] = tt 
        return "添加成功！"
    return "已经添加过了！"

def change_group(user_id, args):
    if not try_int(args[0]) or not try_int(args[1]):
        return "请输入数字！"
    num, x = map(int, args)
    if num in allowed_group:
        if x != mah[num]:
            mah[num] = x
            return "修改成功！"
        return "修改成功！虽然但是并没有改变"
    return "没有这个群聊"

def del_group(user_id, args):
    if not try_int(args[0]):
        return "请输入数字！"
    num = int(args[0])
    if num in allowed_group:
        allowed_group.remove(num)
        group_thread_dict[num].join(100)
        group_thread_dict.pop(num)
        xxque.pop(num)
        bname.pop(num)
        mah.pop(num)
        return "删除成功！"

    return "这个群并没有被允许"

def ban_id(user_id, args):
    if (len(args) == 1):
        args.append(-1)
    if not try_int(args[0]) or not try_int(args[1]):
        return "请输入数字！"
    num, ti = map(int, args)
    if num in admins:
        return "不能封禁管理员哦"
    if ti != -1:
        ti += time.time()
    black_list[num] = ti
    return "封禁成功！"

def unban_id(user_id, args):
    if not try_int(args[0]):
        return "请输入数字！"
    num = int(args[0])
    if num in black_list:
        black_list.pop(num)
        return "解封成功！"
    return "该用户未封禁"

def query(user_id, args):
    fmt = "当前时间: {}\n当前允许的群聊：{}\n当前群聊bname: {}\n当前群聊mah: {}\n当前管理员: {}\n当前黑名单：{}\n当前links: {}"
    return fmt.format(time.time(), str(allowed_group), str(bname), str(mah), str(admins), str(black_list), str(link_group_dict))

# def add_image(user_id, args):
#     if len(args) == 1:
#         args.append(None)
#     img_list = getimg_bytelist(args[0])
#     if not img_list:
#         return "没有发现图片"
#     resp = ''
#     status_dict = {-1: "加载图片失败", -3: "图片描述不合法", -2: "未知错误，可以联系管理员或开发者", 1: "未识别到文字", 0: "添加成功！"}
#     for i in range(len(img_list)):
#         status, descrip, filename = mimg.add_image(img_list[i], user_id, args[1])
#         resp += '第{}张图片: '.format(i) + status_dict[status] + '\n'
#         if not status:
#             resp += descrip + '\n' + filename + '\n'
#     return resp

# def del_all_image(user_id, args):
#     if not try_int(args[0]):
#         return "请输入数字！"
#     status = mimg.del_folder(args[0])
#     if status == 0:
#         return "删除成功！"
#     return "不存在此人上传的照片"
    
# def del_image(user_id, args):
#     status = mimg.del_file('img/{}/{}'.format(user_id, args[0]))
#     if status == 0:
#         return "删除成功！"
#     return "照片不存在"

def link_group(user_id, args):
    if not try_int(args[0]):
        return "请输入数字！"
    group = int(args[0])
    if group not in allowed_group:
        return "不是被允许的群聊！"
    link_group_dict[user_id] = group
    return "连接成功！"

def close_link(user_id, args):
    if user_id not in link_group_dict:
        return "您还没有连接群聊机器人！"
    link_group_dict.pop(user_id)
    return "断连成功！"

def gen_nhwc_img(user_id, args):
    return gen_img(args[0], args[1])

def force_link_group(user_id, args):
    if not try_int(args[0]) or not try_int(args[1]):
        return "请输入数字！"
    us_id= int(args[0])
    group = int(args[1])
    if group not in allowed_group:
        return "不是被允许的群聊！"
    link_group_dict[us_id] = group
    return "连接成功！"

def del_link(user_id, args):
    if not try_int(args[0]):
        return "请输入数字！"
    us_id= int(args[0])
    if us_id not in link_group_dict:
        return "该用户没有连接群聊！"
    del link_group_dict[us_id]
    return "删除成功！"
    

command_list = {
    '/addadmin': add_admin,
    '/deladmin': del_admin,
    '/addgroup': add_group,
    '/changegroup': change_group,
    '/delgroup': del_group,
    '/ban': ban_id,
    '/unban': unban_id,
    '/query': query,
    '/help': help_func,
    # '/addimage': add_image,
    # '/delallimage': del_all_image,
    # '/delimage': del_image,
    '/link': link_group,
    '/closelink': close_link,
    '/genimg': gen_nhwc_img,
    '/forcelink': force_link_group,
    '/dellink': del_link,
}

def get_type_time(string):
    """
    打字时间模拟
    """
    l = len(string.encode(encoding='utf-8'))
    return l / (6 * (1 + 1 / (1 + math.exp((l - 10) / 6))))
    # return 1.5 + 0.65*len(string)

def send_msg(resp_dict):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    ip = '127.0.0.1'
    client.connect((ip, 5700))

    msg_type = resp_dict['msg_type']  # 回复类型（群聊/私聊）
    number = resp_dict['number']  # 回复账号（群号/好友号）
    msg = resp_dict['msg']  # 要回复的消息

    # 将字符中的特殊字符进行url编码
    msg = urllib.parse.quote(msg)

    if msg_type == 'group':
        payload = "GET /send_group_msg?group_id=" + str(number) + "&message=" + msg + " HTTP/1.1\r\nHost:" + ip + ":5700\r\nConnection: close\r\n\r\n"
    elif msg_type == 'private':
        payload = "GET /send_private_msg?user_id=" + str(number) + "&message=" + msg + " HTTP/1.1\r\nHost:" + ip + ":5700\r\nConnection: close\r\n\r\n"
            
    print("发送" + payload)
    client.send(payload.encode("utf-8"))
    client.close()
    return 0



def clxx(bot, group, botname, emotion):
    # response = claude_chat_by_slack_svc(bot)
    # response = chat_with_bot(bot)
    if ("/reset" in bot.prompt):
        bot.clear(origin_prompt.replace('顺顺鼠', botname))
        chatqw(bot)
        print("Reinited!")
        resp_dict = {'msg_type':'group','number': group,'msg': random.choice(rdans)}
        send_msg(resp_dict)
        return
    
    response = chatqw(bot)
    if not response:
        return

    if response == "a5a9c859-675d-468d-a807-53c0504bb615":
        if bot_disorder_cnt.get(group, 0):
            bot.clear(origin_prompt.replace('顺顺鼠', botname))
            chatqw(bot)
            print("Reinited!")
            return
        else:
            bot_disorder_cnt[group] = 1
        return

    response = response.replace(botname + ":", "")
    response = response.replace(botname + "：", "")
    response = response.replace("你:", "")
    response = response.replace("你：", "")
    response = response.strip()

    # for resp in re.split('。|，', response):
    #     if ("我不是" + botname in resp) or resp.startswith('作为一个人工智能'):
    #         # bot = bardbot(origin_prompt.replace('顺顺鼠', botname))
    #         break
            # bot.bard = Chatbot(token, token2)
    
    for i in cut_sentence_with_quotation_marks(response):
        j = i
        if i.endswith('。') and not i.endswith('。。') and i.strip('。'):
            j = i.rstrip('。')
        if not j:
            continue
        resp_dict = {'msg_type':'group', 'number':group, 'msg':j}
        time.sleep(get_type_time(j))
        send_msg(resp_dict)

    sent_dict = ht.build_sent_dict(mimg.sentlist, min_times = 1, scale = "+-1")

    emotion[0] += ht.analyse_sent(response)
    print("emotion:", ht.analyse_sent(response), "current:", emotion[0])
    emo = math.log(abs(emotion[0])) if abs(emotion[0]) > 0 else -math.inf
    if random.random() < (1 / (1 + math.exp(-emo))) ** 3: #判断情绪化程度以及三思而后行
        pic = mimg.find(response)
        if pic:
            resp_dict = {'msg_type':'group', 'number':group, 'msg':'[CQ:image,file=file://{}]'.format(pic)}
            send_msg(resp_dict)

def xxque2str():
    res = []
    for group in xxque:
        res.append(f'{group}: Queue()')
    res = ', '.join(res)
    res = '{' + res + '}'
    return res

def quit(signum, frame):
    for group in xxque:
        xxque[group].queue.clear()

    conf['base']['allowed_group'] = str(allowed_group)
    conf['base']['xxque'] = xxque2str()
    conf['base']['bname'] = str(bname)
    conf['base']['mah'] = str(mah)
    conf['base']['admins'] = str(admins)
    conf['base']['black_list'] = str(black_list)
    conf['base']['link_group_dict'] = str(link_group_dict)

    with open('setting.ini', 'w') as f:
        conf.write(f)

    # with open('setting.p', 'wb') as f:
    #     import pickle
    #     pickle.dump((allowed_group, xxque, bname, mah, admins), f)
    global if_esc, end_socket
    if_esc = True
    end_socket = True
    
    for id, tt in group_thread_dict.items():
        tt.join(5)
    print("group thread ended!")
    # socket_thread.join()
    print("socket thread ended!")

    print("Bye!")
    sys.exit(0)

def getmsg(group):
    res = None
    try:
        res = xxque[group].get(timeout=60)
    except Empty:
        pass
    finally:
        return res
    # if len(xxque[group]) == 0:
    #     return None
    # else:
    #     return xxque[group].pop(0)

import datetime
get_time = lambda: datetime.datetime.now().strftime("%Y.%m.%d-%H:%M:%S\n")

def qxx(group, botname):
    # bot = ClaudeChatReqDto(prompt = origin_prompt)
    # claude_chat_by_slack_svc(bot)

    # bot = tyqwbot(prompt = origin_prompt, hist = [])
    # chat_with_bot(bot)
    emotion = [0.0]
    mahui = mah[group]
    fop = origin_prompt.replace('顺顺鼠', botname)
    fpr = prestr.replace('顺顺鼠', botname)

    bot = qwbot(fop)
    chatqw(bot)
    bot_list[group] = bot
    bot_lock_list[group] = Lock()

    print('inited!')

    msg = []
    cs = random.randint(1, mahui)
    lst = time.time() - 3
    while (True):
        if group not in allowed_group or if_esc:
            bot_list.pop(group)
            bot_lock_list.pop(group)
            break

        mahui = mah[group]
        if len(msg) >= cs and time.time() > lst + 3:
            msg.append(f'{botname}:_')
            lst = time.time()
            bot_lock_list[group].acquire()
            bot.prompt = get_time() + fpr + str(msg) + poststr
            clxx(bot, group, botname, emotion)
            bot_lock_list[group].release()
            # while len(msg) > 9:
            #     msg.pop(0)
            msg.clear()
            cs = random.randint(0, mahui)
            #rev = rev_msg()

            if random.randint(0, 29) == 0:
                bot_lock_list[group].acquire()
                bot.prompt = fop
                chatqw(bot)
                bot_lock_list[group].release()

        if xxque[group].qsize() > cs:
            cs = cs * 2
        rev = getmsg(group)
        if (rev == None):
            continue
        print(rev)

        if rev["post_type"] == "message":
            if rev["message_type"] == "group" and rev['group_id'] == group: #群聊
                msgfmt = expand_forward(rev['message'])
                msgfmt = msgfmt.replace(f'[CQ:at,qq={bot_id}]', f'@{botname}')
                msgfmt = getimg(msgfmt)
                
                msg.append('{}({})({}):{}'.format(rev['sender']['nickname'], rev['sender']['card'], rev['sender']['user_id'], msgfmt))

                # tmpimg = getimg(msgfmt)
                # if tmpimg: 
                #     if not bot.img_byte[0]:
                #         bot.img_byte.pop(0)
                #     bot.img_byte += tmpimg
                if (f"[CQ:at,qq={bot_id}]" in rev["raw_message"] or ("[CQ:at,qq=all]" in rev["raw_message"] and random.randint(0, 4) == 0)) and time.time() > lst + 3:
                    msg.append('顺顺鼠:_')
                    bot_lock_list[group].acquire()
                    bot.prompt = get_time() + fpr + str(msg) + poststr
                    clxx(bot, group, botname, emotion)
                    bot_lock_list[group].release()
                    msg.clear()
                    lst = time.time()

                    if random.randint(0, 29) == 0:
                        bot_lock_list[group].acquire()
                        bot.prompt = fop
                        chatqw(bot)
                        bot_lock_list[group].release()
            else:
                continue
        else:
            continue

def try_int(s):
    try:
        int(s)
        return True
    except ValueError:
        return False

last_private_time = {}
coherent_rapid_time = {}
is_processing = {}

def prxx(user_id, args, nickname):
    if not args:
        return ''
    if args[0][0] != '/':
        if user_id not in link_group_dict:
            return ''
        group_id = link_group_dict[user_id]
        if group_id not in allowed_group:
            link_group_dict.pop(user_id)
            return '您连接的群聊已被删除，自动为您断开连接'
        bot_lock_list[group_id].acquire()
        bot = bot_list[group_id]
        msg = ' '.join(args)
        msg = getimg(expand_forward(msg))
        bot.prompt = get_time() + '["**私聊消息**：{}({}):{},顺顺鼠:_"]'.format(nickname, user_id, msg) + poststr
        res = chatqw(bot)
        if res == "a5a9c859-675d-468d-a807-53c0504bb615":
            if bot_disorder_cnt.get(group_id, 0):
                bot.clear(origin_prompt.replace('顺顺鼠', botname))
                chatqw(bot)
                print("Reinited!")
            else:
                bot_disorder_cnt[group_id] = 1
            bot_lock_list[group_id].release()
            return '？你说啥没听清'
        botname = bname[group_id]
        res = res.replace(botname + ":", "")
        res = res.replace(botname + "：", "")
        res = res.replace("你:", "")
        res = res.replace("你：", "")
        res = res.strip()
        bot_lock_list[group_id].release()
        return res
    if user_id in is_processing and is_processing[user_id]:
        resp_dict = {'msg_type': 'private', 'number': user_id, 'msg': '上一条消息还未处理结束'}
        return resp_dict['msg']
    if user_id in black_list:
        if black_list[user_id] == -1 or black_list[user_id] > time.time():
            msg = ''
            rest_time = black_list[user_id] - time.time()
            if rest_time >= 0:
                msg = '{} 秒后解封'.format(rest_time)
            else:
                msg = '永久封禁'
            resp_dict = {'msg_type':'private', 'number':user_id, 'msg' : '您正在被封禁中，' + msg}
            # send_msg(resp_dict)
            return resp_dict['msg']
        black_list.pop(user_id)

    if user_id not in last_private_time:
        last_private_time[user_id] = 0
        coherent_rapid_time[user_id] = 0

    if time.time() - last_private_time[user_id] < 2:
        resp_dict = {'msg_type':'private', 'number':user_id, 'msg' : '发送消息频率过快'}
        coherent_rapid_time[user_id] += 1
        if coherent_rapid_time[user_id] >= 5:
            black_list[user_id] = time.time() + 300
            resp_dict['msg'] += '，您已经被封禁，请五分钟后再试'
        # send_msg(resp_dict)
        return resp_dict['msg']

    last_private_time[user_id] = time.time()
    coherent_rapid_time[user_id] = 0
    is_processing[user_id] = True
    resp_dict = {'msg_type':'private', 'number':user_id, 'msg' : ''}
    func = command_list.get(args[0], command_list['/help'])

    if args[0] in command_list:
        ppt = command_property[args[0]]
        if not (ppt == 0 or (ppt == 1 and user_id in admins) or (ppt == 2 and user_id == admins[0])):
            resp_dict['msg'] = "权限不足！"
            # send_msg(resp_dict)
            is_processing[user_id] = False
            return resp_dict['msg']

    if args[0] not in command_list or len(args[1:]) in command_args[args[0]]:
        resp_dict['msg'] = func(user_id, args[1:])
    else:
        resp_dict['msg'] = '参数有误！\n' + help_func(user_id, [args[0]])
    # send_msg(resp_dict)
    is_processing[user_id] = False
    return resp_dict['msg']

def main():
    signal.signal(signal.SIGINT, quit)

    global allowed_group, xxque, bname, mah, admins, black_list, link_group_dict
    conf.read('setting.ini')
    allowed_group = eval(conf['base']['allowed_group'])
    xxque = eval(conf['base']['xxque'])
    bname = eval(conf['base']['bname'])
    mah = eval(conf['base']['mah'])
    admins = eval(conf['base']['admins'])
    black_list = eval(conf['base']['black_list'])
    link_group_dict = eval(conf['base']['link_group_dict'])
    # with open('setting.p', 'rb') as f:
    #     import pickle
    #     allowed_group, xxque, bname, mah, admins = pickle.load(f)
    
    for gg in allowed_group:
        tt = Thread(target=qxx, args=(gg, bname[gg]))
        tt.start()
        group_thread_dict[gg] = tt
        time.sleep(5)

    global socket_thread
    socket_thread = Thread(target=run_flask_thread, args=(prxx,), daemon = True)
    socket_thread.start()

    while (True):
        rev = rev_msg()
        if not rev:
            continue
        if rev["post_type"] == "message":
            if rev["message_type"] == "group" and rev['group_id'] in allowed_group: #群聊
                # print(rev, rev['group_id'])
                xxque[rev['group_id']].put(rev)
        else:
            continue

if __name__ == "__main__":
    main()
