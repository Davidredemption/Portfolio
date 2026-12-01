from flask import Blueprint, render_template, request

calculators = Blueprint('calculators', __name__)


@calculators.route('/works/string-converter', methods=['GET', 'POST'])
def string_converter():
    result = None
    if request.method == 'POST':
        input_string = request.form.get('inputString', '')
        result = input_string.upper()
    return render_template('touppercase.html', result=result)


@calculators.route('/works/area/circle', methods=['GET', 'POST'])
def acircle():
    result = None
    error = None
    if request.method == 'POST':
        try:
            radius = float(request.form.get('radius', '0'))
            if radius < 0:
                error = "Radius must be positive"
            else:
                result = round(radius * radius * 3.14159, 2)
        except ValueError:
            error = "Please enter a valid number"
    return render_template('circle.html', result=result, error=error)


@calculators.route('/works/area/triangle', methods=['GET', 'POST'])
def atriangle():
    result = None
    error = None
    if request.method == 'POST':
        try:
            base = float(request.form.get('base', '0'))
            height = float(request.form.get('height', '0'))
            if base < 0 or height < 0:
                error = "Base and height must be positive"
            else:
                result = round((base * height) / 2, 2)
        except ValueError:
            error = "Please enter valid numbers"
    return render_template('triangle.html', result=result, error=error)
