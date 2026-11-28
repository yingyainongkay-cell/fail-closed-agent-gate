
import re
from dataclasses import dataclass, field
from typing import List
@dataclass
class ASTNode:
    level: int; title: str; content: str; children: List["ASTNode"] = field(default_factory=list)
def parse_markdown_to_ast(md):
    root = ASTNode(0, "ROOT", ""); stack = [root]; cur = []
    for line in md.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            if cur: stack[-1].content = "\n".join(cur).strip(); cur = []
            n = ASTNode(len(m.group(1)), m.group(2).strip(), "")
            while stack and stack[-1].level >= n.level: stack.pop()
            stack[-1].children.append(n); stack.append(n)
        else: cur.append(line)
    if cur: stack[-1].content = "\n".join(cur).strip()
    return root
