"""Local inference only. Model receives no reviewed answers or other completions."""
import argparse
import time
from pathlib import Path
from .protocol import DATA, CONDITIONS, read, sha, verify_freeze, passages, messages, digest, dump


def run(out):
    import llama_cpp
    lock, model = verify_freeze(), read("model.json")
    path = DATA/"raw/models/qwen.gguf"
    if sha(path) != model["sha256"] or llama_cpp.__version__ != model["runtime"]:
        raise ValueError("Unexpected weights or runtime")
    inputs = dict(passages())
    if sha(DATA/"manifest.json") != lock["manifest"]:
        raise ValueError("Source manifest changed")
    out.mkdir(parents=True,exist_ok=False)
    llm = llama_cpp.Llama(model_path=str(path), **model["init"])
    for i,(key,text) in enumerate(inputs.items()):
        for c in CONDITIONS[::1 if i%2==0 else -1]:
            prompt = messages(key,text,c)
            if digest(prompt) != lock["prompts"][key][c]:
                raise ValueError(f"{key} input differs from freeze")
            llm.reset()
            start = time.monotonic()
            result = llm.create_chat_completion(messages=prompt, **model["generation"],
                response_format={"type":"json_object","schema":read("schema.json")})
            choice = result["choices"][0]
            record = dict(key=key,condition=c,model=model["sha256"],prompt=digest(prompt),
                raw=choice["message"]["content"],finish=choice["finish_reason"],
                usage=result["usage"],seconds=round(time.monotonic()-start,3))
            dump(out/(key.replace("/","-")+"-"+c+".json"),record)
            print(key,c,record["finish"],record["seconds"],flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
