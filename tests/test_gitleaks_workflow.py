from pathlib import Path

import yaml


def test_gitleaks_supports_an_isolated_runner_without_changing_existing_callers():
    path = Path(__file__).resolve().parents[1] / ".github/workflows/gitleaks.yml"
    workflow = yaml.safe_load(path.read_text())
    runner_input = workflow[True]["workflow_call"]["inputs"]["untrusted-runner"]

    assert runner_input["type"] == "boolean"
    assert runner_input["default"] is False
    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["jobs"]["scan"]["runs-on"] == (
        "${{ inputs.untrusted-runner && 'aks-untrusted' || 'aks-self-hosted' }}"
    )
