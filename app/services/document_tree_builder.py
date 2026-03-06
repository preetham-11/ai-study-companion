import re

class DocumentNode:
    """
    Represents a node in the hierarchical document tree used for vectorless retrieval.
    Each node may contain children representing nested sections of the document.
    """

    def __init__(self, title, node_type, content=""):
        self.title = title
        self.node_type = node_type
        self.content = content
        self.children = []

    def add_child(self, node):
        # Attach a child node to the current node in the document hierarchy.
        self.children.append(node)

class DocumentTreeBuilder:
    """
    Builds a hierarchical document tree from textbook content by detecting structural
    elements such as chapters, sections, examples, and exercises.
    """
    def __init__(self):
        pass

    def build_tree(self, text: str):
        # Parse textbook text and construct a tree structure representing its logical layout.

        root = DocumentNode("NCERT_BOOK", "book")

        # Split text into chapter blocks using regex pattern
        chapters = re.split(r"(Chapter\s+\d+.*)", text)
        for i in range(1, len(chapters), 2):
            chapter_title = chapters[i].strip()
            chapter_text = chapters[i + 1]

            chapter_node = DocumentNode(
                title=chapter_title,
                node_type="chapter",
                content=chapter_text[:2000]
            )

            root.add_child(chapter_node)

            # Detect numbered sections inside chapter
            sections = re.split(r"\n\d+\.\d+\s", chapter_text)

            for idx, section in enumerate(sections[1:], start=1):
                section_node = DocumentNode(
                    title=f"{chapter_title} Section {idx}",
                    node_type="section",
                    content=section[:1200]
                )
                chapter_node.add_child(section_node)

                # Detect examples
                examples = re.findall(
                    r"(Example\s+\d+\.\d+.*?)(?=Example\s+\d+\.\d+|$)",
                    section,
                    flags=re.S
                )

                for example in examples:
                    example_node = DocumentNode(
                        title="Example",
                        node_type="example",
                        content=example[:800]
                    )
                    section_node.add_child(example_node)

                # Detect exercises
                exercises = re.findall(
                    r"(Exercise\s+\d+\.\d+.*?)(?=Exercise\s+\d+\.\d+|$)",
                    section,
                    flags=re.S
                )

                for exercise in exercises:
                    exercise_node = DocumentNode(
                        title="Exercise",
                        node_type="exercise",
                        content=exercise[:800]
                    )
                    section_node.add_child(exercise_node)

        return root