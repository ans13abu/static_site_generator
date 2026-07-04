import os
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = Path(__file__).resolve().parent

for path in (PROJECT_ROOT, SRC_DIR):
    path_str = str(path)
    if path_str not in sys.path:
        sys.path.insert(0, path_str)

try:
    from src.htmlnode import markdown_to_html_node
    from src.textnode import TextNode, TextType
except ModuleNotFoundError:
    from htmlnode import markdown_to_html_node
    from textnode import TextNode, TextType

# Right now our site always assumes that / is the root path of the site (e.g. http://localhost:8888/. Make it configurable by:
# In main.py use the sys.argv to grab the first CLI argument to the program. Save it as the basepath. If one isn't provided, default to /.
# Pass the basepath to the generate_pages_recursive and generate_page functions.
# In generate_page, after you replace the {{ Title }} and {{ Content }}, replace any instances of:
# href="/ with href="{basepath}
# src="/ with src="{basepath}

# Update your main.py to build the site into the docs directory instead of public. GitHub pages serves sites from the docs directory of your main branch by default.

def main() -> None:
    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
    node = TextNode("This is a text node", TextType.BOLD, "https://www.boot.dev")
    copy_directory(str(PROJECT_ROOT / "static"), str(PROJECT_ROOT / "docs"))
    generate_pages_recursive(
        str(PROJECT_ROOT / "content"),
        str(PROJECT_ROOT / "template.html"),
        str(PROJECT_ROOT / "docs"),
        basepath
    )
    print(node)

# Write a recursive function that copies all the contents from a source directory to a destination directory (in our case, static to public)
# It should first delete all the contents of the destination directory (public) to ensure that the copy is clean.
# It should copy all files and subdirectories, nested files, etc.
# I recommend logging the path of each file you copy, so you can see what's happening as you run and debug your code.
def copy_directory(source: str, destination: str) -> None:
    import os
    import shutil

    # Delete the destination directory if it exists
    if os.path.exists(destination):
        shutil.rmtree(destination)

    # Create the destination directory
    os.makedirs(destination)

    # Walk through the source directory
    for root, dirs, files in os.walk(source):
        # Calculate the relative path from the source to the current root
        relative_path = os.path.relpath(root, source)
        # Create the corresponding directory in the destination
        dest_dir = os.path.join(destination, relative_path)
        os.makedirs(dest_dir, exist_ok=True)

        # Copy each file in the current directory
        for file in files:
            src_file = os.path.join(root, file)
            dest_file = os.path.join(dest_dir, file)
            shutil.copy2(src_file, dest_file)
            print(f"Copied {src_file} to {dest_file}")

# Create an extract_title(markdown) function.
# It should pull the h1 header from the markdown file (the line that starts with a single #) and return it.
# If there is no h1 header, raise an exception.
# extract_title("# Hello") should return "Hello" (strip the # and any leading or trailing whitespace)

def extract_title(markdown: str) -> str:
    lines = markdown.splitlines()
    for line in lines:
        if line.startswith("# "):
            return line[2:].strip()
    raise ValueError("No h1 header found")

# Create a generate_page(from_path, template_path, dest_path) function. It should:
# Print a message like "Generating page from from_path to dest_path using template_path".
# Read the markdown file at from_path and store the contents in a variable.
# Read the template file at template_path and store the contents in a variable.
# Use your markdown_to_html_node function and .to_html() method to convert the markdown file to an HTML string.
# Use the extract_title function to grab the title of the page.
# Replace the {{ Title }} and {{ Content }} placeholders in the template with the HTML and title you generated.
# Write the new full HTML page to a file at dest_path. Be sure to create any necessary directories if they don't exist.

def generate_page(from_path: str, template_path: str, dest_path: str, basepath: str) -> None:
    import os

    print(f"Generating page from {from_path} to {dest_path} using {template_path}")

    # Read the markdown file
    with open(from_path, "r", encoding="utf-8") as f:
        markdown_content = f.read()

    # Read the template file
    with open(template_path, "r", encoding="utf-8") as f:
        template_content = f.read()

    # Convert markdown to HTML
    html_node = markdown_to_html_node(markdown_content)
    html_content = html_node.to_html()

    # Extract title
    title = extract_title(markdown_content)

    # Replace placeholders in the template
    full_html = template_content.replace("{{ Title }}", title).replace("{{ Content }}", html_content)

    # Normalize basepath to always end with a slash
    if not basepath.endswith("/"):
        basepath = basepath + "/"

    # Replace site-root-relative links (href="/...) and sources (src="/...) with the configured basepath
    full_html = full_html.replace('href="/', f'href="{basepath}').replace('src="/', f'src="{basepath}')

    # Ensure the destination directory exists
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)

    # Write the new HTML page to the destination path
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(full_html)

# Create a generate_pages_recursive(dir_path_content, template_path, dest_dir_path) function. It should:
# Crawl every entry in the content directory
# For each markdown file found, generate a new .html file using the same template.html. The generated pages should be written to the public directory in the same directory structure.

def generate_pages_recursive(dir_path_content: str, template_path: str, dest_dir_path: str, basepath: str) -> None:
    for root, dirs, files in os.walk(dir_path_content):
        for filename in files:
            if filename.endswith(".md"):
                from_path = os.path.join(root, filename)
                # Create the corresponding HTML file path
                relative_path = os.path.relpath(from_path, dir_path_content)
                dest_path = os.path.join(dest_dir_path, os.path.splitext(relative_path)[0] + ".html")
                generate_page(from_path, template_path, dest_path, basepath)

if __name__ == "__main__":
    main()
