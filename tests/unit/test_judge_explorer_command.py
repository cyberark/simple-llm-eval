from unittest.mock import MagicMock, patch

import pytest

from simpleval.commands.init_command.user_functions import RECOMMENDED_INDICATION
from simpleval.commands.judge_explorer_command import judge_explorer_command


@patch('builtins.print')
@patch('simpleval.commands.judge_explorer_command.logging.getLogger')
@patch('simpleval.commands.judge_explorer_command.prompt')
@patch('simpleval.commands.judge_explorer_command.JudgeProvider')
def test_judge_explorer_command_with_judges(mock_judge_provider, mock_prompt, mock_get_logger, mock_print):
    # Setup mocks
    mock_logger = MagicMock()
    mock_get_logger.return_value = mock_logger
    mock_judge = MagicMock()
    mock_judge.name = 'TestJudge'
    mock_judge.model_id = 'test-model'
    mock_judge.list_metrics.return_value = ['accuracy', 'f1']
    mock_judge.preliminary_checks_explanation.return_value = 'No auth required.'
    mock_judge.supported_model_ids = ['test-model', 'other-model']

    mock_judge_provider.list_judges.return_value = ['TestJudge']
    mock_judge_provider.get_judge.return_value = mock_judge
    mock_prompt.return_value = {'selected_judge': 'TestJudge'}

    judge_explorer_command()

    # Check logger calls for expected output
    assert mock_logger.info.call_count > 0
    assert any('TestJudge' in str(call) for call in mock_logger.info.call_args_list)
    assert any('test-model' in str(call) for call in mock_logger.info.call_args_list)
    assert any('No auth required.' in str(call) for call in mock_logger.info.call_args_list)

    assert any('- accuracy' in str(call) for call in mock_print.call_args_list)


@patch('simpleval.commands.judge_explorer_command.logging.getLogger')
@patch('simpleval.commands.judge_explorer_command.JudgeProvider')
def test_judge_explorer_command_no_judges(mock_judge_provider, mock_get_logger):
    mock_logger = MagicMock()
    mock_get_logger.return_value = mock_logger
    mock_judge_provider.list_judges.return_value = []

    judge_explorer_command()

    # Should log a warning about no judges
    assert mock_logger.warning.call_count > 0
    assert any('No judges found' in str(call) for call in mock_logger.warning.call_args_list)


def _make_mock_judge(model_id, supported_model_ids):
    mock_judge = MagicMock()
    mock_judge.name = 'TestJudge'
    mock_judge.model_id = model_id
    mock_judge.list_metrics.return_value = ['accuracy', 'f1']
    mock_judge.preliminary_checks_explanation.return_value = 'No auth required.'
    mock_judge.supported_model_ids = supported_model_ids
    return mock_judge


@patch('simpleval.commands.judge_explorer_command.print_list')
@patch('simpleval.commands.judge_explorer_command.logging.getLogger')
@patch('simpleval.commands.judge_explorer_command.prompt')
@patch('simpleval.commands.judge_explorer_command.JudgeProvider')
def test_judge_explorer_command_marks_recommended_model_first(mock_judge_provider, mock_prompt, mock_get_logger, mock_print_list):
    supported_models = ['other-model', 'test-model']
    mock_judge = _make_mock_judge(model_id='test-model', supported_model_ids=supported_models)
    mock_judge_provider.list_judges.return_value = ['TestJudge']
    mock_judge_provider.get_judge.return_value = mock_judge
    mock_prompt.return_value = {'selected_judge': 'TestJudge'}

    judge_explorer_command()

    mock_print_list.assert_any_call(
        title='Supported model ids',
        items=[f'test-model {RECOMMENDED_INDICATION}', 'other-model'],
    )
    assert supported_models == ['other-model', 'test-model']


@patch('simpleval.commands.judge_explorer_command.print_list')
@patch('simpleval.commands.judge_explorer_command.logging.getLogger')
@patch('simpleval.commands.judge_explorer_command.prompt')
@patch('simpleval.commands.judge_explorer_command.JudgeProvider')
def test_judge_explorer_command_recommended_model_not_in_supported_list(mock_judge_provider, mock_prompt, mock_get_logger, mock_print_list):
    mock_judge = _make_mock_judge(model_id='default-model', supported_model_ids=['other-model'])
    mock_judge_provider.list_judges.return_value = ['TestJudge']
    mock_judge_provider.get_judge.return_value = mock_judge
    mock_prompt.return_value = {'selected_judge': 'TestJudge'}

    judge_explorer_command()

    mock_print_list.assert_any_call(
        title='Supported model ids',
        items=[f'default-model {RECOMMENDED_INDICATION}', 'other-model'],
    )


@patch('simpleval.commands.judge_explorer_command.print_list')
@patch('simpleval.commands.judge_explorer_command.logging.getLogger')
@patch('simpleval.commands.judge_explorer_command.prompt')
@patch('simpleval.commands.judge_explorer_command.JudgeProvider')
def test_judge_explorer_command_deduplicates_recommended_model(mock_judge_provider, mock_prompt, mock_get_logger, mock_print_list):
    mock_judge = _make_mock_judge(
        model_id='test-model',
        supported_model_ids=['other-model', 'test-model', 'test-model-turbo', 'test-model'],
    )
    mock_judge_provider.list_judges.return_value = ['TestJudge']
    mock_judge_provider.get_judge.return_value = mock_judge
    mock_prompt.return_value = {'selected_judge': 'TestJudge'}

    judge_explorer_command()

    mock_print_list.assert_any_call(
        title='Supported model ids',
        items=[f'test-model {RECOMMENDED_INDICATION}', 'other-model', 'test-model-turbo'],
    )


@pytest.mark.parametrize('model_id', [None, ''])
@patch('simpleval.commands.judge_explorer_command.print_list')
@patch('simpleval.commands.judge_explorer_command.logging.getLogger')
@patch('simpleval.commands.judge_explorer_command.prompt')
@patch('simpleval.commands.judge_explorer_command.JudgeProvider')
def test_judge_explorer_command_with_no_model_id(mock_judge_provider, mock_prompt, mock_get_logger, mock_print_list, model_id):
    mock_judge = _make_mock_judge(model_id=model_id, supported_model_ids=['other-model', 'second-model'])
    mock_judge_provider.list_judges.return_value = ['TestJudge']
    mock_judge_provider.get_judge.return_value = mock_judge
    mock_prompt.return_value = {'selected_judge': 'TestJudge'}

    judge_explorer_command()

    mock_print_list.assert_any_call(
        title='Supported model ids',
        items=['other-model', 'second-model'],
    )


@patch('simpleval.commands.judge_explorer_command.print_list')
@patch('simpleval.commands.judge_explorer_command.logging.getLogger')
@patch('simpleval.commands.judge_explorer_command.prompt')
@patch('simpleval.commands.judge_explorer_command.JudgeProvider')
def test_judge_explorer_command_with_single_supported_model_set(mock_judge_provider, mock_prompt, mock_get_logger, mock_print_list):
    mock_judge = _make_mock_judge(model_id='only-model', supported_model_ids={'only-model'})
    mock_judge_provider.list_judges.return_value = ['TestJudge']
    mock_judge_provider.get_judge.return_value = mock_judge
    mock_prompt.return_value = {'selected_judge': 'TestJudge'}

    judge_explorer_command()

    mock_print_list.assert_any_call(
        title='Supported model ids',
        items=[f'only-model {RECOMMENDED_INDICATION}'],
    )
