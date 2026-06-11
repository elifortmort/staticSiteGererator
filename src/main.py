import os
import shutil
from gencontent import generate_pages_recursive

def copyFilesRecursive(src: str, destination: str):
	if not os.path.exists(destination):
		os.mkdir(destination)
	
	for item in os.listdir(src):
		srcItem = os.path.join(src, item)
		destItem = os.path.join(destination, item)
		if os.path.isfile(srcItem):
			shutil.copy(srcItem, destItem)
		else:
			copyFilesRecursive(srcItem, destItem)

def main():
	if os.path.exists("public"):
		shutil.rmtree("public")
	copyFilesRecursive("static", "public")
	generate_pages_recursive("content", "template.html", "public")

main()
