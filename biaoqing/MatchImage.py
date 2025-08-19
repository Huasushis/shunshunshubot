import time
import random
from PIL import Image
from io import BytesIO
# from paddleocr import PaddleOCR
import os
import uuid
import regex as re
import logging
import numpy as np
# from similarities import BertSimilarity
from gensim.models import Doc2Vec
from gensim.models.doc2vec import TaggedDocument
from gensim.test.utils import get_tmpfile

# ocr = PaddleOCR(use_angle_cls = True)

# print(__package__, __file__)

# 结巴分词库
import jieba_fast as jieba

#绝对路径
def pp(ppath):
  import os
  return os.path.join(os.getcwd(), os.path.dirname(__file__), ppath)

def softmax(x):
  e_x = np.exp(x - np.max(x))
  return list(e_x / np.sum(e_x, axis = 0))

#单个句子类
class Senten2vec():
  def __init__(self,  sentence):
    self.sentence, self.picture = sentence.split('#')
    self.picture = self.picture.strip()
    # self.sentence_word = []
    # self.sentence_vec = []

  # def __str__(self):
  #   return "sentence%s"%self.sentence + "\nsentence_vec%s\n"%self.sentence_vec

class MatchImage():
  def __init__(self, txt_file='img/imglist.txt'):
    self.txt_file = txt_file
    self.load()

  def load(self):
    # from gensim import corpora, models, similarities
    # 存放每一个句子实例的库
    self.dirty = False
    self.link_database = []
    self.sentlist = []
    # 存放模型
    # self.model = BertSimilarity(model_name_or_path="shibing624/text2vec-base-chinese")

    with open(pp(self.txt_file)) as fp:
      senten_list = fp.readlines()
      for senten_txt in senten_list:
        self.link_database.append(Senten2vec(senten_txt))

    # token_list = []
    for link in self.link_database:
      # token_list.append(jieba.lcut(link.sentence))
      self.sentlist.append(link.sentence)
    
    # self.model.add_corpus(self.sentlist)
    self.tagged_data = [TaggedDocument(words=sentence.split(), tags=[str(i)]) for i, sentence in enumerate(self.sentlist)]
    self.model = model = Doc2Vec(vector_size=100,  # 减少向量维度
                window=2,        # 窗口大小
                min_count=0,     # 忽略出现次数低于此值的词
                epochs=10,       # 减少训练迭代次数
                workers=4)
    self.model.build_vocab(self.tagged_data)
    self.model.train(self.tagged_data, total_examples=model.corpus_count, epochs=model.epochs)
    print("loaded!")

    # self.dic = corpora.Dictionary(token_list)
    # self.num_feature = len(self.dic.token2id)
    # corpus = [self.dic.doc2bow(doc) for doc in token_list]
    # self.tfidf = models.TfidfModel(corpus)
    # self.index = similarities.SparseMatrixSimilarity(self.tfidf[corpus], self.num_feature)

  def find(self, input_txt, simCondision=0.02):
    if not self.model or self.dirty:
      self.load()
    query_vec = self.model.infer_vector(input_txt.split())
    res = self.model.dv.most_similar([query_vec], topn=6)
    random.shuffle(res)
    print("sim", res[0][1])
    # for i in res:
    #   print(self.link_database[int(i[0])].sentence)
    if res[0][1] < simCondision:
      return None
    return pp(self.link_database[int(res[0][0])].picture)
    # res = self.model.search(input_txt, topn=6)
    # cs = random.choices(list(res[0]), [res[0][i] for i in res[0]])[0]
    # print("sim", res[0][cs])
    # if res[0][cs] < simCondision:
    #   return None
    # return pp(self.link_database[cs].picture)

    # vec_txt = self.dic.doc2bow(jieba.lcut(input_txt))
    # sim = self.index[self.tfidf[vec_txt]]
    # for i in range(len(self.link_database)):
    #   self.link_database[i].sim = sim[i]
    # sim = softmax(sim)
    # res = random.choices(self.link_database, sim)[0]
    # print("sim", res.sim)
    # if res.sim < simCondision:
    #   return None
    # else:
      # return pp(res.picture)

  def check_image_content(self, img_byte):
    try:
      image = Image.open(BytesIO(img_byte))
      image.verify()
      return True
    except (IOError, SyntaxError) as e:
      return False

  def check_description(self, descrip):
    # return True
    res = re.search(r'^[^#]+$', descrip)
    if res:
      return True
    else:
      return False

  # def add_image(self, img_byte, provider, descrip = None):
  #   if not self.check_image_content(img_byte):
  #     return -1, descrip, None
  #   try:
  #     image = Image.open(BytesIO(img_byte))
  #     path = pp('img/' + str(provider) + '/')
  #     if not os.path.exists(path):
  #       os.makedirs(path)
  #     filename = str(uuid.uuid4()) + '.' + image.format.lower()
  #     path = path + filename
  #     print("Image saved:", path)
  #     image.save(path)

  #     if descrip != None and not self.check_description(descrip):
  #       os.remove(path)
  #       return -3, descrip, None

  #     if not descrip:
  #       result = ocr.ocr(path)[0]
  #       txts = [line[1][0] for line in result]
  #       if not txts:
  #         os.remove(path)
  #         return 1, descrip, None
  #       descrip = '_'.join(txts)
  #       descrip = re.sub(r'[^\w\p{han}]+', '', descrip).strip()

  #     imglist = open(pp('img/imglist.txt'), 'a')
  #     checked_info = open(pp('img/checked.info'), 'a')
  #     checked_info.write('img/' + str(provider) + '/' + filename + '\n')
  #     imglist.write(descrip + '#' + 'img/' + str(provider) + '/' + filename + '\n')
  #     imglist.close()
  #     checked_info.close()
  #     self.dirty = True
  #     return 0, descrip, filename
  #   except Exception as e:
  #     return -2, descrip, None
  
  def del_file(self, filename):
    listfile = pp('img/imglist.txt')
    infofile = pp('img/checked.info')
    path = pp(filename)
    if not os.path.exists(path):
      return -1
    content = None
    with open(listfile, 'r') as f:
      content = f.readlines()
    with open(listfile, 'w') as f:
      for line in content:
        if '#' + filename not in line:
          f.write(line)
    with open(infofile, 'r') as f:
      content = f.readlines()
    with open(infofile, 'w') as f:
      for line in content:
        if filename not in line:
          f.write(line)
    os.remove(path)
    self.dirty = True
    return 0

  def del_folder(self, folder):
    listfile = pp('img/imglist.txt')
    infofile = pp('img/checked.info')
    path = pp('img/{}'.format(folder))
    if not os.path.exists(path):
      return -1
    content = None
    with open(listfile, 'r') as f:
      content = f.readlines()
    with open(listfile, 'w') as f:
      for line in content:
        if '#img/{}/'.format(folder) not in line:
          f.write(line)
    with open(infofile, 'r') as f:
      content = f.readlines()
    with open(infofile, 'w') as f:
      for line in content:
        if 'img/{}/'.format(folder) not in line:
          f.write(line)
    import shutil
    shutil.rmtree(path)
    self.dirty = True
    return 0
  
  # def load_from_folder(self, mode = 1): #mode 1: only file name, 2: only ocr, 3: filename + ocr
  #   imglist = open(pp('img/imglist.txt'), 'a')
  #   checked_info = open(pp('img/checked.info'), 'a+')
  #   checked_info.seek(0)
  #   checked_filelist = checked_info.readlines()
  #   Image_dir = 'img'
  #   tmp = os.getcwd()
  #   os.chdir(pp(Image_dir))
  #   for subdir in os.listdir():
  #     if not os.path.isdir(subdir):
  #       continue
  #     for filename in os.listdir(subdir):
  #       fulladdress = '/'.join((Image_dir, subdir, filename))

  #       if fulladdress + '\n' in checked_filelist:
  #         continue

  #       #试图对图片做OCR如果ＯＣＲ结果是空字符或者发生错误都放弃OCR
  #       try:
  #         txt = ''
  #         if (mode & 2):
  #           result = ocr.ocr(fulladdress)[0]
  #           txts = [line[1][0] for line in result]
  #           txt = '_'.join(txts)
  #           txt = re.sub(r'[^\w\p{han}]+', '', txt).strip()
  #         if (mode & 1):
  #           if txt:
  #             txt = txt + '_'
  #           txt = txt + os.path.splitext(filename)[0]
  #       except:
  #         continue
  #       if not txt:
  #         continue
  #       write_string = txt + '#' + Image_dir + '/' + subdir + '/' + filename +'\n'
  #       checked_info.write(fulladdress + '\n')
  #       imglist.write(write_string)
  #   imglist.close()
  #   checked_info.close()
  #   os.chdir(tmp)
  #   self.load()

if __name__ == "__main__":
  # lst = ocr.ocr("test.webp")
  # image = Image.open("test.webp")
  # os.makedirs(pp('img/test'))
  # image.save(pp("img/test/test." + image.format.lower()))
  # print(lst)

  img = MatchImage()
  print(img.find("你是神经吗？"))
  # img.load_from_folder()