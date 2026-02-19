def _tokenize(text: str) -> set[str]:
    return {t.lower() for t in text.replace("/", " ").replace("_", " ").split() if t}


class AlignService:
    def align_entities(self, text_entities: list[dict], code_entities: list[dict]) -> list[tuple[str, str]]:
        alignments = []
        for text in text_entities:
            t_tokens = _tokenize(text.get("title", ""))
            for code in code_entities:
                c_tokens = _tokenize(code.get("name", ""))
                if t_tokens & c_tokens:
                    alignments.append((text["id"], code["id"]))
        return alignments

    def fuse_graphs(self, alignments: list[tuple[str, str]]) -> list[tuple[str, str]]:
        return alignments
