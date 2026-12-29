import downloader

def test_success(monkeypatch):
    monkeypatch.setattr(downloader, "fetch", lambda url: 1500)

    result = downloader.download_all(["page1"], max_workers=1)

    assert result == {"page1": 1500}

def test_error(monkeypatch):
    def fake_fetch(url):
        if url == "bad":
            raise ConnectionError("Connection failed")
        return 200

    monkeypatch.setattr(downloader, "fetch", fake_fetch)
    result = downloader.download_all(["bad", "good"], max_workers=2)
    assert result == {"bad": "error: Connection failed", "good": 200}

def test_all_urls(monkeypatch):
    urls = [f"page{i}" for i in range(50)]

    monkeypatch.setattr(downloader, "fetch", len)
    result = downloader.download_all(urls, max_workers=5)
    assert set(result) == set(urls)