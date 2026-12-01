import json

from flask import Blueprint, render_template, request

from routes.sorting_logic import (
    ALGORITHMS,
    compare_sort_times,
    generate_random_numbers,
    sort_with_steps,
)

sorting = Blueprint('sorting', __name__)


@sorting.route('/works/sorting-lab', methods=['GET', 'POST'])
def sorting_lab():
    algorithm = 'bubble'
    sorted_values = None
    timings = []
    steps = []
    error = None
    amount = 10
    notice = None

    if request.method == 'POST':
        algorithm = request.form.get('algorithm', 'bubble')
        try:
            if algorithm not in ALGORITHMS:
                raise ValueError("Choose one of the four available sorting algorithms.")
            try:
                amount = int(request.form.get('amount', '10'))
            except ValueError as error:
                raise ValueError("Choose a quantity between 1 and 100.") from error
            values = generate_random_numbers(amount)
            sorted_values, steps = sort_with_steps(values, algorithm)
            timings = compare_sort_times(values)
            notice = f"Generated {amount} random number{'s' if amount != 1 else ''} from 1 to 100."
        except ValueError as sorting_error:
            error = str(sorting_error)

    return render_template(
        'sorting_lab.html',
        algorithms=ALGORITHMS,
        algorithm=algorithm,
        amount=amount,
        sorted_values=sorted_values,
        timings=timings,
        steps_json=json.dumps(steps),
        error=error,
        notice=notice,
    )
