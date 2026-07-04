from typing import Dict, List, Optional


class HTMLNode:
    def __init__(
        self,
        tag: Optional[str] = None,
        value: Optional[str] = None,
        children: Optional[List["HTMLNode"]] = None,
        props: Optional[Dict[str, str]] = None,
    ) -> None:
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props

    def to_html(self) -> str:
        raise NotImplementedError("to_html method not implemented")

    def props_to_html(self) -> str:
        if self.props is None:
            return ""
        props_html = ""
        for prop in self.props:
            props_html += f' {prop}="{self.props[prop]}"'
        return props_html

    def __repr__(self) -> str:
        return f"HTMLNode({self.tag}, {self.value}, children: {self.children}, {self.props})"
    

class LeafNode(HTMLNode):
    def __init__(
        self,
        tag: str,
        value: str,
        props: Optional[Dict[str, str]] = None,
    ) -> None:
        super().__init__(tag, value, None, props)

    def to_html(self) -> str:
        if self.value is None:
            raise ValueError("invalid HTML: no value")
        if self.tag is None:
            return self.value
        return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"

    def __repr__(self) -> str:
        return f"LeafNode({self.tag}, {self.value}, {self.props})"
    

class ParentNode(HTMLNode):
    def __init__(
        self,
        tag: str,
        children: List[HTMLNode],
        props: Optional[Dict[str, str]] = None,
    ) -> None:
        super().__init__(tag, None, children, props)

    def to_html(self) -> str:
        if self.tag is None:
            raise ValueError("invalid HTML: no tag")
        if self.children is None:
            raise ValueError("invalid HTML: no children")
        children_html = ""
        for child in self.children:
            children_html += child.to_html()
        return f"<{self.tag}{self.props_to_html()}>{children_html}</{self.tag}>"

    def __repr__(self) -> str:
        return f"ParentNode({self.tag}, children: {self.children}, {self.props})"
    
def markdown_to_html_node(markdown: str) -> HTMLNode:
    try:
        from .blocktype import BlockType, block_to_block_type
    except ImportError:
        from blocktype import BlockType, block_to_block_type

    try:
        from .textnode import markdown_to_blocks, text_node_to_html_node, text_to_text_nodes
    except ImportError:
        from textnode import markdown_to_blocks, text_node_to_html_node, text_to_text_nodes

    blocks = markdown_to_blocks(markdown)
    html_nodes = []
    for block in blocks:
        block_type = block_to_block_type(block)
        if block_type == BlockType.HEADING:
            level = block.count("#")
            text = block[level + 1 :].strip()
            text_nodes = text_to_text_nodes(text)
            children = [text_node_to_html_node(node) for node in text_nodes]
            html_nodes.append(ParentNode(f"h{level}", children))
        elif block_type == BlockType.CODE:
            code = "\n".join(block.split("\n")[1:-1]) + "\n"
            html_nodes.append(ParentNode("pre", [LeafNode("code", code)]))
        elif block_type == BlockType.QUOTE:
            quote = "\n".join(line[2:] for line in block.split("\n"))
            text_nodes = text_to_text_nodes(quote)
            children = [text_node_to_html_node(node) for node in text_nodes]
            html_nodes.append(ParentNode("blockquote", children))
        elif block_type == BlockType.ULIST:
            items = [line[2:] for line in block.split("\n")]
            list_items = []
            for item in items:
                text_nodes = text_to_text_nodes(item)
                children = [text_node_to_html_node(node) for node in text_nodes]
                list_items.append(ParentNode("li", children))
            html_nodes.append(ParentNode("ul", list_items))
        elif block_type == BlockType.OLIST:
            items = [line[line.index(".") + 2 :] for line in block.split("\n")]
            list_items = []
            for item in items:
                text_nodes = text_to_text_nodes(item)
                children = [text_node_to_html_node(node) for node in text_nodes]
                list_items.append(ParentNode("li", children))
            html_nodes.append(ParentNode("ol", list_items))
        else:  # BlockType.PARAGRAPH
            text = " ".join(block.splitlines())
            text_nodes = text_to_text_nodes(text)
            children = [text_node_to_html_node(node) for node in text_nodes]
            html_nodes.append(ParentNode("p", children))
    return ParentNode("div", html_nodes)