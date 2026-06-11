from enum import Enum
import re
from htmlnode import LeafNode, ParentNode

class TextType(Enum):
	TEXT = "Plain Text"
	BOLD = "**Bold Text**"
	ITALIC = "_Italic Text_"
	CODE = "`Code Text`"
	LINK = "[anchor text](url)"
	IMAGE = "![alt text](url)"

class BlockType(Enum):
	PARAGRAPH = "Normal Paragraph"
	HEADING = "# Header"
	CODE = "```\nCode```"
	QUOTE = ">Quote"
	ULIST = "- Unordered List"
	OLIST = "1. Ordered List"


class TextNode:
	def __init__(self, text: str, text_type: TextType, url=None):
		self.text = text
		self.text_type = text_type
		self.url = url

	def __eq__(self, other):
		if self.text == other.text and self.text_type == other.text_type and self.url == other.url:
			return True

	def __repr__(self):
		return f"TextNode({self.text}, {self.text_type.value}, {self.url})"



def text_node_to_html_node(text_node: TextNode) -> LeafNode:
	if not isinstance(text_node.text_type, TextType):
		raise Exception("text type not valid")
	match text_node.text_type:
		case TextType.TEXT:
			return LeafNode(None, text_node.text, None)
		case TextType.BOLD:
			return LeafNode("b", text_node.text, None)
		case TextType.ITALIC:
			return LeafNode("i", text_node.text, None)
		case TextType.CODE:
			return LeafNode("code", text_node.text, None)
		case TextType.LINK:
			return LeafNode("a", text_node.text, {"href": text_node.url})
		case TextType.IMAGE:
			return LeafNode("img", text_node.text, {"src": text_node.url, "alt": text_node.text})
		


def split_nodes_delimiter(old_nodes: list[TextNode], delimiter: str, text_type: TextType) -> list[TextNode]:
	new_nodes = []
	for node in old_nodes:
		if node.text_type != TextType.TEXT:
			new_nodes.append(node)
		else:
			if node.text.count(delimiter) % 2 != 0:
				raise Exception("not valid markdown syntax")
			split_node = node.text.split(delimiter)
			for idx in range(0, len(split_node)):
				if idx % 2 == 0:
					if split_node[idx] != "":
						newNode = TextNode(split_node[idx], TextType.TEXT)
						new_nodes.append(newNode)
				else:
					newNode = TextNode(split_node[idx], text_type)
					new_nodes.append(newNode)
	return new_nodes



def extract_markdown_images(text):
	matches = re.findall(r"!\[(.*?)\]\((.*?)\)", text)
	
	return matches

def extract_markdown_links(text):
	matches = re.findall(r"\[(.*?)\]\((.*?)\)", text)
	
	return matches



def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        original_text = old_node.text
        images = extract_markdown_images(original_text)
        if len(images) == 0:
            new_nodes.append(old_node)
            continue
        for image in images:
            sections = original_text.split(f"![{image[0]}]({image[1]})", 1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, image section not closed")
            if sections[0] != "":
                new_nodes.append(TextNode(sections[0], TextType.TEXT))
            new_nodes.append(
                TextNode(
                    image[0],
                    TextType.IMAGE,
                    image[1],
                )
            )
            original_text = sections[1]
        if original_text != "":
            new_nodes.append(TextNode(original_text, TextType.TEXT))
    return new_nodes


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes = []
    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        original_text = old_node.text
        links = extract_markdown_links(original_text)
        if len(links) == 0:
            new_nodes.append(old_node)
            continue
        for link in links:
            sections = original_text.split(f"[{link[0]}]({link[1]})", 1)
            if len(sections) != 2:
                raise ValueError("invalid markdown, link section not closed")
            if sections[0] != "":
                new_nodes.append(TextNode(sections[0], TextType.TEXT))
            new_nodes.append(TextNode(link[0], TextType.LINK, link[1]))
            original_text = sections[1]
        if original_text != "":
            new_nodes.append(TextNode(original_text, TextType.TEXT))
    return new_nodes



def text_to_textnodes(text):
	nodes = [TextNode(text, TextType.TEXT)]

	nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
	nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
	nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)

	nodes = split_nodes_image(nodes)
	nodes = split_nodes_link(nodes)

	return nodes



def markdown_to_blocks(markdown: str) -> list[str]: 
	blocks = markdown.split("\n\n")
	result = []
	for b in blocks:
		if b.strip() != "":
			result.append(b.strip())
		
	return result

def block_to_block_type(block: str) -> BlockType:
	lines = block.split("\n")

	if block.startswith(("# ", "## ", "### ", "#### ", "##### ", "###### ")):
		return BlockType.HEADING
	if len(lines) > 1 and lines[0].startswith("```") and lines[-1].startswith("```"):
		return BlockType.CODE
	if block.startswith(">"):
		for line in lines:
			if not line.startswith(">"):
				return BlockType.PARAGRAPH
		return BlockType.QUOTE
	if block.startswith("- "):
		for line in lines:
			if not line.startswith("- "):
				return BlockType.PARAGRAPH
		return BlockType.ULIST
	if block.startswith("1. "):
		i = 1
		for line in lines:
			if not line.startswith(f"{i}. "):
				return BlockType.PARAGRAPH
			i += 1
		return BlockType.OLIST
	return BlockType.PARAGRAPH




def text_to_children(text):
	listOfHtmlNodes = []
	nodes = text_to_textnodes(text)
	for n in nodes:
		listOfHtmlNodes.append(text_node_to_html_node(n))
	return listOfHtmlNodes

def markdown_to_html_node(markdown):
	blocks = markdown_to_blocks(markdown)
	childNodes = []
	for block in blocks:
		typeOfBlock = block_to_block_type(block)
		if typeOfBlock == BlockType.QUOTE:
			splitOnNewLines = block.split("\n")
			for i in range(len(splitOnNewLines)):
				splitOnNewLines[i] = splitOnNewLines[i].lstrip(">").strip()
			joinedOnSpaces = " ".join(splitOnNewLines)
			childNodes.append(ParentNode("blockquote", text_to_children(joinedOnSpaces)))
			

		elif typeOfBlock == BlockType.ULIST:
			splitOnNewLines = block.split("\n")
			for i in range(len(splitOnNewLines)):
				splitOnNewLines[i] = splitOnNewLines[i].lstrip("-").strip()
			li_nodes = []
			for line in splitOnNewLines:
				li_nodes.append(ParentNode("li", text_to_children(line)))
			childNodes.append(ParentNode("ul", li_nodes))
			

		elif typeOfBlock == BlockType.OLIST:
			splitOnNewLines = block.split("\n")
			for i in range(len(splitOnNewLines)):
				splitOnNewLines[i] = splitOnNewLines[i].lstrip("1234567890.").strip()
			li_nodes = []
			for line in splitOnNewLines:
				li_nodes.append(ParentNode("li", text_to_children(line)))
			childNodes.append(ParentNode("ol", li_nodes))
			

		elif typeOfBlock == BlockType.CODE:
			splitOnNewLines = block[4:-3]
			htmlNode = text_node_to_html_node(TextNode(splitOnNewLines, TextType.TEXT))
			childNodes.append(ParentNode("pre", [ParentNode("code", [htmlNode])]))
			

		elif typeOfBlock == BlockType.HEADING:
			hashtagCount = block[0:6].count("#")
			childNodes.append(ParentNode(f"h{hashtagCount}", text_to_children(block[hashtagCount+1:])))
			

		elif typeOfBlock == BlockType.PARAGRAPH:
			splitOnNewLines = block.split("\n")
			joinOnSpaces = " ".join(splitOnNewLines)
			childNodes.append(ParentNode("p", text_to_children(joinOnSpaces)))
			
	return ParentNode("div", childNodes)