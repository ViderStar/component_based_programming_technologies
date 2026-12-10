# cython: language_level=3
# The handout's "easy way": this file is never built by setup.py, pyximport compiles it on import.


def say_hello(name):
    message = f"Hello, {name}!"
    print(message)
    return message
