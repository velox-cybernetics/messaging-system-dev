#*****IMPORTS*****
import ast
import base64
import os
import re

import httpx


#*****GITHUB*****
#needs read and write on the contents of the repo, nothing else
GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN") or ""

GITHUB_URL: str = "https://api.github.com/repos/velox-cybernetics/messaging-system-dev/contents"

GITHUB_BRANCH: str = "main"

GITHUB_SECONDS: int = 30


#*****PLACES*****
EXAMPLES_FOLDER: str = "src/model_instructions/all_examples"

#custom services has 3 generators, so each one has its own examples
C_S_RESPONSE_NAMES: dict[str, str] = {"c_s_aa": "acknowledge_ask_exs", "c_s_ar": "acknowledge_reask_prompt_exs", "c_s_arh": "acknowledge_restrict_hil_prompt_exs"}

#takes in the type and code of an example, hands back the file it goes in and the name of its examples there
def find_place(example_type: str, code: str) -> tuple[str, str]:
    #s_p_0 to s_p, a response or a regen already comes as just the branch
    branch: str = re.sub(r"_\d+$", "", code)


    #*****ROUTE*****
    #the router examples have no name, the function just returns them
    if(example_type == "route"):
        return "router_exs.py", "return"


    #*****RESPONSE*****
    if(example_type == "response"):
        if(code in C_S_RESPONSE_NAMES):
            return "c_s_exs/c_s_generate_exs.py", C_S_RESPONSE_NAMES[code]

        #the only branch without its own folder
        if(branch == "b_o"):
            return "b_o_exs.py", "b_o_generator_examples"

        return f"{branch}_exs/{branch}_generate_exs.py", f"{branch}_generator_examples"


    #*****REGEN*****
    if(example_type == "regen"):
        return f"{branch}_exs/{branch}_generate_exs.py", f"{branch}_regenerator_examples"


    #*****ANALYZER*****
    if(example_type == "analyzer"):
        #custom services spells it without the s
        if(branch == "c_s"):
            return "c_s_exs/c_s_analyze_exs.py", f"{code}_analyzer_example"

        return "s_p_exs/s_p_analyze_enforce_exs.py", f"{code}_analyzer_examples"


    #*****ENFORCER*****
    if(branch == "s_p"):
        return "s_p_exs/s_p_analyze_enforce_exs.py", f"{code}_enforcer_examples"

    return f"{branch}_exs/{branch}_enforce_exs.py", f"{code}_enforcer_examples"


#*****ADDING*****
#puts the example at the end of its list with the next number, hands back the new file and that number, 0 means its already in there
def add_to_file(file_text: str, name: str, example_text: str) -> tuple[str, int]:
    #*****FIND THE LIST*****
    list_start: str = f'{name}: str = """'

    if(name == "return"):
        list_start = 'return """'

    start: int = file_text.find(list_start)

    if(start == -1):
        raise RuntimeError(f"the system has no {name}")

    start += len(list_start)

    end: int = file_text.index('"""', start)

    old_examples: str = file_text[start:end]


    #*****MAKE IT SAFE*****
    #it sits inside a python string, so a \ or a """ in it would break the file or change what the model reads
    safe_text: str = example_text.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')

    #everything under Ex N: is the example itself
    safe_lines: str = safe_text.removeprefix("    Ex N:\n")

    if(safe_lines in old_examples):
        return file_text, 0


    #*****NUMBER*****
    number: int = 1

    for old_number in re.findall(r"^ *Ex (\d+):", old_examples, re.MULTILINE):
        if(int(old_number) >= number):
            number = int(old_number) + 1


    #*****PUT IT IN*****
    written_examples: str = old_examples.rstrip()

    #whatever sat between the last example and the closing quotes stays there
    list_end: str = old_examples[len(written_examples):]

    gap: str = "\n\n"

    #first example of an empty list
    if(written_examples == ""):
        gap = "\n"

        list_end = "\n"

    new_examples: str = f"{written_examples}{gap}    Ex {number}:\n{safe_lines}{list_end}"

    new_file: str = file_text[:start] + new_examples + file_text[end:]

    #a broken file takes the whole system down, so python reads it before it goes anywhere
    ast.parse(new_file)

    return new_file, number


#*****PUSH*****
#reads the file off github, adds the example and commits it, hands back where it went and its number
async def push_example(example_type: str, code: str, example_text: str) -> tuple[str, int]:
    file_path, name = find_place(example_type, code)

    file_url: str = f"{GITHUB_URL}/{EXAMPLES_FOLDER}/{file_path}"

    headers: dict[str, str] = {"Authorization": f"Bearer {GITHUB_TOKEN}", "Accept": "application/vnd.github+json"}

    async with httpx.AsyncClient(timeout=GITHUB_SECONDS) as client:
        #*****READ*****
        file_response = await client.get(file_url, headers=headers, params={"ref": GITHUB_BRANCH})

        if(file_response.status_code != 200):
            raise RuntimeError(f"github could not read {file_path}, {file_response.status_code}")

        file: dict = file_response.json()

        file_text: str = base64.b64decode(file["content"]).decode()


        #*****ADD*****
        new_file, number = add_to_file(file_text, name, example_text)

        if(number == 0):
            return file_path, 0


        #*****COMMIT*****
        #the sha says which version this was added to, github refuses it if the file changed since then
        commit: dict[str, str] = {"message": f"added Ex {number} to {file_path} from the testing site", "content": base64.b64encode(new_file.encode()).decode(), "sha": file["sha"], "branch": GITHUB_BRANCH}

        commit_response = await client.put(file_url, headers=headers, json=commit)

    if(commit_response.status_code == 409):
        raise RuntimeError("something else got pushed at the same time, push it again")

    if(commit_response.status_code != 200):
        raise RuntimeError(f"github refused the push, {commit_response.status_code}")

    return file_path, number
