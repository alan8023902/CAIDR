import re


def _tokenize(text: str) -> set[str]:
    return {t.lower() for t in re.split(r"\W+", text or "") if t}


def build_features(issue: dict, code: dict) -> list[float]:
    issue_text = f"{issue.get('title', '')} {issue.get('description', '')}"
    code_text = f"{code.get('name', '')} {code.get('file_path', '')}"
    i_tokens = _tokenize(issue_text)
    c_tokens = _tokenize(code_text)
    overlap = len(i_tokens & c_tokens) / max(len(i_tokens | c_tokens), 1)
    module_match = 1.0 if issue.get("module") and issue.get("module") in code.get("file_path", "") else 0.0
    path_depth = len((code.get("file_path") or "").split("/"))
    name_len = len(code.get("name") or "")
    return [overlap, module_match, float(path_depth), float(name_len)]
