import re


def convert_infix_to_postfix(expression):
    tokens = re.findall(r'\s+|\d+(?:\.\d*)?|\.\d+|[A-Za-z_][A-Za-z_0-9]*|[()+\-*/^]|.', expression)
    tokens = [token for token in tokens if not token.isspace()]
    if not tokens:
        raise ValueError("Enter an expression to convert.")
    allowed = re.compile(r'^(?:\d+(?:\.\d*)?|\.\d+|[A-Za-z_][A-Za-z_0-9]*|[()+\-*/^])$')
    for token in tokens:
        if not allowed.fullmatch(token):
            raise ValueError(f"Unsupported character “{token}”. Use numbers, variable names, operators, and parentheses.")

    position = 0

    def parse_primary():
        nonlocal position
        if position >= len(tokens):
            raise ValueError("Expected a number, variable, or parenthesized expression.")
        token = tokens[position]
        if token == '(':
            position += 1
            result = parse_expression()
            if position >= len(tokens) or tokens[position] != ')':
                raise ValueError("Parentheses do not match.")
            position += 1
            return result
        if re.fullmatch(r'(?:\d+(?:\.\d*)?|\.\d+|[A-Za-z_][A-Za-z_0-9]*)', token):
            position += 1
            return [token]
        if token == ')':
            raise ValueError("A closing parenthesis needs an expression before it.")
        raise ValueError(f"Operator “{token}” needs an operand.")

    def parse_power():
        nonlocal position
        result = parse_primary()
        if position < len(tokens) and tokens[position] == '^':
            position += 1
            result += parse_unary()
            result.append('^')
        return result

    def parse_unary():
        nonlocal position
        if position < len(tokens) and tokens[position] in ('+', '-'):
            operator = tokens[position]
            position += 1
            result = parse_unary()
            result.append('POS' if operator == '+' else 'NEG')
            return result
        return parse_power()

    def parse_term():
        nonlocal position
        result = parse_unary()
        while position < len(tokens) and tokens[position] in ('*', '/'):
            operator = tokens[position]
            position += 1
            result += parse_unary()
            result.append(operator)
        return result

    def parse_expression():
        nonlocal position
        result = parse_term()
        while position < len(tokens) and tokens[position] in ('+', '-'):
            operator = tokens[position]
            position += 1
            result += parse_term()
            result.append(operator)
        return result

    result = parse_expression()
    if position < len(tokens):
        token = tokens[position]
        if token == ')':
            raise ValueError("Parentheses do not match.")
        if re.fullmatch(r'(?:\d+(?:\.\d*)?|\.\d+|[A-Za-z_][A-Za-z_0-9]*)', token):
            raise ValueError(f"Missing operator before “{token}”.")
        raise ValueError(f"Unexpected operator “{token}”.")
    return result
