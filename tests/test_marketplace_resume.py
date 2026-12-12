from src.marketplace_resume import ParsedSeller, SellerDocument, parse_and_index


class FakeClient:
    def __init__(self):
        self.indexed = []

    def parse_pdf(self, pdf):
        assert pdf == "seller-resume.pdf"
        return {"name": "Lin Chen", "skills": ["Python", "RAG"]}

    def index_fields(self, collection, fields):
        self.indexed.append((collection, fields))


def test_parsed_fields_are_indexed_before_handoff():
    client = FakeClient()
    result = parse_and_index(SellerDocument("seller-17", "seller-resume.pdf"), client)
    assert isinstance(result, ParsedSeller)
    assert result.indexed is True
    assert client.indexed == [("marketplace-sellers", {"name": "Lin Chen", "skills": ["Python", "RAG"]})]
