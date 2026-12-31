"""Find setting names in a question and check whether the corpus covers them."""

import re
from typing import Mapping, Sequence


# Two or more words joined by "." or "_", such as linger.ms or LINGER_MS_CONFIG.
# Each word needs two letters, so "i.e." and "e.g." are not treated as names.
NAME_PATTERN = re.compile(r"\b[a-z]{2,}(?:[._][a-z]{2,})+\b")


def find_setting_names(text: str) -> list[str]:
    """Return the names in the text, written the official way (linger.ms).

    Names without a dot or underscore, such as acks, are not recognized
    because they look like ordinary words.
    """
    names = []
    for match in NAME_PATTERN.findall(text.lower()):
        name = match.removesuffix("_config").replace("_", ".")
        if name not in names:
            names.append(name)
    return names


def check_coverage(name: str, chunks: Sequence[Mapping[str, str]]) -> str:
    """Return "section", "mentioned", or "missing" for one setting name.

    Pass chunks from one version only, because versions can differ.
    """
    if any(chunk["setting"] == name for chunk in chunks):
        return "section"
    # Compare whole names, so timeout.ms does not match request.timeout.ms.
    if any(name in find_setting_names(chunk["text"]) for chunk in chunks):
        return "mentioned"
    return "missing"
