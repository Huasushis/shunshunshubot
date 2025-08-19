import regex as re

def normal_cut_sentence(text):
    # text = re.sub('([。！？\?])([^’”])',r'\1\n\2',text)#普通断句符号且后面没有引号
    # text = re.sub('(\.{3,6})([^’”])',r'\1\n\2',text)#英文省略号且后面没有引号
    # text = re.sub('(\…{1,2})([^’”])',r'\1\n\2',text)#中文省略号且后面没有引号
    # text = re.sub('([。！？\?\.{6}\…{2}][’”])([^，。！？\?])',r'\1\n\2',text)#断句号+引号且后面没有引号“”
    text = re.sub(r'([。！？\?～])(?![^’”]*[’”])(?![。！？\?～])', r'\1\n', text)#普通断句符号且后面没有引号
    text = re.sub(r'(\.{3})(?![^’”]*[’”])(?![。！？\?\.{3}])', r'\1\n', text)#英文省略号且后面没有引号
    text = re.sub(r'(\…{1})(?![^’”]*[’”])(?![。！？\?\…{1}])', r'\1\n', text)#中文省略号且后面没有引号
    text = re.sub(r'([。！？\?\.{3}\…{1}][’”])([^，。！？\?])', r'\1\n\2', text)#断句号+引号
    text = text.strip()
    return text.split('\n')

def cut_sentence_with_quotation_marks(text):
    return normal_cut_sentence(text)
    # p = re.compile("“.*?”")
    # list = []
    # index = 0
    # length = len(text)
    # for i in p.finditer(text):
    #     temp = ''
    #     start = i.start()
    #     end = i.end()
    #     if end < length and text[end] == '？':
    #         end = end + 1
    #     for j in range(index, start):
    #         temp += text[j]
    #     if temp != '':
    #         temp_list = normal_cut_sentence(temp)
    #         list += temp_list
    #     temp = ''
    #     for k in range(start, end):
    #         temp += text[k]
    #     if temp != ' ':
    #         list.append(temp)
    #     index = end
    # list += normal_cut_sentence(text[index:])
    # return list
