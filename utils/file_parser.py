import re


def extract_files(response):

    pattern = r"FILE:\s*(.*?)\n```(?:\w+)?\n(.*?)```"

    matches = re.findall(
        pattern,
        response,
        re.DOTALL
    )

    return matches


