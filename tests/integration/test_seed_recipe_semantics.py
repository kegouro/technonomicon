from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest
from pydantic import ValidationError

from pharos_technikon.application.planner import ApplicationPlanner
from pharos_technikon.application.transaction import ApplicationTransaction
from pharos_technikon.context.compiler import ContextCompiler
from pharos_technikon.enums import ApplyStatus, HydrationLevel, RecipeStatus


def _materialize(
    registry, tmp_path: Path, recipe_id: str, parameters: dict[str, object]
) -> ModuleType:
    target = tmp_path / (recipe_id.replace('.', '_') + '.py')
    target.write_text('from __future__ import annotations\n', encoding='utf-8')
    plan = ApplicationPlanner(registry).plan(
        recipe_id,
        target=target,
        workspace=tmp_path,
        supplied_parameters=parameters,
    )
    report = ApplicationTransaction().execute(plan)
    assert report.status is ApplyStatus.VERIFIED
    spec = importlib.util.spec_from_file_location(target.stem, target)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_normalize_axis_semantics(registry, tmp_path: Path) -> None:
    module = _materialize(
        registry, tmp_path, 'numpy.normalize_axis',
        {'function_name': 'normalize_rows', 'default_axis': 1},
    )
    values = np.array([[3.0, 4.0], [0.0, 0.0]])
    original = values.copy()
    output = module.normalize_rows(values)
    assert np.allclose(output[0], [0.6, 0.8])
    assert np.array_equal(output[1], [0.0, 0.0])
    assert np.array_equal(values, original)


def test_safe_divide_semantics(registry, tmp_path: Path) -> None:
    module = _materialize(
        registry, tmp_path, 'numpy.safe_divide',
        {'function_name': 'safe_divide', 'fill_value': -1.0},
    )
    result = module.safe_divide(np.array([4.0, 2.0]), np.array([2.0, 0.0]))
    assert np.array_equal(result, np.array([2.0, -1.0]))


def test_require_finite_semantics(registry, tmp_path: Path) -> None:
    module = _materialize(
        registry, tmp_path, 'numpy.require_finite',
        {'function_name': 'require_finite'},
    )
    assert np.array_equal(module.require_finite([1.0, 2.0]), np.array([1.0, 2.0]))
    with pytest.raises(ValueError):
        module.require_finite([1.0, np.nan])


def test_validate_numeric_array_semantics(registry, tmp_path: Path) -> None:
    module = _materialize(
        registry, tmp_path, 'numpy.validate_numeric_array',
        {'function_name': 'require_matrix', 'expected_ndim': 2},
    )
    assert module.require_matrix([[1, 2]]).shape == (1, 2)
    with pytest.raises(ValueError):
        module.require_matrix([1, 2])


def test_atomic_text_write_semantics(registry, tmp_path: Path) -> None:
    module = _materialize(
        registry, tmp_path, 'python.atomic_text_write',
        {'function_name': 'atomic_write'},
    )
    destination = tmp_path / 'nested' / 'result.txt'
    module.atomic_write(destination, 'complete')
    assert destination.read_text(encoding='utf-8') == 'complete'
    assert not list(destination.parent.glob('*.tmp'))


def test_append_jsonl_event_semantics(registry, tmp_path: Path) -> None:
    module = _materialize(
        registry, tmp_path, 'python.append_jsonl_event',
        {'function_name': 'append_event'},
    )
    destination = tmp_path / 'events.jsonl'
    module.append_event(destination, {'z': 1, 'message': 'á'})
    line = destination.read_text(encoding='utf-8').strip()
    assert json.loads(line) == {'message': 'á', 'z': 1}


def test_strict_pydantic_model_semantics(registry, tmp_path: Path) -> None:
    module = _materialize(
        registry, tmp_path, 'pydantic.strict_model',
        {'class_name': 'StrictContract'},
    )
    module.StrictContract()
    with pytest.raises(ValidationError):
        module.StrictContract(extra_value=1)


def test_pytest_seed_is_only_syntax_verified(registry) -> None:
    manifest = registry.get_manifest('pytest.numeric_parameter_matrix')
    assert manifest.status is RecipeStatus.SYNTAX_VERIFIED
    bundle = ContextCompiler(registry).hydrate(
        manifest.id,
        levels=(HydrationLevel.L3,),
    )
    rendered = bundle.evidence[0].content.replace(
        "{{ test_name }}", "test_identity"
    ).replace("{{ target_symbol }}", "identity")
    compile(rendered, "<recipe>", "exec")
