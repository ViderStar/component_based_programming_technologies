"""The handout's script.py: JSON in argv[1], JSON out on stdout; C# starts it with Process."""

import json
import os
import sys

# read the argument from C#
input_data = json.loads(sys.argv[1])
numbers = input_data["numbers"]
result = {
    "sum": sum(numbers),
    "mean": sum(numbers) / len(numbers),
    "status": "ok",
    "python": sys.version.split()[0],
    "pid": os.getpid(),
}

# print JSON to stdout so that C# can read it
print(json.dumps(result))
