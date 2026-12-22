from pathlib import Path

from rate_card.sources.manual import Manual

MANUAL_PATH = Path(__file__).parent.parent / "manual.yaml"


def test_transform_derives_key_and_source(tmp_path: Path) -> None:
    path = tmp_path / "manual.yaml"
    path.write_text("- provider: vertex\n  model_id: some-model\n  input_per_million: 2.0\n")
    source = Manual(path=str(path))
    assert list(source.transform(source.fetch())) == [
        {
            "key": "vertex:some-model",
            "provider": "vertex",
            "model_id": "some-model",
            "input_per_million": 2.0,
            "sources": ["manual"],
        }
    ]


def test_shipped_entries_are_priced_and_traceable() -> None:
    source = Manual(path=str(MANUAL_PATH))
    entries = list(source.transform(source.fetch()))
    keys = [e["key"] for e in entries]
    assert len(keys) == len(set(keys))
    for entry in entries:
        assert entry["source_url"]
        assert entry["mode"] == "chat"
        assert entry["output_per_million"] >= entry["input_per_million"] > 0
        assert entry["cache_read_per_million"] < entry["input_per_million"]
