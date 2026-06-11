import os
import shutil
from gencontent import generate_pages_recursive
import sys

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
	basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
	if os.path.exists("public"):
		shutil.rmtree("public")
	copyFilesRecursive("static", "public")
	generate_pages_recursive("content", "template.html", "docs", basepath)

main()
