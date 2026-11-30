(comment) @comment
(primitive_type) @type.builtin
(string_type ["string" "wstring"] @type.builtin)
(package_name) @module
(type_name) @type
(field name: (identifier) @variable.member)
(constant name: (identifier) @constant)
(size) @number
(number) @number
(boolean) @boolean
[(string) (unquoted_string)] @string
["=" "<="] @operator
["[" "]"] @punctuation.bracket
["/" ","] @punctuation.delimiter
(separator) @punctuation.special
