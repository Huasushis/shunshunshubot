from flask import Flask, request, jsonify
import json
import regex as re
from queue import Queue
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)
msg_que = Queue()
__prxx = None

@app.route('/', methods=['POST'])
def handle_message():
    try:
        rev = request.get_json()
        if rev['post_type'] == 'message' and rev['message_type'] == 'private':
            print(rev)
            reply = __prxx(rev['user_id'], re.split(r'[ \n]+', rev['message']), rev['sender']['nickname'])
            if not reply:
                return '', 200
            import time
            import random
            time.sleep(random.uniform(1, 2))
            resp_dict = {'context': rev, 'reply': reply, 'auto_escape': False}
            return jsonify(resp_dict)

        msg_que.put(rev)
        return '', 200
    except Exception as e:
        print("listen error:", e)
        return '', 500

def rev_msg():
    return msg_que.get()

def run_flask_thread(prxx):
    global __prxx
    __prxx = prxx
    app.run(host='127.0.0.1', port=5701)

if __name__ == "__main__":
    run_flask_thread(foo)
