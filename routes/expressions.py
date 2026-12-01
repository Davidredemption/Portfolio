from flask import Blueprint, render_template, request
from routes.expression_logic import convert_infix_to_postfix

expressions = Blueprint('expressions', __name__)


@expressions.route('/works/infix-postfix', methods=['GET', 'POST'])
def infix_postfix():
    expression = ''
    postfix = None
    error = None
    if request.method == 'POST':
        expression = request.form.get('expression', '')[:200]
        try:
            if not expression.strip():
                raise ValueError("Enter an expression to convert.")
            postfix = convert_infix_to_postfix(expression)
        except ValueError as conversion_error:
            error = str(conversion_error)
    return render_template(
        'infix_postfix.html',
        expression=expression,
        postfix=postfix,
        error=error,
    )
