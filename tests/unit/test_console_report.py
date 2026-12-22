from types import SimpleNamespace
from unittest.mock import patch

from simpleval.commands.reporting.eval.console_report import _print_to_console
from simpleval.evaluation.schemas.eval_result_schema import EvalTestResult
from simpleval.testcases.schemas.llm_task_result import LlmTaskResult


@patch('simpleval.commands.reporting.eval.console_report.print_table')
def test_print_to_console_row_matches_headers_and_separates_predictions(mock_print_table):
    eval_result = EvalTestResult(
        metric='accuracy',
        result='pass',
        explanation='Looks good',
        normalized_score=1.0,
        llm_run_result=LlmTaskResult(
            name='task1',
            prompt='hello',
            prediction='actual',
            expected_prediction='expected',
        ),
    )
    metric_means = {'accuracy': SimpleNamespace(mean=1.0, std_dev=0.0)}

    _print_to_console(
        name='eval1',
        testcase='tc1',
        eval_results=[eval_result],
        metric_means=metric_means,
        aggregate_mean=1.0,
        llm_task_errors_count=0,
        eval_errors_count=0,
        yellow_threshold=0.7,
        red_threshold=0.4,
    )

    mock_print_table.assert_called_once()
    kwargs = mock_print_table.call_args.kwargs
    headers = kwargs['headers']
    table = kwargs['table']

    assert len(table) == 1
    row = table[0]
    assert len(row) == len(headers)
    assert 'actual' in row[headers.index('LLM Response')]
    assert 'expected' not in row[headers.index('LLM Response')]
    assert 'expected' in row[headers.index('Expected LLM Response')]
