; Inner captures select the declared name; outer captures select the declaration.
(field name: (identifier) @field.inner) @field.outer
(constant name: (identifier) @constant.inner) @constant.outer

(array) @array.outer
(array (_) @array_element.inner)
(comment) @comment.outer
