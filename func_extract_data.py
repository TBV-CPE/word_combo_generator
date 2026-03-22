from random import randint, choice
from re import sub

full_dataset_path = "data/full_datasets/"
trimmed_dataset_path = "data/trimmed_datasets/"

# filters is a list of tuples
def extract_from_source(category_name, numbers_of_words_to_retrieve, filters):
    category_name = category_name.lower()

    if filters is None or len(filters) == 0 or (len(filters) == 1 and filters[0][0] == "All"):
        # no filters, so we extract from the .exc file directly
        return extract_from_file(category_name, numbers_of_words_to_retrieve)
    else:
        # there are filters, so we have to check multiple files
        # each time we will randomize the file in which to search in
        return extract_from_files(category_name, numbers_of_words_to_retrieve, filters)

def extract_from_files(category_name, numbers_of_words_to_retrieve, filters):
    # 1st: get which files to read inside of
    dict_files_to_read_from = {}
    for i in range(numbers_of_words_to_retrieve):
        rand_file = category_name + "." + choice(filters)[0]
        if rand_file in dict_files_to_read_from:
            dict_files_to_read_from[rand_file] += 1
        else:
            dict_files_to_read_from[rand_file] = 1

    # 2nd: now that we know how many times we need to read each file, we read them one by one
    dict_files_to_read_from, words = read_from_files(dict_files_to_read_from)

    # 3rd, if a line is empty, we need to call back the read function to read with a different index
    new_dict = {k: v for k,v in dict_files_to_read_from.items() if v > 0}
    while len(new_dict.items()) != 0:
        new_dict = {k: v for k, v in new_dict.items() if v > 0}
        new_dict, new_words = read_from_files(new_dict)
        words.extend(new_words)

    # return final result
    return words

def read_from_files(dict_files_to_read_from):
    words = []
    for rand_file in dict_files_to_read_from:
        # open it to get the length
        with open(trimmed_dataset_path + rand_file, 'r') as file:
            file_len = len(file.readlines())
            file.seek(0)  # here to reset the pointer, otherwise the file cannot be read again

            # for each file we read x times
            rand_indexes = []
            for i in range(dict_files_to_read_from[rand_file]):
                # get a random indexes to read from
                rand_indexes.append(randint(0, file_len - 1))
            for index, line in enumerate(file):
                if index in rand_indexes:
                    # remove special characters and spaces, and take first word
                    line = sub(r'[^a-zA-Z _]', '', line).replace("_", " ").strip()

                    # if line is empty, we will have to try another line afterward
                    if line is not None and len(line) > 0:
                        dict_files_to_read_from[rand_file] -= 1
                        words.append(line.split()[0])
            file.close()
    return [dict_files_to_read_from, words]


def extract_from_file(filename, numbers_of_words_to_retrieve, extension=".exc"):
    words = []
    with open(full_dataset_path + filename + extension, 'r') as file:
        data_len = len(file.readlines())
        file.seek(0) # here to reset the pointer, otherwise the file cannot be read again

        indexes = []
        for index in range(numbers_of_words_to_retrieve):
            indexes.append(randint(0, data_len - 1))

        # reading file and only keeping line that interests us
        for index, line in enumerate(file):
            if index in indexes:
                # only keep second word on the line
                words.append(line.split()[1])

    return words