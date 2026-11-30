const digits = /[0-9](_?[0-9])*/;

module.exports = grammar({
  name: 'rosidl',

  extras: $ => [/[ \t\r]/],

  rules: {
    source_file: $ => seq(
      repeat(seq(optional($._statement), optional($.comment), '\n')),
      optional(choice(seq($._statement, optional($.comment)), $.comment)),
    ),

    _statement: $ => choice($.field, $.constant, $.separator),
    separator: _ => '---',
    comment: _ => token(seq('#', /[^\r\n]*/)),

    field: $ => choice(
      seq(field('type', $.type), field('name', $.identifier)),
      seq(
        field('type', alias($.scalar_primitive_type, $.type)),
        field('name', $.identifier),
        optional(field('default', $._scalar)),
      ),
      seq(
        field('type', alias($.array_primitive_type, $.type)),
        field('name', $.identifier),
        optional(field('default', $.array)),
      ),
      seq(
        field('type', alias($.scalar_string_type, $.type)),
        field('name', $.identifier),
        optional(field('default', $._string_value)),
      ),
      seq(
        field('type', alias($.array_string_type, $.type)),
        field('name', $.identifier),
        optional(field('default', alias($.string_array, $.array))),
      ),
    ),
    constant: $ => choice(
      seq(
        field('type', alias($.scalar_primitive_type, $.type)),
        field('name', $.identifier),
        '=', field('value', $._scalar),
      ),
      seq(
        field('type', alias($.scalar_string_type, $.type)),
        field('name', $.identifier),
        '=', optional(field('value', $._string_value)),
      ),
    ),

    // Keep the public `type` node consistent across the field variants.
    type: $ => seq($.message_type, optional($.array_bound)),
    scalar_primitive_type: $ => $.primitive_type,
    array_primitive_type: $ => seq($.primitive_type, $.array_bound),
    scalar_string_type: $ => $.string_type,
    array_string_type: $ => seq($.string_type, $.array_bound),
    primitive_type: _ => choice('bool', 'byte', 'char', 'float32', 'float64',
      'int8', 'uint8', 'int16', 'uint16', 'int32', 'uint32', 'int64', 'uint64',
      'time', 'duration'),
    string_type: $ => seq(choice('string', 'wstring'), optional(seq('<=', $.size))),
    message_type: $ => seq(optional(seq($.package_name, '/')), $.type_name),
    package_name: _ => /[a-z][a-z0-9_]*/,
    type_name: _ => /[A-Z][A-Za-z0-9]*/,
    array_bound: $ => seq('[', optional(seq(optional('<='), $.size)), ']'),
    size: _ => /[0-9]+/,
    identifier: _ => /[A-Za-z][A-Za-z0-9_]*/,

    _scalar: $ => choice($.boolean, $.number),
    boolean: _ => /[tT][rR][uU][eE]|[fF][aA][lL][sS][eE]/,
    number: _ => token(seq(optional(/[+-]/), choice(
      /0[xX]_?[0-9a-fA-F](_?[0-9a-fA-F])*/,
      /0[bB]_?[01](_?[01])*/, /0[oO]_?[0-7](_?[0-7])*/,
      seq(choice(seq(digits, optional(seq('.', optional(digits)))), seq('.', digits)),
        optional(seq(/[eE]/, optional(/[+-]/), digits))),
      /[iI][nN][fF]([iI][nN][iI][tT][yY])?/, /[nN][aA][nN]/,
    ))),
    string: _ => token(choice(/"([^"\\\r\n]|\\[^\r\n])*"/, /'([^'\\\r\n]|\\[^\r\n])*'/)),
    unquoted_string: _ => token(/[^\s#='"\r\n]([^#\r\n]*[^\s#])?/),
    _string_value: $ => choice($.string, $.unquoted_string),
    array: $ => seq('[', optional(seq($._scalar,
      repeat(seq(',', $._scalar)), optional(','))), ']'),
    string_array: $ => seq('[', optional(seq($._string_element,
      repeat(seq(',', $._string_element)), optional(','))), ']'),
    _string_element: $ => choice($.string, alias($.unquoted_element, $.unquoted_string)),
    unquoted_element: _ => token(/[^\s#\[\],='"\r\n]([^#\[\],\r\n]*[^\s#\[\],])?/),
  },
});
