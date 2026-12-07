from rag.chunking import chunk_text, split_sections, chunk_file


def test_overlap_and_cover():
    t = "abcdefghij " * 100
    cs = chunk_text(t, size=200, overlap=50)
    assert len(cs) > 1
    assert all(len(c) <= 200 for c in cs)
    assert cs[0][-20:] in cs[1] or cs[1][:20] in cs[0]


def test_short_text_single_chunk():
    assert chunk_text("olá", 100, 10) == ["olá"]
    assert chunk_text("  ", 100, 10) == []


def test_sections():
    s = split_sections("# A\nx\n## B\ny")
    assert s == [("A", "x"), ("B", "y")]


def test_metadata(tmp_path):
    p = tmp_path / "f.md"
    p.write_text("# T\ncorpo", encoding="utf-8")
    c = chunk_file(p)[0]
    assert c["source"] == "f.md" and c["section"] == "T"
