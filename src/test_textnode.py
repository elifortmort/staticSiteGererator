import unittest
from textnode import TextNode, TextType, BlockType, text_node_to_html_node, split_nodes_delimiter, extract_markdown_images, extract_markdown_links, split_nodes_image, split_nodes_link, text_to_textnodes, markdown_to_blocks, block_to_block_type, markdown_to_html_node

class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        node3 = TextNode("Freaky Node", TextType.TEXT, "https.link.com")
        self.assertEqual(node, node2)
        self.assertNotEqual(node, node3)
        self.assertNotEqual(node2, node3)
    
    def test_text(self):
        node = TextNode("This is a text node", TextType.TEXT)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, None)
        self.assertEqual(html_node.value, "This is a text node")

    def test_bold(self):
        node = TextNode("bold ah text", TextType.BOLD)
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "b")
        self.assertEqual(html_node.value, "bold ah text")

    def test_link(self):
        node = TextNode("clicking ah link", TextType.LINK, "https://www.google.com")
        html_node = text_node_to_html_node(node)
        self.assertEqual(html_node.tag, "a")
        self.assertEqual(html_node.value, "clicking ah link")
        self.assertEqual(html_node.props, {"href": "https://www.google.com"})

    def test_delimiter_italic(self):
        node = TextNode("the _text_ in this _text_ is italic", TextType.TEXT)
        split_node = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertEqual(split_node[0].text, "the ")
        self.assertEqual(split_node[1].text_type, TextType.ITALIC)
        self.assertEqual(split_node[2], TextNode(" in this ", TextType.TEXT)) 
        self.assertEqual(len(split_node), 5) 

    def test_delimiter_bold(self):
        node = TextNode("**text** in this **text** is bold, **and** bold text needs **more**", TextType.TEXT)
        split_node = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(split_node[0].text_type, TextType.BOLD)
        self.assertEqual(split_node[1], TextNode(" in this ", TextType.TEXT)) 
        self.assertEqual(len(split_node), 7)

    def test_extraction_images(self):
        text = "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        extraction = extract_markdown_images(text)
        self.assertEqual(extraction, [("rick roll", "https://i.imgur.com/aKaOqIh.gif"), ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg")])

    def test_extraction_links(self):
        text = "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
        extraction = extract_markdown_links(text)
        self.assertEqual(extraction, [("to boot dev", "https://www.boot.dev"), ("to youtube", "https://www.youtube.com/@bootdotdev")])

    def test_image_split(self):
        node_list = [TextNode("yo mama silly with it here a picture: ![rick roll](https://i.imgur.com/aKaOqIh.gif)", TextType.TEXT), TextNode("yo dada silly with it here a picture: ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)", TextType.TEXT)]
        nodes_split = split_nodes_image(node_list)
        self.assertEqual(nodes_split[0],TextNode("yo mama silly with it here a picture: ", TextType.TEXT, None))
        self.assertEqual(nodes_split[1],TextNode("rick roll", TextType.IMAGE, "https://i.imgur.com/aKaOqIh.gif"))
    
    def test_link_split(self):
        node_list = [TextNode("click [this!](https://i.imgur.com/aKaOqIh.gif) for silly mama", TextType.TEXT), TextNode("[obi want to touch you](https://i.imgur.com/fJRm4Vk.jpeg)", TextType.TEXT)]
        nodes_split = split_nodes_link(node_list)
        self.assertEqual(nodes_split[0], TextNode("click ", TextType.TEXT, None))
        self.assertEqual(nodes_split[1], TextNode("this!", TextType.LINK, "https://i.imgur.com/aKaOqIh.gif"))

    def test_text_to_nodes(self):
        texto = "this is **a** _test_ `on` ![if](https://www.image.com) this is good **and** [it works](https://www.link.com)"
        nodes = text_to_textnodes(texto)
        self.assertEqual(nodes[0], TextNode("this is ", TextType.TEXT))
        self.assertEqual(nodes[11], TextNode("it works", TextType.LINK, "https://www.link.com"))

    def test_markdown_to_block(self):
        markdown = " this is a **block of markdown** with some _different_ fonts \n\n this another `block` of markdown \n\n \n\n"

        listOfBlocks = markdown_to_blocks(markdown)
        self.assertEqual(listOfBlocks, ["this is a **block of markdown** with some _different_ fonts", "this another `block` of markdown"])
    
    def test_block_to_type(self):
        paragraph = "Just a paragraph bro. Nothing crazy. \nJust a lil taste of disdain."
        heading = "# Tis Be A Real Be-Heading"
        code = "```\nSome code i guess\nsome more code i guess\n```"
        quote = ">To Quote Or Not To Quote\n>Brothuh, that be the quest!"
        unordered = "- Item One\n- Item Two\n- Item Three"
        ordered = "1. Item One\n2. Item Two\n3. Item Three"
        self.assertEqual(block_to_block_type(paragraph), BlockType.PARAGRAPH)
        self.assertEqual(block_to_block_type(heading), BlockType.HEADING)
        self.assertEqual(block_to_block_type(code), BlockType.CODE)
        self.assertEqual(block_to_block_type(quote), BlockType.QUOTE)
        self.assertEqual(block_to_block_type(unordered), BlockType.ULIST)
        self.assertEqual(block_to_block_type(ordered), BlockType.OLIST)

    def test_markdown_to_html(self):
        md = """
This is **bolded** paragraph
text in a p
tag here

This is another paragraph with _italic_ text and `code` here

"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(html, "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>")

        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )

if __name__ == "__main__":
    unittest.main()