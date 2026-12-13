from aiseval.attribution import parse_commit_message, summarize_commit_log_text


def test_parse_commit_message_fields():
    body = """Verify L-goldbach-example

CI-Job: job_abc
Kind: verify_proof
Contributor: @alice
Model: gemini-4-neon
Harness: antigravity (1.0)
"""
    parsed = parse_commit_message(body)
    assert parsed["model"] == "gemini-4-neon"
    assert parsed["kind"] == "verify_proof"
    assert parsed["contributor"] == "alice"
    assert "antigravity" in (parsed["harness"] or "")


def test_summarize_commit_log_text():
    log = """@@aaa|2026-12-07T00:00:00+08:00|alice|Verify one
Kind: verify_proof
Contributor: @alice
Model: gpt-6

@@bbb|2026-12-08T00:00:00+08:00|bob|Prove two
Kind: prove
Contributor: @bob
Model: Claude Duet

@@ccc|2026-12-05T00:00:00+08:00|carol|Old unlabeled
no model field here
"""
    out = summarize_commit_log_text(log)
    assert out["n_commits_scanned"] == 3
    assert out["n_commits_with_model"] == 2
    assert out["by_model_commit_counts"]["gpt-6"] == 1
    assert out["by_model_commit_counts"]["claude-duet"] == 1
    assert out["model_tag_share"] == 0.6667
