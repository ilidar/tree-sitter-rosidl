import unittest
import tree_sitter_rosidl

from tree_sitter import Language, Parser, Query, QueryCursor


class RosidlTest(unittest.TestCase):
    def setUp(self):
        self.language = Language(tree_sitter_rosidl.language())
        self.parser = Parser(self.language)

    def parse(self, source):
        root = self.parser.parse(source).root_node
        self.assertFalse(root.has_error, str(root))
        return root

    def test_language(self):
        self.assertEqual(self.language.name, "rosidl")

    def test_line_endings(self):
        for newline in (b"\n", b"\r\n"):
            with self.subTest(newline=newline):
                root = self.parse(newline.join([
                    b"# a comment", b"string name robot", b"---", b"bool success",
                ]))
                self.assertEqual(
                    [node.type for node in root.named_children],
                    ["comment", "field", "separator", "field"],
                )
                self.assertEqual(
                    root.named_children[1].child_by_field_name("default").text,
                    b"robot",
                )

    def test_named_fields(self):
        root = self.parse(
            b"std_msgs/Header header\nfloat64[3] xyz [1, 2, 3]\n"
            b"uint8 OK=0\nstring EMPTY=\n"
        )
        header, xyz, constant, empty = root.named_children
        self.assertEqual(header.child_by_field_name("type").type, "type")
        self.assertEqual(header.child_by_field_name("type").text, b"std_msgs/Header")
        self.assertEqual(header.child_by_field_name("name").text, b"header")
        self.assertIsNone(header.child_by_field_name("default"))
        self.assertEqual(xyz.child_by_field_name("default").type, "array")
        self.assertEqual(constant.child_by_field_name("name").text, b"OK")
        self.assertEqual(constant.child_by_field_name("value").text, b"0")
        self.assertIsNone(empty.child_by_field_name("value"))

    def test_string_whitespace(self):
        root = self.parse(
            b"string label hello world \t # comment\r\n"
            b"string VALUE = text  \r\n"
            b"string[] labels [ a b  , ' x ', z\t ]\n"
            b"string last tail  "
        )
        label, comment, constant, labels, last = root.named_children
        self.assertEqual(label.child_by_field_name("default").text, b"hello world")
        self.assertEqual(comment.text, b"# comment")
        self.assertEqual(constant.child_by_field_name("value").text, b"text")
        self.assertEqual(
            [node.text for node in labels.child_by_field_name("default").named_children],
            [b"a b", b"' x '", b"z"],
        )
        self.assertEqual(last.child_by_field_name("default").text, b"tail")

    def test_error_recovery(self):
        root = self.parser.parse(b"int32[] invalid 1\nstring valid hello\n").root_node
        self.assertTrue(root.has_error)
        field = root.named_children[-1]
        self.assertEqual(field.type, "field")
        self.assertFalse(field.has_error)
        self.assertEqual(field.child_by_field_name("name").text, b"valid")

    def test_highlights(self):
        root = self.parse(
            b"# pose\nstd_msgs/Header header\nfloat64[3] xyz [1, 2, 3]\n"
            b"string<=32 label robot \nuint8 OK=0\n---\nbool success true\n"
        )
        query = Query(self.language, tree_sitter_rosidl.HIGHLIGHTS_QUERY)
        captures = QueryCursor(query).captures(root)
        texts = {name: {node.text for node in nodes} for name, nodes in captures.items()}
        self.assertEqual(texts, {
            "comment": {b"# pose"},
            "module": {b"std_msgs"},
            "type": {b"Header"},
            "type.builtin": {b"float64", b"string", b"uint8", b"bool"},
            "variable.member": {b"header", b"xyz", b"label", b"success"},
            "constant": {b"OK"},
            "number": {b"0", b"1", b"2", b"3", b"32"},
            "string": {b"robot"},
            "boolean": {b"true"},
            "operator": {b"=", b"<="},
            "punctuation.bracket": {b"[", b"]"},
            "punctuation.delimiter": {b"/", b","},
            "punctuation.special": {b"---"},
        })

    def test_tags(self):
        root = self.parse(b"std_msgs/Header header\nuint8 OK=0\nint32 count\n")
        query = Query(self.language, tree_sitter_rosidl.TAGS_QUERY)
        matches = QueryCursor(query).matches(root)
        self.assertEqual(len(matches), 4)
        self.assertCountEqual(
            [
                {key: [node.text for node in nodes] for key, nodes in captures.items()}
                for _, captures in matches
            ],
            [
                {"definition.field": [b"std_msgs/Header header"], "name": [b"header"]},
                {"reference.type": [b"std_msgs/Header"], "name": [b"Header"]},
                {"definition.constant": [b"uint8 OK=0"], "name": [b"OK"]},
                {"definition.field": [b"int32 count"], "name": [b"count"]},
            ],
        )

    def test_textobjects(self):
        root = self.parse(b"# data\nint32[] values [1, 2]\nuint8 OK=0\n---\n")
        query = Query(self.language, tree_sitter_rosidl.TEXTOBJECTS_QUERY)
        captures = QueryCursor(query).captures(root)
        self.assertEqual(
            {key: {node.text for node in nodes} for key, nodes in captures.items()},
            {
                "field.inner": {b"values"},
                "field.outer": {b"int32[] values [1, 2]"},
                "constant.inner": {b"OK"},
                "constant.outer": {b"uint8 OK=0"},
                "array.outer": {b"[1, 2]"},
                "array_element.inner": {b"1", b"2"},
                "comment.outer": {b"# data"},
            },
        )

    def test_incremental_parsing(self):
        tree = self.parser.parse(b"int32 count 1")
        tree.edit(12, 13, 14, (0, 12), (0, 13), (0, 14))
        source = b"int32 count 42"
        root = self.parser.parse(source, tree).root_node
        self.assertFalse(root.has_error)
        self.assertEqual(str(root), str(self.parse(source)))
        self.assertEqual(root.named_children[0].child_by_field_name("default").text, b"42")
