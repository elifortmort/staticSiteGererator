from textnode import markdown_to_html_node
import os
import sys

def extract_title(markdown: str):
    lineSplit = markdown.split("\n")
    for l in lineSplit:
        if l.strip().startswith("# "):
            return l.strip()[2:].strip()
    raise Exception("no h1 header found")

def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path, "r") as file:
        md = file.read()

    with open(template_path, "r") as file:
        tmp = file.read()

    htmlNode = markdown_to_html_node(md)
    htmlString = htmlNode.to_html()
    title = extract_title(md)

    final = tmp.replace("{{ Title }}", title).replace("{{ Content }}", htmlString).replace('href="/', f'href="{basepath}').replace('src="/', f'src="{basepath}')

    dir_path = os.path.dirname(dest_path)
    if not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)
    
    with open(dest_path, "w") as file:
        file.write(final)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    for item in os.listdir(dir_path_content):
        srcItem = os.path.join(dir_path_content, item)
        destItem = os.path.join(dest_dir_path, item)
        if os.path.isfile(srcItem):
            if os.path.splitext(item)[1] == ".md":
                altSuffix = os.path.splitext(item)[0] + ".html"
                altDest = os.path.join(dest_dir_path, altSuffix)
                generate_page(srcItem, template_path, altDest, basepath)
        else:
            generate_pages_recursive(srcItem, template_path, destItem, basepath)