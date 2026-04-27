import json

def open_dict(filename):
    with open(filename, 'r') as file:
        return json.load(file)
    
def create_dict_by_length(filename):
    for letters in open_dict('dict.json'):
        for word in letters:
            print(word)