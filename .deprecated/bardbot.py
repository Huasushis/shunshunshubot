from bardapi import Bard
# from Bard import Chatbot
import requests

token = ''
# token2 = 'sidts-'

proxies = {
    'http': 'http://64.225.8.203:9999',
    'https': 'https://64.225.8.203:9999'
}


class bardbot:
    def __init__(self, prompt):
        self.session = requests.Session()
        self.prompt = prompt
        self.session.headers = {
            "Host": "bard.google.com",
            "X-Same-Domain": "1",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36",
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
            "Origin": "https://bard.google.com",
            "Referer": "https://bard.google.com/",
        }
        self.session.cookies.set("__Secure-1PSID", token)
        # self.session.cookies.set("__Secure-1PSIDTS", token2)
        self.bard = Bard(token=token, session=self.session, timeout=30)
        # self.bard = Chatbot(token, token2)
    def clear(self, prompt):
        self.session = requests.Session()
        self.prompt = prompt
        self.session.headers = {
            "Host": "bard.google.com",
            "X-Same-Domain": "1",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36",
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
            "Origin": "https://bard.google.com",
            "Referer": "https://bard.google.com/",
        }
        self.session.cookies.set("__Secure-1PSID", token)
        # self.session.cookies.set("__Secure-1PSIDTS", token2)
        self.bard = Bard(token=token, session=self.session, timeout=30)
        # self.bard = Chatbot(token, token2)


def chatbard(bot: bardbot):
    ans = bot.bard.get_answer(bot.prompt)
    return ans['content']
    # return bot.bard.ask(bot.prompt)
